"""
Phase 2: Define and detect Dunkelflaute events.

Dunkelflaute ("dark doldrums") is characterized by low wind and solar generation
simultaneously. Detection pipeline:
  1. Load hourly generation (wind + solar) and capacity data
  2. Compute hourly capacity factors: generation ÷ installed capacity
  3. Detect events: combined CF < threshold for ≥ min_duration hours (consecutive)
  4. Catalogue events: start, end, duration, mean/min CF, severity score
"""

import pandas as pd
import numpy as np
import os


def load_generation_data(year: int) -> pd.DataFrame:
    """Load and aggregate 15-min generation data to hourly."""
    wind_path = f"data/raw/generation_wind_{year}.parquet"
    solar_path = f"data/raw/generation_solar_{year}.parquet"

    df_wind = pd.read_parquet(wind_path)
    df_solar = pd.read_parquet(solar_path)

    # Combine into single DataFrame
    df = pd.concat([df_wind, df_solar], axis=1)
    df.columns = ["Wind", "Solar"]

    # Aggregate 15-min to hourly (sum the 4 quarters)
    df_hourly = df.resample("1h").sum()

    return df_hourly


def load_capacity_data(year: int) -> dict:
    """Load capacity data for a year. Returns dict with B19, B20, B16 capacities (MW)."""
    cap_path = f"data/raw/capacity_{year}.parquet"
    df = pd.read_parquet(cap_path)

    # A68 returns capacity per PSR type, typically one value per year
    # Extract the values (take first row if multiple)
    capacities = {}
    for col in df.columns:
        if col in ["B19_Onshore", "B19"]:
            capacities["B19"] = df[col].iloc[0] if len(df) > 0 else 0
        elif col in ["B20_Offshore", "B20"]:
            capacities["B20"] = df[col].iloc[0] if len(df) > 0 else 0
        elif col in ["B16_Solar", "B16"]:
            capacities["B16"] = df[col].iloc[0] if len(df) > 0 else 0

    # Ensure all keys exist
    capacities.setdefault("B19", 0)
    capacities.setdefault("B20", 0)
    capacities.setdefault("B16", 0)

    return capacities


def compute_capacity_factors(
    df_hourly: pd.DataFrame, capacity: dict
) -> pd.DataFrame:
    """Compute hourly capacity factors for wind and solar.

    Args:
        df_hourly: DataFrame with 'Wind' and 'Solar' columns (hourly, in MW)
        capacity: dict with 'B19', 'B20', 'B16' installed capacities (in MW)

    Returns:
        DataFrame with 'CF_Wind', 'CF_Solar', 'CF_Combined' columns
    """
    wind_capacity = capacity["B19"] + capacity["B20"]  # Total wind (onshore + offshore)
    solar_capacity = capacity["B16"]

    # Avoid division by zero
    cf_wind = (
        (df_hourly["Wind"] / wind_capacity) if wind_capacity > 0 else pd.Series(0, index=df_hourly.index)
    )
    cf_solar = (
        (df_hourly["Solar"] / solar_capacity) if solar_capacity > 0 else pd.Series(0, index=df_hourly.index)
    )

    # Combined CF: (wind_gen + solar_gen) / (wind_cap + solar_cap)
    total_capacity = wind_capacity + solar_capacity
    cf_combined = (
        ((df_hourly["Wind"] + df_hourly["Solar"]) / total_capacity)
        if total_capacity > 0
        else pd.Series(0, index=df_hourly.index)
    )

    return pd.DataFrame(
        {"CF_Wind": cf_wind, "CF_Solar": cf_solar, "CF_Combined": cf_combined}, index=df_hourly.index
    )


def detect_dunkelflaute_events(
    df_cf: pd.DataFrame, cf_threshold: float = 0.10, min_duration_hours: int = 24
) -> list:
    """Detect Dunkelflaute events: consecutive hours where combined CF < threshold.

    Args:
        df_cf: DataFrame with 'CF_Combined' column
        cf_threshold: Capacity factor threshold (default 0.10 = 10%)
        min_duration_hours: Minimum consecutive hours (default 24)

    Returns:
        List of events: [{start, end, duration_h, mean_cf, min_cf, severity}, ...]
    """
    # Flag Dunkelflaute hours: combined CF < threshold
    df_cf["is_dunkelflaute"] = df_cf["CF_Combined"] < cf_threshold

    # Find transitions (start/end of events)
    df_cf["event_change"] = df_cf["is_dunkelflaute"].astype(int).diff()

    events = []
    current_event = None

    for idx, row in df_cf.iterrows():
        if row["event_change"] == 1:  # Event start
            current_event = {
                "start": idx,
                "hours": 1,
                "cf_values": [row["CF_Combined"]],
            }
        elif row["event_change"] == -1:  # Event end
            if current_event:
                current_event["end"] = idx
                # Check if duration meets minimum
                if current_event["hours"] >= min_duration_hours:
                    mean_cf = np.mean(current_event["cf_values"])
                    min_cf = np.min(current_event["cf_values"])
                    severity = 1 - mean_cf  # Higher = more severe

                    events.append(
                        {
                            "start": current_event["start"],
                            "end": current_event["end"],
                            "duration_hours": current_event["hours"],
                            "duration_days": current_event["hours"] / 24,
                            "mean_cf": mean_cf,
                            "min_cf": min_cf,
                            "severity": severity,
                        }
                    )
                current_event = None
        elif row["is_dunkelflaute"] and current_event:  # Continuation
            current_event["hours"] += 1
            current_event["cf_values"].append(row["CF_Combined"])

    # Handle event ongoing at end of data
    if current_event and current_event["hours"] >= min_duration_hours:
        mean_cf = np.mean(current_event["cf_values"])
        min_cf = np.min(current_event["cf_values"])
        severity = 1 - mean_cf

        events.append(
            {
                "start": current_event["start"],
                "end": df_cf.index[-1],
                "duration_hours": current_event["hours"],
                "duration_days": current_event["hours"] / 24,
                "mean_cf": mean_cf,
                "min_cf": min_cf,
                "severity": severity,
            }
        )

    return events


def detect_all_years(
    cf_threshold: float = 0.10, min_duration_hours: int = 24
) -> pd.DataFrame:
    """Detect Dunkelflaute events across all years (2019-2024).

    Returns DataFrame with one row per event.
    """
    all_events = []

    for year in range(2019, 2025):
        print(f"\n{year}:", end=" ")

        try:
            # Load and process data
            df_hourly = load_generation_data(year)
            capacity = load_capacity_data(year)
            df_cf = compute_capacity_factors(df_hourly, capacity)

            # Detect events
            events = detect_dunkelflaute_events(df_cf, cf_threshold, min_duration_hours)

            # Add year to each event
            for event in events:
                event["year"] = year
                all_events.append(event)

            print(f"✓ {len(events)} events detected")

        except Exception as e:
            print(f"✗ Error: {e}")

    # Convert to DataFrame
    if all_events:
        df_events = pd.DataFrame(all_events)
        df_events = df_events.sort_values("start").reset_index(drop=True)
        return df_events
    else:
        return pd.DataFrame()


def print_event_summary(df_events: pd.DataFrame, cf_threshold: float, min_duration_hours: int):
    """Print summary statistics and full catalogue of detected events."""
    print("\n" + "=" * 100)
    print(f"DUNKELFLAUTE EVENT CATALOGUE (2019-2024)")
    print(f"Parameters: CF < {cf_threshold:.2f}, ≥ {min_duration_hours}h consecutive")
    print("=" * 100)

    if len(df_events) == 0:
        print("\nNo events detected.")
        return

    # Summary stats
    print(f"\nTotal events: {len(df_events)}")
    print(f"Total duration: {df_events['duration_days'].sum():.1f} days")
    print(f"Average duration: {df_events['duration_days'].mean():.1f} days ({df_events['duration_hours'].mean():.0f}h)")
    print(f"Average severity: {df_events['severity'].mean():.3f}")
    print(f"Longest event: {df_events['duration_days'].max():.1f} days ({df_events.loc[df_events['duration_days'].idxmax(), 'start']})")

    # By year
    print(f"\nEvents per year:")
    by_year = df_events.groupby("year").agg({
        "duration_days": "sum",
        "severity": "mean",
        "start": "count"
    })
    by_year.columns = ["Total_Days", "Avg_Severity", "Count"]
    print(by_year.to_string())

    # Full catalogue
    print(f"\n" + "-" * 100)
    print("FULL EVENT CATALOGUE:")
    print("-" * 100)
    for idx, row in df_events.iterrows():
        print(
            f"{idx+1:3d}. {row['start'].strftime('%Y-%m-%d %H:%M')} → {row['end'].strftime('%Y-%m-%d %H:%M')} | "
            f"{row['duration_days']:5.2f} days | CF: {row['mean_cf']:.3f} (min {row['min_cf']:.3f}) | "
            f"Severity: {row['severity']:.3f}"
        )

    print("=" * 100)


if __name__ == "__main__":
    print("\n" + "=" * 100)
    print("PHASE 2: DUNKELFLAUTE DETECTION (2019-2024)")
    print("=" * 100)
    print("Computing capacity factors and detecting Dunkelflaute events...\n")

    # Detect events (CF < 0.15, ≥ 24h) — calibrated threshold
    df_events = detect_all_years(cf_threshold=0.15, min_duration_hours=24)

    # Print results
    print_event_summary(df_events, cf_threshold=0.15, min_duration_hours=24)

    # Cache results
    os.makedirs("data/processed", exist_ok=True)
    df_events.to_parquet("data/processed/dunkelflaute_events.parquet", index=False)
    print(f"\n✓ Events cached to data/processed/dunkelflaute_events.parquet")
