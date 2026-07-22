"""
Phase 1: Fetch data from ENTSO-E API and cache to Parquet.

Fetches for DE-LU (Germany-Luxembourg), 2019–2024, hourly (PT60M):
  - Wind generation (A75, types B19 onshore + B20 offshore)
  - Solar generation (A75, type B16)
  - System load (A65)
  - Day-ahead prices (A44)
  - Installed capacity (A68)

All data fetched in UTC; timezone-aware timestamps preserved.
Cached to data/raw/{data_type}_{year}.parquet with check-first pattern.
"""

from dotenv import load_dotenv
import os
import pandas as pd
from entsoe import EntsoePandasClient
from entsoe.exceptions import NoMatchingDataError
import time


def load_api_key() -> str:
    """Load ENTSO-E API key from .env file."""
    load_dotenv()
    key = os.environ.get("ENTSOE_API_KEY")
    if not key:
        raise ValueError(
            "ENTSOE_API_KEY not found in .env file.\n"
            "  1. Get your key from https://data.entsoe.eu/ (free registration)\n"
            "  2. Copy .env.example to .env\n"
            "  3. Add your key to .env"
        )
    return key


def ensure_utc(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure DataFrame index has UTC timezone."""
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        # Handle both pytz and zoneinfo timezones
        tz_name = str(df.index.tz)
        if tz_name != "UTC":
            df.index = df.index.tz_convert("UTC")
    return df


def fetch_and_cache_wind(client: EntsoePandasClient, year: int) -> pd.DataFrame:
    """Fetch wind onshore (B19) + offshore (B20) separately, sum, and cache."""
    cache_path = f"data/raw/generation_wind_{year}.parquet"

    if os.path.exists(cache_path):
        print(f"  [cache] generation_wind_{year}")
        return pd.read_parquet(cache_path)

    print(f"  [API  ] Fetching wind (B19+B20) {year}...", end=" ")
    try:
        start = pd.Timestamp(f"{year}-01-01", tz="UTC")
        end = pd.Timestamp(f"{year+1}-01-01", tz="UTC")

        # Fetch each type separately (ENTSO-E API rejects multiple psrType params)
        df_onshore = client.query_generation(country_code="DE", start=start, end=end, psr_type="B19")
        df_offshore = client.query_generation(country_code="DE", start=start, end=end, psr_type="B20")

        df_onshore = ensure_utc(df_onshore)
        df_offshore = ensure_utc(df_offshore)

        # Sum across types (onshore + offshore)
        wind_total = (df_onshore.iloc[:, 0] if df_onshore.shape[1] > 0 else pd.Series(0)) + \
                     (df_offshore.iloc[:, 0] if df_offshore.shape[1] > 0 else pd.Series(0))
        df = pd.DataFrame({"Wind": wind_total})

        os.makedirs("data/raw", exist_ok=True)
        df.to_parquet(cache_path)
        print(f"✓ ({len(df)} rows)")

    except Exception as e:
        print(f"✗ {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Response: {e.response.text}")
        raise

    time.sleep(1)  # Rate limit: 15 req/min, play it safe
    return df


def fetch_and_cache_solar(client: EntsoePandasClient, year: int) -> pd.DataFrame:
    """Fetch solar (B16) and cache."""
    cache_path = f"data/raw/generation_solar_{year}.parquet"

    if os.path.exists(cache_path):
        print(f"  [cache] generation_solar_{year}")
        return pd.read_parquet(cache_path)

    print(f"  [API  ] Fetching solar (B16) {year}...", end=" ")
    try:
        start = pd.Timestamp(f"{year}-01-01", tz="UTC")
        end = pd.Timestamp(f"{year+1}-01-01", tz="UTC")

        df = client.query_generation(country_code="DE", start=start, end=end, psr_type=["B16"])
        df = ensure_utc(df)

        df = pd.DataFrame({"Solar": df.iloc[:, 0] if df.shape[1] > 0 else pd.Series()})

        os.makedirs("data/raw", exist_ok=True)
        df.to_parquet(cache_path)
        print(f"✓ ({len(df)} rows)")

    except Exception as e:
        print(f"✗ {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Response: {e.response.text}")
        raise

    time.sleep(1)
    return df


def fetch_and_cache_load(client: EntsoePandasClient, year: int) -> pd.DataFrame:
    """Fetch total system load (A65) and cache."""
    cache_path = f"data/raw/load_{year}.parquet"

    if os.path.exists(cache_path):
        print(f"  [cache] load_{year}")
        return pd.read_parquet(cache_path)

    print(f"  [API  ] Fetching load (A65) {year}...", end=" ")
    try:
        start = pd.Timestamp(f"{year}-01-01", tz="UTC")
        end = pd.Timestamp(f"{year+1}-01-01", tz="UTC")

        series = client.query_load(country_code="DE", start=start, end=end)
        series = ensure_utc(series) if hasattr(series, 'index') else series

        # Handle both Series and DataFrame returns
        if isinstance(series, pd.Series):
            df = pd.DataFrame({"Load": series})
        else:
            df = series  # Already a DataFrame

        os.makedirs("data/raw", exist_ok=True)
        df.to_parquet(cache_path)
        print(f"✓ ({len(df)} rows)")

    except Exception as e:
        print(f"✗ {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Response: {e.response.text}")
        raise

    time.sleep(1)
    return df


def fetch_and_cache_prices(client: EntsoePandasClient, year: int) -> pd.DataFrame:
    """Fetch day-ahead prices (A44) and cache."""
    cache_path = f"data/raw/prices_{year}.parquet"

    if os.path.exists(cache_path):
        print(f"  [cache] prices_{year}")
        return pd.read_parquet(cache_path)

    print(f"  [API  ] Fetching prices (A44) {year}...", end=" ")
    try:
        start = pd.Timestamp(f"{year}-01-01", tz="UTC")
        end = pd.Timestamp(f"{year+1}-01-01", tz="UTC")

        series = client.query_day_ahead_prices(country_code="DE", start=start, end=end)
        series = ensure_utc(series) if hasattr(series, 'index') else series

        # Handle both Series and DataFrame returns
        if isinstance(series, pd.Series):
            df = pd.DataFrame({"Price_EUR_MWh": series})
        else:
            df = series  # Already a DataFrame

        os.makedirs("data/raw", exist_ok=True)
        df.to_parquet(cache_path)
        print(f"✓ ({len(df)} rows)")

    except NoMatchingDataError:
        print(f"⊘ No price data available for {year}")
        return pd.DataFrame()
    except Exception as e:
        print(f"✗ {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Response: {e.response.text}")
        raise

    time.sleep(1)
    return df


def fetch_and_cache_capacity(client: EntsoePandasClient, year: int) -> pd.DataFrame:
    """Fetch installed capacity (A68) per type and cache.

    Note: A68 is not hourly; typically daily snapshots per effective date.
    Fetches B19 (onshore), B20 (offshore), B16 (solar) separately and combines.
    """
    cache_path = f"data/raw/capacity_{year}.parquet"

    if os.path.exists(cache_path):
        print(f"  [cache] capacity_{year}")
        return pd.read_parquet(cache_path)

    print(f"  [API  ] Fetching capacity (A68) {year}...", end=" ")
    try:
        start = pd.Timestamp(f"{year}-01-01", tz="UTC")
        end = pd.Timestamp(f"{year+1}-01-01", tz="UTC")

        # Fetch each type separately
        df_b19 = client.query_installed_generation_capacity(country_code="DE", start=start, end=end, psr_type="B19")
        df_b20 = client.query_installed_generation_capacity(country_code="DE", start=start, end=end, psr_type="B20")
        df_b16 = client.query_installed_generation_capacity(country_code="DE", start=start, end=end, psr_type="B16")

        df_b19 = ensure_utc(df_b19)
        df_b20 = ensure_utc(df_b20)
        df_b16 = ensure_utc(df_b16)

        # Combine into one DataFrame
        df = pd.concat([df_b19, df_b20, df_b16], axis=1)
        df.columns = ["B19_Onshore", "B20_Offshore", "B16_Solar"]

        os.makedirs("data/raw", exist_ok=True)
        df.to_parquet(cache_path)
        print(f"✓ ({len(df)} rows)")

    except Exception as e:
        print(f"✗ {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"       Response: {e.response.text}")
        raise

    time.sleep(1)
    return df


def print_coverage_summary():
    """Load cached data and print row count & missing-data summary."""
    print("\n" + "="*90)
    print("COVERAGE SUMMARY: 2019-2024")
    print("="*90)

    data_types = ["generation_wind", "generation_solar", "load", "prices"]

    for data_type in data_types:
        print(f"\n{data_type.upper()}:")
        print("-" * 90)

        for year in range(2019, 2025):
            cache_path = f"data/raw/{data_type}_{year}.parquet"
            if os.path.exists(cache_path):
                df = pd.read_parquet(cache_path)
                n_rows = len(df)
                n_cols = df.shape[1]
                n_missing = df.isna().sum().sum()
                pct_missing = (n_missing / (n_rows * n_cols) * 100) if (n_rows * n_cols) > 0 else 0

                # Expected: 8760 (non-leap), 8784 (leap: 2020, 2024)
                expected = 8784 if year % 4 == 0 else 8760
                coverage = (n_rows / expected * 100) if expected > 0 else 0

                status = "✓" if n_rows == expected else "⚠"

                print(
                    f"  {year}: {status} {n_rows:5d} rows "
                    f"(exp {expected:5d}, {coverage:6.2f}%), "
                    f"{n_missing:4d} NaN ({pct_missing:5.2f}%)"
                )
            else:
                print(f"  {year}: ✗ NOT CACHED")

    print("\n" + "="*90)
    print("INTERPRETATION:")
    print("  - Non-leap years (2019, 2021, 2022, 2023): expect 8760 rows")
    print("  - Leap years (2020, 2024): expect 8784 rows")
    print("  - All timestamps are UTC; DST handled implicitly (no missing/duplicate hours)")
    print("  - NaN can appear if ENTSO-E has missing/malformed data (rare)")
    print("="*90)


def fetch_all_years():
    """Main: fetch and cache all data for 2019-2024."""
    print("\n" + "="*90)
    print("PHASE 1: FETCH & CACHE (2019-2024)")
    print("="*90)
    print("\nDatasets: Wind (B19+B20), Solar (B16), Load (A65), Prices (A44), Capacity (A68)")
    print("Strategy: Check cache first, only fetch missing years\n")

    api_key = load_api_key()
    client = EntsoePandasClient(api_key=api_key)

    for year in range(2019, 2025):
        print(f"\nYear {year}:")
        fetch_and_cache_wind(client, year)
        fetch_and_cache_solar(client, year)
        fetch_and_cache_load(client, year)
        fetch_and_cache_prices(client, year)
        fetch_and_cache_capacity(client, year)

    print_coverage_summary()


if __name__ == "__main__":
    fetch_all_years()
