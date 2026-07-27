import streamlit as st
import pandas as pd
import numpy as np
import datetime
import os
import sys

# Add root directory to python path for visualization imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.visualization import (
    plot_global_cases_time_series,
    plot_daily_new_cases_trend,
    plot_vaccination_rollout_trend,
    plot_top_countries,
    plot_recovery_mortality_comparison,
    plot_choropleth_map,
    plot_region_drilldown,
    COLOR_CONFIRMED,
    COLOR_DEATHS,
    COLOR_RECOVERED,
    COLOR_ACTIVE,
    COLOR_VACCINATED,
    COLOR_FULLY_VACCINATED
)

# Page configuration
st.set_page_config(
    page_title="COVID-19 Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom glassmorphic styling
st.markdown("""
<style>
    /* Main body background */
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #1e293b !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Header styling */
    h1, h2, h3 {
        color: #f1f5f9 !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
    }
    
    /* Custom divider line */
    .divider {
        height: 2px;
        background: linear-gradient(90deg, #00d2ff, #b388ff);
        margin: 15px 0 25px 0;
        border-radius: 4px;
    }
    
    /* KPI block wrapper */
    .kpi-container {
        display: flex;
        justify-content: space-between;
        gap: 15px;
        margin-bottom: 25px;
    }
    
    /* Metric Card Styling */
    div[data-testid="stMetricValue"] {
        font-size: 28px !important;
        font-weight: 700 !important;
        color: #f1f5f9 !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 14px !important;
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

# Helper function for rendering custom cards
def render_kpi_card(label, value, delta=None, color="#00d2ff"):
    delta_html = ""
    if delta is not None and delta != 0:
        delta_html = f"<div style='font-size: 13px; color: {color}; margin-top: 4px;'>▲ {delta:,} today</div>"
    card_html = f"""
    <div style="
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        text-align: center;
        width: 100%;
        margin-bottom: 15px;
    ">
        <div style="font-size: 12px; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">{label}</div>
        <div style="font-size: 26px; color: {color}; font-weight: 700; margin-top: 8px;">{value}</div>
        {delta_html}
    </div>
    """
    return st.markdown(card_html, unsafe_allow_html=True)

# Data loading function
@st.cache_data
def load_data():
    processed_path = os.path.join("data", "processed", "covid_processed.csv")
    if not os.path.exists(processed_path):
        return None
    df = pd.read_csv(processed_path)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

# Main logic
df = load_data()

if df is None:
    st.title("📊 COVID-19 Global Data Dashboard")
    st.error("Processed data file not found! Please run the data ingestion and preprocessing pipeline to generate the data.")
    st.info("Run the following commands in order:\n1. `python src/data_cleaning.py`\n2. `python src/feature_engineering.py`")
else:
    # Sidebar Filters
    st.sidebar.title("🔍 Filter Dashboard")
    st.sidebar.write("Configure the visualizations using the controls below:")
    
    # 1. Region / Continent Filter
    continents = ["All"] + sorted(list(df['continent'].dropna().unique()))
    selected_continent = st.sidebar.selectbox("Select Region (Continent)", continents)
    
    # Filter dataset based on Continent
    if selected_continent != "All":
        continent_df = df[df['continent'] == selected_continent]
    else:
        continent_df = df.copy()
        
    # 2. Country Filter (dependent on Continent selection)
    available_countries = sorted(list(continent_df['Country/Region'].dropna().unique()))
    selected_country = st.sidebar.selectbox("Select Country (Drill-Down)", ["All"] + available_countries)
    
    # Filter dataset based on Country
    if selected_country != "All":
        filtered_df = continent_df[continent_df['Country/Region'] == selected_country]
    else:
        filtered_df = continent_df.copy()
        
    # 3. Date Range Filter
    min_date = filtered_df['Date'].min().to_pydatetime()
    max_date = filtered_df['Date'].max().to_pydatetime()
    
    selected_dates = st.sidebar.slider(
        "Select Date Range",
        min_value=min_date,
        max_value=max_date,
        value=(min_date, max_date),
        format="YYYY-MM-DD"
    )
    
    # Apply Date filter
    start_date, end_date = selected_dates
    final_df = filtered_df[(filtered_df['Date'] >= start_date) & (filtered_df['Date'] <= end_date)]
    
    # Dashboard Header
    location_title = "Global" if selected_country == "All" and selected_continent == "All" else (selected_country if selected_country != "All" else selected_continent)
    st.title(f"📊 COVID-19 Interactive Data Dashboard")
    st.subheader(f"Analyzing trends for: {location_title}")
    st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
    
    # Calculate latest KPIs for current selection
    # For cumulative metrics, we aggregate by taking the latest available record for each country in the selection
    latest_records = final_df.sort_values('Date').groupby('Country/Region').last().reset_index()
    
    # Aggregate values for latest date
    total_confirmed = latest_records['Confirmed'].sum()
    total_deaths = latest_records['Deaths'].sum()
    total_recovered = latest_records['Recovered'].sum()
    total_active = latest_records['Active Cases'].sum()
    total_vacc = latest_records['people_vaccinated'].sum()
    
    # Daily changes are calculated as the sum of new changes on the final date of the selected range
    end_date_records = final_df[final_df['Date'] == pd.to_datetime(end_date)]
    daily_new_cases = int(end_date_records['Daily New Cases'].sum())
    daily_new_deaths = int(end_date_records['Daily Deaths'].sum())
    
    # Render KPI Cards in columns
    kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)
    with kpi_col1:
        render_kpi_card("Total Confirmed", f"{total_confirmed:,}", daily_new_cases, COLOR_CONFIRMED)
    with kpi_col2:
        render_kpi_card("Active Cases", f"{total_active:,}", None, COLOR_ACTIVE)
    with kpi_col3:
        render_kpi_card("Total Recoveries", f"{total_recovered:,}", None, COLOR_RECOVERED)
    with kpi_col4:
        render_kpi_card("Total Deaths", f"{total_deaths:,}", daily_new_deaths, COLOR_DEATHS)
    with kpi_col5:
        # Show rate or total vaccinations
        render_kpi_card("Vaccinations (1+ Dose)", f"{total_vacc:,}", None, COLOR_VACCINATED)
        
    # Main Visualization Grid
    st.write("") # Spacer
    
    # Tab selector for dashboard views
    tab1, tab2, tab3 = st.tabs(["🌎 Spread Overview", "📈 Trend Analysis", "💉 Vaccination & Health Rates"])
    
    with tab1:
        st.subheader("Global Spread and Drill-down Map")
        map_metric = st.selectbox("Select Metric for Map View", ["Confirmed", "Deaths", "Recovered", "people_vaccinated"], 
                                  format_func=lambda x: {"Confirmed": "Confirmed Cases", "Deaths": "Deaths", 
                                                         "Recovered": "Recoveries", "people_vaccinated": "Vaccinated (1+ Dose)"}[x])
        # Choropleth Map
        map_fig = plot_choropleth_map(final_df, metric=map_metric, title_metric=map_metric)
        st.plotly_chart(map_fig, use_container_width=True)
        
        # Region distribution
        st.subheader("Regional Summary")
        region_fig = plot_region_drilldown(final_df)
        st.plotly_chart(region_fig, use_container_width=True)
        
    with tab2:
        st.subheader("Epidemiological Trends Over Time")
        col_t1, col_t2 = st.columns(2)
        with col_t1:
            # Cumulative Trend
            cum_fig = plot_global_cases_time_series(final_df)
            st.plotly_chart(cum_fig, use_container_width=True)
        with col_t2:
            # Daily Trend
            daily_fig = plot_daily_new_cases_trend(final_df)
            st.plotly_chart(daily_fig, use_container_width=True)
            
        # Top Countries Comparison (visible only when looking globally or at region level)
        if selected_country == "All":
            st.subheader("Top Countries Comparison")
            col_b1, col_b2 = st.columns(2)
            with col_b1:
                top_cases_fig = plot_top_countries(final_df, 'Confirmed', 'Confirmed Cases', 10)
                st.plotly_chart(top_cases_fig, use_container_width=True)
            with col_b2:
                top_deaths_fig = plot_top_countries(final_df, 'Deaths', 'Deaths', 10)
                st.plotly_chart(top_deaths_fig, use_container_width=True)
                
    with tab3:
        st.subheader("Vaccination and Rate Comparisons")
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            # Vaccination Trend
            vacc_fig = plot_vaccination_rollout_trend(final_df)
            st.plotly_chart(vacc_fig, use_container_width=True)
        with col_v2:
            # Scatter plot: recovery vs mortality
            scatter_fig = plot_recovery_mortality_comparison(final_df)
            st.plotly_chart(scatter_fig, use_container_width=True)
            
    # Country-Specific Details (Visible when a country is selected)
    if selected_country != "All":
        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
        st.subheader(f"🔍 Country Drill-Down: {selected_country} Detailed Metrics")
        
        # Fetch country metadata
        c_latest = latest_records[latest_records['Country/Region'] == selected_country].iloc[0]
        c_pop = c_latest['population']
        
        col_c1, col_c2, col_c3 = st.columns(3)
        with col_c1:
            st.markdown(f"""
            <div style='background: rgba(30, 41, 59, 0.3); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 8px; padding: 15px;'>
                <h4 style='margin-top:0;'>Population Metadata</h4>
                <p><b>Continent:</b> {c_latest['continent']}</p>
                <p><b>Population:</b> {int(c_pop):, if not np.isnan(c_pop) else 'Unknown'}</p>
                <p><b>ISO Code:</b> {c_latest['iso_code']}</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col_c2:
            recovery_pct = c_latest['Recovery Rate'] * 100
            mortality_pct = c_latest['Mortality Rate'] * 100
            st.markdown(f"""
            <div style='background: rgba(30, 41, 59, 0.3); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 8px; padding: 15px;'>
                <h4 style='margin-top:0;'>Key Performance Indicators</h4>
                <p><b>Recovery Rate:</b> {recovery_pct:.2f}%</p>
                <p><b>Mortality Rate:</b> {mortality_pct:.2f}%</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col_c3:
            vacc_rate = c_latest['Vaccination Rate'] * 100
            full_vacc_rate = c_latest['Full Vaccination Rate'] * 100
            st.markdown(f"""
            <div style='background: rgba(30, 41, 59, 0.3); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 8px; padding: 15px;'>
                <h4 style='margin-top:0;'>Vaccination Rates</h4>
                <p><b>Vaccination Rate (1+ Dose):</b> {vacc_rate:.2f}%</p>
                <p><b>Fully Vaccinated Rate:</b> {full_vacc_rate:.2f}%</p>
            </div>
            """, unsafe_allow_html=True)

    # Footer
    st.markdown("<div style='height: 50px;'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; color: #64748b; font-size: 12px;'>
        Data source: Johns Hopkins University & Our World in Data. Project developed by Antigravity AI assistant.
    </div>
    """, unsafe_allow_html=True)
