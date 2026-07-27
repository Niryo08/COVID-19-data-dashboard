import os
import pandas as pd
import numpy as np

# Paths
PROCESSED_DIR = os.path.join("data", "processed")

def engineer_features():
    input_path = os.path.join(PROCESSED_DIR, "covid_clean_base.csv")
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Clean base file not found at {input_path}. Run data_cleaning.py first.")
        
    print(f"Loading base dataset from {input_path}...")
    df = pd.read_csv(input_path)
    
    # Convert Date to datetime
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Sort by country and date
    df = df.sort_values(by=['Country/Region', 'Date']).reset_index(drop=True)
    
    # Calculate daily differences
    print("Calculating daily differences (New Cases, New Deaths)...")
    # Group by country and diff Confirmed and Deaths
    df['Daily New Cases'] = df.groupby('Country/Region')['Confirmed'].diff()
    df['Daily Deaths'] = df.groupby('Country/Region')['Deaths'].diff()
    
    # For the first date of each country, diff will be NaN. We fill it with the cumulative value.
    first_rows = df.groupby('Country/Region').head(1).index
    df.loc[first_rows, 'Daily New Cases'] = df.loc[first_rows, 'Confirmed']
    df.loc[first_rows, 'Daily Deaths'] = df.loc[first_rows, 'Deaths']
    
    # Handle missing or data anomalies (negative values due to data corrections)
    df['Daily New Cases'] = df['Daily New Cases'].fillna(0).clip(lower=0).astype(int)
    df['Daily Deaths'] = df['Daily Deaths'].fillna(0).clip(lower=0).astype(int)
    
    # Calculate Active Cases
    print("Calculating Active Cases...")
    df['Active Cases'] = df['Confirmed'] - df['Deaths'] - df['Recovered']
    # Active cases cannot be negative, clamp to 0
    df['Active Cases'] = df['Active Cases'].clip(lower=0).astype(int)
    
    # Calculate rates
    print("Calculating rates (Recovery Rate, Mortality Rate, Vaccination Rate)...")
    
    # Recovery Rate: Recovered / Confirmed
    df['Recovery Rate'] = np.where(
        df['Confirmed'] > 0,
        df['Recovered'] / df['Confirmed'],
        0.0
    )
    
    # Mortality Rate: Deaths / Confirmed
    df['Mortality Rate'] = np.where(
        df['Confirmed'] > 0,
        df['Deaths'] / df['Confirmed'],
        0.0
    )
    
    # Since JHU recovery data was discontinued or has data anomalies, recovery rate could occasionally exceed 1.
    # Clamp rates between 0 and 1
    df['Recovery Rate'] = df['Recovery Rate'].clip(0.0, 1.0)
    df['Mortality Rate'] = df['Mortality Rate'].clip(0.0, 1.0)
    
    # Vaccination Rate: people_vaccinated / population
    df['Vaccination Rate'] = np.where(
        (df['population'] > 0) & (df['people_vaccinated'].notna()),
        df['people_vaccinated'] / df['population'],
        np.nan
    )
    
    # Full Vaccination Rate: people_fully_vaccinated / population
    df['Full Vaccination Rate'] = np.where(
        (df['population'] > 0) & (df['people_fully_vaccinated'].notna()),
        df['people_fully_vaccinated'] / df['population'],
        np.nan
    )
    
    # Cumulative forward fill of vaccination metrics per country, because vaccinations are not reported daily for all countries
    # This prevents drops in vaccination trends.
    print("Forward-filling vaccination rates...")
    df['total_vaccinations'] = df.groupby('Country/Region')['total_vaccinations'].ffill().fillna(0)
    df['people_vaccinated'] = df.groupby('Country/Region')['people_vaccinated'].ffill().fillna(0)
    df['people_fully_vaccinated'] = df.groupby('Country/Region')['people_fully_vaccinated'].ffill().fillna(0)
    df['total_boosters'] = df.groupby('Country/Region')['total_boosters'].ffill().fillna(0)
    
    # Re-calculate rates after forward filling
    df['Vaccination Rate'] = np.where(
        df['population'] > 0,
        df['people_vaccinated'] / df['population'],
        0.0
    )
    df['Full Vaccination Rate'] = np.where(
        df['population'] > 0,
        df['people_fully_vaccinated'] / df['population'],
        0.0
    )
    
    # Clamp vaccination rates to 1.0 (some countries might exceed 100% due to tourism or outdated population data, but we cap for visual presentation)
    df['Vaccination Rate'] = df['Vaccination Rate'].clip(0.0, 1.0)
    df['Full Vaccination Rate'] = df['Full Vaccination Rate'].clip(0.0, 1.0)
    
    # Save the processed dataset
    output_path = os.path.join(PROCESSED_DIR, "covid_processed.csv")
    df.to_csv(output_path, index=False)
    print(f"Processed dataset saved successfully to {output_path}")

if __name__ == "__main__":
    engineer_features()
