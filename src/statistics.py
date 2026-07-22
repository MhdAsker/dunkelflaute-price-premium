"""Statistical analysis of capacity factors and Dunkelflaute characteristics."""

import pandas as pd
import numpy as np
from scipy import stats
import os


def load_all_cf_data() -> pd.DataFrame:
    """Load and concatenate CF data for all years."""
    from dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors

    all_cf = []
    for year in range(2019, 2025):
        df_hourly = load_generation_data(year)
        capacity = load_capacity_data(year)
        df_cf = compute_capacity_factors(df_hourly, capacity)
        df_cf["Year"] = year
        df_cf["Month"] = df_cf.index.month
        df_cf["Hour"] = df_cf.index.hour
        df_cf["DayOfWeek"] = df_cf.index.dayofweek  # 0=Mon, 6=Sun
        all_cf.append(df_cf)

    return pd.concat(all_cf, ignore_index=False)


def cf_distribution_stats(df_cf: pd.DataFrame) -> dict:
    """Compute comprehensive statistics on CF distribution."""
    combined_cf = df_cf["CF_Combined"]

    stats_dict = {
        "mean": combined_cf.mean(),
        "median": combined_cf.median(),
        "std": combined_cf.std(),
        "min": combined_cf.min(),
        "max": combined_cf.max(),
        "q01": combined_cf.quantile(0.01),
        "q05": combined_cf.quantile(0.05),
        "q10": combined_cf.quantile(0.10),
        "q25": combined_cf.quantile(0.25),
        "q75": combined_cf.quantile(0.75),
        "q90": combined_cf.quantile(0.90),
        "q95": combined_cf.quantile(0.95),
        "q99": combined_cf.quantile(0.99),
        "skewness": combined_cf.skew(),
        "kurtosis": combined_cf.kurtosis(),
    }

    # Count of hours below various thresholds
    for threshold in [0.05, 0.10, 0.15, 0.20, 0.25]:
        count = (combined_cf < threshold).sum()
        pct = count / len(combined_cf) * 100
        stats_dict[f"below_{threshold:.2f}"] = count
        stats_dict[f"below_{threshold:.2f}_pct"] = pct

    return stats_dict


def seasonal_statistics(df_cf: pd.DataFrame) -> pd.DataFrame:
    """Compute CF statistics by month."""
    seasonal_stats = df_cf.groupby("Month")["CF_Combined"].agg([
        "count", "mean", "median", "std", "min", "max",
        ("q10", lambda x: x.quantile(0.10)),
        ("q90", lambda x: x.quantile(0.90))
    ])

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    seasonal_stats.index = [month_names[i-1] for i in seasonal_stats.index]

    return seasonal_stats


def hourly_patterns(df_cf: pd.DataFrame) -> pd.DataFrame:
    """Compute CF statistics by hour of day."""
    hourly_stats = df_cf.groupby("Hour")["CF_Combined"].agg([
        "count", "mean", "median", "std",
        ("q10", lambda x: x.quantile(0.10)),
        ("q90", lambda x: x.quantile(0.90))
    ])

    return hourly_stats


def weekday_analysis(df_cf: pd.DataFrame) -> pd.DataFrame:
    """Compute CF statistics by day of week."""
    dow_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = df_cf.groupby("DayOfWeek")["CF_Combined"].agg([
        "count", "mean", "median", "std", "min", "max",
        ("q10", lambda x: x.quantile(0.10)),
        ("q90", lambda x: x.quantile(0.90))
    ])
    dow_stats.index = [dow_names[i] for i in dow_stats.index]

    return dow_stats


def yearly_trend(df_cf: pd.DataFrame) -> pd.DataFrame:
    """Compute CF statistics by year."""
    yearly_stats = df_cf.groupby("Year")["CF_Combined"].agg([
        "count", "mean", "median", "std", "min", "max",
        ("q10", lambda x: x.quantile(0.10)),
        ("q90", lambda x: x.quantile(0.90))
    ])

    return yearly_stats


def print_comprehensive_stats():
    """Print all statistical analyses."""
    print("\nLoading CF data across all years...")
    df_cf = load_all_cf_data()

    print("\n" + "="*90)
    print("COMPREHENSIVE CAPACITY FACTOR STATISTICS (2019-2024)")
    print("="*90)

    # Overall distribution
    print("\n1. OVERALL DISTRIBUTION:")
    print("-" * 90)
    stats_dict = cf_distribution_stats(df_cf)
    print(f"  Mean:     {stats_dict['mean']:.4f}")
    print(f"  Median:   {stats_dict['median']:.4f}")
    print(f"  Std Dev:  {stats_dict['std']:.4f}")
    print(f"  Range:    {stats_dict['min']:.4f} to {stats_dict['max']:.4f}")
    print(f"  Skewness: {stats_dict['skewness']:.4f}")
    print(f"  Kurtosis: {stats_dict['kurtosis']:.4f}")

    print("\n  Percentiles:")
    for pct in [1, 5, 10, 25, 75, 90, 95, 99]:
        key = f"q{pct:02d}"
        print(f"    {pct:2d}th: {stats_dict[key]:.4f}")

    print("\n  Hours below various thresholds:")
    for threshold in [0.05, 0.10, 0.15, 0.20, 0.25]:
        count = stats_dict[f"below_{threshold:.2f}"]
        pct = stats_dict[f"below_{threshold:.2f}_pct"]
        print(f"    CF < {threshold:.2f}: {count:6.0f} hours ({pct:5.2f}%)")

    # Seasonal patterns
    print("\n2. SEASONAL PATTERNS (by Month):")
    print("-" * 90)
    seasonal = seasonal_statistics(df_cf)
    print(seasonal.round(4).to_string())

    # Hourly patterns
    print("\n3. DIURNAL PATTERNS (by Hour of Day):")
    print("-" * 90)
    hourly = hourly_patterns(df_cf)
    print(hourly.round(4).to_string())

    # Weekday analysis
    print("\n4. WEEKDAY ANALYSIS:")
    print("-" * 90)
    weekday = weekday_analysis(df_cf)
    print(weekday.round(4).to_string())

    # Yearly trend
    print("\n5. YEARLY TREND (2019-2024):")
    print("-" * 90)
    yearly = yearly_trend(df_cf)
    print(yearly.round(4).to_string())

    # Trend analysis
    print("\n6. TREND ANALYSIS:")
    print("-" * 90)
    yearly_means = yearly["mean"].values
    years = np.arange(len(yearly_means))
    slope, intercept, r_value, p_value, std_err = stats.linregress(years, yearly_means)

    trend_direction = "↑ INCREASING" if slope > 0 else "↓ DECREASING"
    print(f"  Linear trend: {trend_direction}")
    print(f"  Slope: {slope:.6f} CF/year")
    print(f"  R²: {r_value**2:.4f}")
    print(f"  P-value: {p_value:.6f} ({'Significant' if p_value < 0.05 else 'Not significant'} at α=0.05)")
    print(f"  Std Error: {std_err:.6f}")

    print("\n" + "="*90)

    return {
        "cf_data": df_cf,
        "stats": stats_dict,
        "seasonal": seasonal,
        "hourly": hourly,
        "weekday": weekday,
        "yearly": yearly,
        "trend": {"slope": slope, "r_squared": r_value**2, "p_value": p_value}
    }


if __name__ == "__main__":
    results = print_comprehensive_stats()
