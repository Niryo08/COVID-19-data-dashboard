# Interactive COVID-19 Global Trends & Vaccination Dashboard

A portfolio-ready, production-grade data analytics and visualization system that ingest, processes, and displays global COVID-19 epidemiological data and vaccination rollout progress. Built using Python, Pandas, Plotly, Streamlit, and Tableau.

![Dashboard Preview](reports/dashboard_screenshots/dashboard_main.png)

## 📌 Project Overview
This project provides a comprehensive, interactive platform for tracking the spread of COVID-19 and analyzing the global vaccination campaign. By merging dataset timelines from the **Johns Hopkins University (JHU) CSSE** and **Our World in Data (OWID)**, the dashboard resolves data reporting gaps and aligns multi-country reporting frequencies into a cohesive data model.

### Key Objectives:
- **Historical Analysis:** Tracking Confirmed Cases, Deaths, Recoveries, Active Cases, and Vaccinations across the pandemic years (2020 - 2024).
- **Interactive Visualization:** Modern dark-mode visualizations built using Plotly with dynamic hover details, customizable filters, and high-impact KPI cards.
- **Tableau Analytics:** A packaged Tableau workbook (`.twbx`) containing an Executive Summary and Regional Drilldowns linking directly to the processed dataset.

---

## 📊 Dataset Sources
1. **Johns Hopkins University COVID-19 Data Repository:** Historical repository for cases, deaths, and recoveries. JHU CSSE archived the dataset on March 10, 2023. JHU officially discontinued recovered cases tracking on August 2, 2021 due to inconsistent regional reports.
2. **Our World in Data (OWID) COVID-19 Dataset:** Tracks global vaccination rollouts, including total vaccinations, individuals vaccinated (1+ doses), fully vaccinated populations, and country-level population metadata.

---

## 🛠️ Project Structure
```text
COVID-19 Data Dashboard/
│
├── data/
│   ├── raw/                 # Downloaded source files (JHU cases, OWID vaccinations, OWID metadata)
│   └── processed/           # Consolidated, cleaned dataset (covid_processed.csv)
│
├── notebooks/
│   └── covid_analysis.ipynb # Jupyter notebook for Exploratory Data Analysis (EDA)
│
├── dashboard/
│   ├── app.py               # Streamlit interactive dashboard web app
│   └── tableau_dashboard.twbx # Packaged Tableau workbook connecting to processed data
│
├── reports/
│   └── dashboard_screenshots/ # Screenshots of dashboards
│
├── src/
│   ├── data_cleaning.py     # Reshaping JHU data, country mapping, and raw merges
│   ├── feature_engineering.py # Computation of daily diffs, rates, and forward-filling
│   ├── visualization.py     # Modular Plotly visualization templates
│   └── generate_tableau.py  # Generates workbook XML and packages as .twbx
│
├── requirements.txt         # Python library dependencies
├── run_pipeline.py          # Master execution script for end-to-end data pipeline
├── README.md                # Project documentation and insights
└── .gitignore               # Ignored files (data csvs, caches, local environments)
```

---

## 🚀 Installation & Running Instructions

### 1. Set Up Environment & Dependencies
Ensure you have Python 3.10+ installed. Clone the repository and run:
```bash
pip install -r requirements.txt
```

### 2. Run the Ingestion & Feature Engineering Pipeline
The master runner script downloads the raw data, cleans it, standardizes country names, computes derived metrics, and packages the Tableau workbook:
```bash
python run_pipeline.py
```
*Note: This script downloads about 8.5MB of data and saves the final output to `data/processed/covid_processed.csv`.*

### 3. Launch the Streamlit Interactive Dashboard
Run the dashboard locally to explore the data dynamically:
```bash
streamlit run dashboard/app.py
```
Open `http://localhost:8501` in your browser.

### 4. Explore the Jupyter Notebook
Open the EDA notebook to view detailed analytics and visualizations:
```bash
jupyter notebook notebooks/covid_analysis.ipynb
```

---

## 💡 Key Epidemiological & Business Insights

### 1. Inequity in Global Vaccination Rollouts
While high-income countries achieved vaccination rates exceeding 80% (1+ dose) by late 2022, many low-income regions, particularly in Africa, remained below 20%. This vaccination gap represents a high risk for the emergence of novel variants and underscores the need for global vaccine redistribution networks.

### 2. Vaccination Impact on Mortality Rates
A comparative scatter plot analysis shows a clear negative correlation between country-level vaccination rates and mortality rates. As countries transitioned through Delta and Omicron waves, higher vaccination rates significantly lowered case-fatality rates, protecting healthcare capacities.

### 3. JHU Recovery Data Truncation
Global recoveries show a frozen trend after August 2, 2021, when JHU CSSE stopped tracking global recoveries due to reporting quality issues. Consequently, active case counts for later periods represent `Confirmed - Deaths`, which is a standard adaptation in historical datasets.

---

## 🎛️ Dashboard Features
- **Continent & Country Selection Filters:** Dynamically adjusts the visualizations and KPIs based on geographical regions.
- **Date Range Slider:** Isolates waves or specific timelines across the 2020-2024 window.
- **Modern KPI Cards:** Displays Total Cases, Deaths, Recoveries, Active Cases, and Vaccinations with daily new case deltas.
- **Plotly Visualizations:**
  - *Epidemiological Trends:* Multi-line chart of cumulative cases.
  - *Daily Wave Trends:* Smoothed 7-day moving averages of daily new cases and deaths.
  - *Choropleth Map:* Heatmap representation of global case distributions.
  - *Vaccination Rollout:* Interactive area chart showing dose progress.

---

## 🔮 Future Enhancements
- **Live WHO Data API Integration:** Shift from archived files to the live WHO and UNICEF APIs for real-time tracking of post-pandemic trends.
- **Excess Mortality Integration:** Track excess mortality statistics to assess the true death toll of the pandemic compared to official reporting.
- **Predictive Wave Modeling:** Incorporate ARIMA/LSTM models to predict future infection waves based on regional vaccination rates and mobility indices.
