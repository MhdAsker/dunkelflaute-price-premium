"""Check generation data units and values."""

import pandas as pd

# Check generation data
wind = pd.read_parquet('data/raw/generation_wind_2024.parquet')
solar = pd.read_parquet('data/raw/generation_solar_2024.parquet')

print('Wind generation (15-min resolution):')
print(f'  Shape: {wind.shape}')
print(f'  Mean: {wind["Wind"].mean():.0f}')
print(f'  Min: {wind["Wind"].min():.0f}, Max: {wind["Wind"].max():.0f}')
print(f'  Sample (first 5):')
print(wind.head())

print('\nSolar generation (15-min resolution):')
print(f'  Shape: {solar.shape}')
print(f'  Mean: {solar["Solar"].mean():.0f}')
print(f'  Min: {solar["Solar"].min():.0f}, Max: {solar["Solar"].max():.0f}')
print(f'  Sample (first 5):')
print(solar.head())

# Aggregate to hourly
wind_hourly = wind.resample("1h").sum()
solar_hourly = solar.resample("1h").sum()

print('\nWind generation (hourly aggregate):')
print(f'  Shape: {wind_hourly.shape}')
print(f'  Mean: {wind_hourly["Wind"].mean():.0f}')
print(f'  Min: {wind_hourly["Wind"].min():.0f}, Max: {wind_hourly["Wind"].max():.0f}')
print(f'  Sample (first 5):')
print(wind_hourly.head())

print('\nCapacity values for reference (2024):')
cap = pd.read_parquet('data/raw/capacity_2024.parquet')
print(f'  Wind onshore: {cap["B19_Onshore"].iloc[0]:.0f} MW')
print(f'  Wind offshore: {cap["B20_Offshore"].iloc[0]:.0f} MW')
print(f'  Total wind: {cap["B19_Onshore"].iloc[0] + cap["B20_Offshore"].iloc[0]:.0f} MW')
print(f'  Solar: {cap["B16_Solar"].iloc[0]:.0f} MW')

print('\nEstimated CF (hourly wind generation / wind capacity):')
total_wind_cap = cap["B19_Onshore"].iloc[0] + cap["B20_Offshore"].iloc[0]
cf_estimate = wind_hourly["Wind"].mean() / total_wind_cap
print(f'  {wind_hourly["Wind"].mean():.0f} MWh/h ÷ {total_wind_cap:.0f} MW = {cf_estimate:.3f}')
