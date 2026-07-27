import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Set standard design layout details
PLOTLY_TEMPLATE = "plotly_dark"
COLOR_CONFIRMED = "#00d2ff"  # Electric blue
COLOR_DEATHS = "#ff4d4d"     # Neon red
COLOR_RECOVERED = "#00e676"  # Emerald green
COLOR_ACTIVE = "#ff9100"     # Bright orange
COLOR_VACCINATED = "#00e5ff" # Teal
COLOR_FULLY_VACCINATED = "#b388ff" # Light purple

def apply_custom_layout(fig, title_text, xaxis_title="", yaxis_title=""):
    """Applies clean glassmorphic/dark theme styling to a Plotly figure."""
    fig.update_layout(
        title={
            'text': f"<b>{title_text}</b>",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {'size': 18, 'color': '#ffffff'}
        },
        template=PLOTLY_TEMPLATE,
        paper_bgcolor='rgba(15, 23, 42, 0.5)', # slate-900 with opacity
        plot_bgcolor='rgba(30, 41, 59, 0.3)',   # slate-800 with opacity
        font=dict(color="#e2e8f0", family="Inter, system-ui, sans-serif"),
        xaxis=dict(
            title=xaxis_title,
            gridcolor="rgba(255, 255, 255, 0.05)",
            zerolinecolor="rgba(255, 255, 255, 0.1)",
            showgrid=True
        ),
        yaxis=dict(
            title=yaxis_title,
            gridcolor="rgba(255, 255, 255, 0.05)",
            zerolinecolor="rgba(255, 255, 255, 0.1)",
            showgrid=True
        ),
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(
            bgcolor='rgba(15, 23, 42, 0.8)',
            bordercolor='rgba(255, 255, 255, 0.1)',
            borderwidth=1,
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    return fig

def plot_global_cases_time_series(df):
    """Plots total Confirmed, Deaths, Recoveries, and Active cases over time globally."""
    # Group by Date
    global_df = df.groupby('Date')[['Confirmed', 'Deaths', 'Recovered', 'Active Cases']].sum().reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=global_df['Date'], y=global_df['Confirmed'], mode='lines', name='Confirmed Cases', line=dict(color=COLOR_CONFIRMED, width=3)))
    fig.add_trace(go.Scatter(x=global_df['Date'], y=global_df['Active Cases'], mode='lines', name='Active Cases', line=dict(color=COLOR_ACTIVE, width=2.5)))
    fig.add_trace(go.Scatter(x=global_df['Date'], y=global_df['Recovered'], mode='lines', name='Recoveries', line=dict(color=COLOR_RECOVERED, width=2.5)))
    fig.add_trace(go.Scatter(x=global_df['Date'], y=global_df['Deaths'], mode='lines', name='Deaths', line=dict(color=COLOR_DEATHS, width=2.5)))
    
    fig = apply_custom_layout(fig, "Global COVID-19 Cumulative Trends Over Time", "Date", "Cumulative Counts")
    return fig

def plot_daily_new_cases_trend(df):
    """Plots global Daily New Cases and Daily Deaths over time."""
    global_df = df.groupby('Date')[['Daily New Cases', 'Daily Deaths']].sum().reset_index()
    
    # Use moving average to smooth trends
    global_df['Cases (7-day MA)'] = global_df['Daily New Cases'].rolling(window=7, min_periods=1).mean()
    global_df['Deaths (7-day MA)'] = global_df['Daily Deaths'].rolling(window=7, min_periods=1).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=global_df['Date'], 
        y=global_df['Daily New Cases'], 
        name='Daily New Cases', 
        marker_color='rgba(0, 210, 253, 0.4)',
        hovertemplate='%{x}<br>Cases: %{y}'
    ))
    fig.add_trace(go.Scatter(
        x=global_df['Date'], 
        y=global_df['Cases (7-day MA)'], 
        mode='lines', 
        name='7-Day Moving Avg', 
        line=dict(color=COLOR_CONFIRMED, width=2.5)
    ))
    
    fig = apply_custom_layout(fig, "Global Daily New Cases Trend", "Date", "New Cases")
    return fig

def plot_vaccination_rollout_trend(df):
    """Plots global vaccination rollout progress over time."""
    # Sum over date for vaccine data, skipping rows without valid continent metadata to avoid double counting regions/World entries
    country_df = df[df['continent'].notna()]
    global_vacc = country_df.groupby('Date')[['people_vaccinated', 'people_fully_vaccinated']].sum().reset_index()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=global_vacc['Date'], y=global_vacc['people_vaccinated'], fill='tozeroy', mode='lines', name='At Least One Dose', line=dict(color=COLOR_VACCINATED, width=2)))
    fig.add_trace(go.Scatter(x=global_vacc['Date'], y=global_vacc['people_fully_vaccinated'], fill='tonexty', mode='lines', name='Fully Vaccinated', line=dict(color=COLOR_FULLY_VACCINATED, width=2)))
    
    fig = apply_custom_layout(fig, "Global Vaccination Rollout Progress", "Date", "Number of People")
    return fig

def plot_top_countries(df, metric='Confirmed', title_metric='Confirmed Cases', limit=10):
    """Bar chart of the top countries by a specified metric at the latest date available."""
    # Filter for standard countries
    df_countries = df[df['continent'].notna()]
    
    # Get latest records for each country
    latest_date = df_countries['Date'].max()
    latest_df = df_countries[df_countries['Date'] == latest_date]
    
    # Group by country to handle any duplicate names
    top_df = latest_df.groupby('Country/Region')[metric].sum().reset_index()
    top_df = top_df.sort_values(by=metric, ascending=False).head(limit)
    
    # Color mapping based on metric
    color = COLOR_CONFIRMED
    if metric == 'Deaths':
        color = COLOR_DEATHS
    elif metric == 'Recovered':
        color = COLOR_RECOVERED
    elif metric == 'Active Cases':
        color = COLOR_ACTIVE
    elif 'vacc' in metric.lower():
        color = COLOR_VACCINATED
        
    fig = px.bar(
        top_df, 
        x=metric, 
        y='Country/Region', 
        orientation='h',
        text=metric,
        color_discrete_sequence=[color]
    )
    
    fig.update_traces(texttemplate='%{text:.2s}', textposition='outside', cliponaxis=False)
    fig = apply_custom_layout(fig, f"Top {limit} Countries by {title_metric}", title_metric, "")
    fig.update_layout(yaxis=dict(autorange="reversed")) # Show highest on top
    return fig

def plot_recovery_mortality_comparison(df):
    """Scatter plot of countries comparing Recovery Rate vs Mortality Rate."""
    df_countries = df[df['continent'].notna()]
    latest_date = df_countries['Date'].max()
    latest_df = df_countries[df_countries['Date'] == latest_date].copy()
    
    # Keep only countries with significant cases to filter out noise
    threshold = latest_df['Confirmed'].quantile(0.7)
    filtered_df = latest_df[latest_df['Confirmed'] >= threshold]
    
    fig = px.scatter(
        filtered_df,
        x="Mortality Rate",
        y="Recovery Rate",
        size="Confirmed",
        color="continent",
        hover_name="Country/Region",
        size_max=60,
        labels={
            "Mortality Rate": "Mortality Rate (%)",
            "Recovery Rate": "Recovery Rate (%)"
        }
    )
    
    fig.update_traces(marker=dict(line=dict(width=1, color='rgba(255, 255, 255, 0.2)')))
    fig = apply_custom_layout(fig, "Recovery Rate vs. Mortality Rate by Country", "Mortality Rate", "Recovery Rate")
    fig.layout.xaxis.tickformat = ',.1%'
    fig.layout.yaxis.tickformat = ',.1%'
    return fig

def plot_choropleth_map(df, metric='Confirmed', title_metric='Confirmed Cases'):
    """Interactive world map choropleth showing current metrics."""
    df_countries = df[df['continent'].notna()]
    latest_date = df_countries['Date'].max()
    latest_df = df_countries[df_countries['Date'] == latest_date]
    
    # Scale coloring based on metric
    colorscale = "Viridis"
    if metric == 'Deaths':
        colorscale = "Reds"
    elif metric == 'Recovered':
        colorscale = "Greens"
    elif 'vacc' in metric.lower():
        colorscale = "Blues"
        
    fig = px.choropleth(
        latest_df,
        locations="iso_code",
        color=metric,
        hover_name="Country/Region",
        color_continuous_scale=colorscale,
        labels={metric: title_metric}
    )
    
    fig.update_layout(
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='equirectangular',
            bgcolor='rgba(15, 23, 42, 0.0)', # transparent mapping background
            lakecolor='rgba(15, 23, 42, 0.8)',
            landcolor='rgba(30, 41, 59, 0.6)',
            coastlinecolor='rgba(255, 255, 255, 0.2)'
        ),
        coloraxis_colorbar=dict(
            title=dict(text=title_metric, font=dict(color="#e2e8f0")),
            tickfont=dict(color="#e2e8f0")
        )
    )
    
    fig = apply_custom_layout(fig, f"Global Spread of COVID-19: {title_metric}")
    fig.update_layout(margin=dict(l=0, r=0, t=60, b=0))
    return fig

def plot_region_drilldown(df):
    """Plots metrics grouped by Continent."""
    df_countries = df[df['continent'].notna()]
    latest_date = df_countries['Date'].max()
    latest_df = df_countries[df_countries['Date'] == latest_date]
    
    region_df = latest_df.groupby('continent')[['Confirmed', 'Deaths', 'Recovered', 'people_vaccinated', 'population']].sum().reset_index()
    region_df['Vaccination Rate'] = region_df['people_vaccinated'] / region_df['population']
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=region_df['continent'], y=region_df['Confirmed'], name='Confirmed', marker_color=COLOR_CONFIRMED))
    fig.add_trace(go.Bar(x=region_df['continent'], y=region_df['Recovered'], name='Recovered', marker_color=COLOR_RECOVERED))
    fig.add_trace(go.Bar(x=region_df['continent'], y=region_df['Deaths'], name='Deaths', marker_color=COLOR_DEATHS))
    
    fig = apply_custom_layout(fig, "Regional Impact Analysis by Continent", "Continent", "Counts")
    fig.update_layout(barmode='group')
    return fig
