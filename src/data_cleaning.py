import os
import requests
import pandas as pd
import numpy as np

# Define URLs
JHU_CONFIRMED = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"
JHU_DEATHS = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_deaths_global.csv"
JHU_RECOVERED = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_recovered_global.csv"
OWID_VACCINATIONS = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/vaccinations/vaccinations.csv"
OWID_LATEST = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/latest/owid-covid-latest.csv"

# Paths
RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")

# Country mapping: JHU name -> Standard OWID name
COUNTRY_MAP = {
    'US': 'United States',
    'Korea, South': 'South Korea',
    'Taiwan*': 'Taiwan',
    'Congo (Kinshasa)': 'Democratic Republic of Congo',
    'Congo (Brazzaville)': 'Congo',
    'Burma': 'Myanmar',
    'West Bank and Gaza': 'Palestine',
    'Bahamas, The': 'Bahamas',
    'The Bahamas': 'Bahamas',
    'Gambia, The': 'Gambia',
    'The Gambia': 'Gambia',
    'Cabo Verde': 'Cape Verde',
    'Holy See': 'Vatican',
    'Vatican City': 'Vatican',
    'East Timor': 'Timor-Leste',
    'Timor-Leste': 'Timor-Leste',
    'Brunei': 'Brunei',
    'Czechia': 'Czechia',
    'Eswatini': 'Eswatini',
    'North Macedonia': 'North Macedonia',
    'Micronesia': 'Micronesia (country)'
}

def download_file(url, target_path):
    print(f"Downloading {url} to {target_path}...")
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    with open(target_path, "wb") as f:
        f.write(response.content)

def download_all_data():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    
    download_file(JHU_CONFIRMED, os.path.join(RAW_DIR, "jhu_confirmed.csv"))
    download_file(JHU_DEATHS, os.path.join(RAW_DIR, "jhu_deaths.csv"))
    download_file(JHU_RECOVERED, os.path.join(RAW_DIR, "jhu_recovered.csv"))
    download_file(OWID_VACCINATIONS, os.path.join(RAW_DIR, "owid_vaccinations.csv"))
    download_file(OWID_LATEST, os.path.join(RAW_DIR, "owid_latest.csv"))

def process_jhu_file(file_path, val_name):
    print(f"Processing JHU file: {file_path} for {val_name}")
    df = pd.read_csv(file_path)
    # Melt from wide to long format
    df_melted = df.melt(
        id_vars=['Province/State', 'Country/Region', 'Lat', 'Long'],
        var_name='Date',
        value_name=val_name
    )
    # Convert date to standard datetime
    df_melted['Date'] = pd.to_datetime(df_melted['Date'], format='%m/%d/%y')
    # Standardize country names
    df_melted['Country/Region'] = df_melted['Country/Region'].replace(COUNTRY_MAP)
    # Aggregate by country and date
    df_agg = df_melted.groupby(['Country/Region', 'Date'])[val_name].sum().reset_index()
    return df_agg

def clean_and_merge():
    # Load and clean JHU datasets
    df_conf = process_jhu_file(os.path.join(RAW_DIR, "jhu_confirmed.csv"), "Confirmed")
    df_dead = process_jhu_file(os.path.join(RAW_DIR, "jhu_deaths.csv"), "Deaths")
    df_recv = process_jhu_file(os.path.join(RAW_DIR, "jhu_recovered.csv"), "Recovered")
    
    # Merge JHU cases together
    print("Merging JHU cases datasets...")
    jhu_merged = df_conf.merge(df_dead, on=['Country/Region', 'Date'], how='outer')
    jhu_merged = jhu_merged.merge(df_recv, on=['Country/Region', 'Date'], how='outer')
    
    # Fill NaN values with 0
    jhu_merged[['Confirmed', 'Deaths', 'Recovered']] = jhu_merged[['Confirmed', 'Deaths', 'Recovered']].fillna(0).astype(int)
    
    # Load and process OWID vaccinations
    print("Processing OWID vaccinations...")
    owid_vacc = pd.read_csv(os.path.join(RAW_DIR, "owid_vaccinations.csv"))
    owid_vacc['date'] = pd.to_datetime(owid_vacc['date'])
    owid_vacc = owid_vacc.rename(columns={
        'location': 'Country/Region',
        'date': 'Date'
    })
    # Keep only relevant columns for merge
    vacc_cols = ['Country/Region', 'Date', 'total_vaccinations', 'people_vaccinated', 'people_fully_vaccinated', 'total_boosters']
    owid_vacc = owid_vacc[[c for c in vacc_cols if c in owid_vacc.columns]]
    
    # Load and process OWID latest (for metadata: continent, population, iso_code)
    print("Processing OWID latest metadata...")
    owid_latest = pd.read_csv(os.path.join(RAW_DIR, "owid_latest.csv"))
    
    # Extract country metadata (one row per country/region)
    metadata = owid_latest[['location', 'iso_code', 'continent', 'population']].drop_duplicates()
    metadata = metadata.rename(columns={'location': 'Country/Region'})
    
    # Filter out regions or custom groups from metadata (they usually have OWID_ prefix in iso_code)
    # But keep them if they are useful, though standardizing on countries is better.
    # Standard countries have 3-letter codes without "OWID_" unless they are regions like "OWID_WRL" (World)
    # We will merge metadata and keep it
    
    # Merge JHU with OWID Vaccinations
    print("Merging cases and vaccinations...")
    merged_df = jhu_merged.merge(owid_vacc, on=['Country/Region', 'Date'], how='outer')
    
    # Merge with Metadata (continent, population, iso_code)
    print("Merging with country metadata...")
    final_df = merged_df.merge(metadata, on='Country/Region', how='left')
    
    # Clean up dates
    final_df = final_df.dropna(subset=['Date'])
    
    # Sort by country and date
    final_df = final_df.sort_values(by=['Country/Region', 'Date']).reset_index(drop=True)
    
    # Forward-fill cumulative cases, deaths, and recoveries to prevent them dropping to 0 after JHU tracking ended
    print("Forward-filling cumulative case counts...")
    final_df['Confirmed'] = final_df.groupby('Country/Region')['Confirmed'].ffill()
    final_df['Deaths'] = final_df.groupby('Country/Region')['Deaths'].ffill()
    final_df['Recovered'] = final_df.groupby('Country/Region')['Recovered'].ffill()
    
    # Fill remaining NaNs (prior to first JHU reporting date) with 0 and cast to int
    final_df[['Confirmed', 'Deaths', 'Recovered']] = final_df[['Confirmed', 'Deaths', 'Recovered']].fillna(0).astype(int)
    
    # Save the base clean dataset
    output_path = os.path.join(PROCESSED_DIR, "covid_clean_base.csv")
    final_df.to_csv(output_path, index=False)
    print(f"Cleaned base dataset saved to {output_path}")

if __name__ == "__main__":
    download_all_data()
    clean_and_merge()
