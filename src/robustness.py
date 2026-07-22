"""Sensitivity analysis and robustness checks for Dunkelflaute detection."""

import pandas as pd
import numpy as np
from dunkelflaute import detect_dunkelflaute_events, load_generation_data, load_capacity_data, compute_capacity_factors


def sensitivity_threshold_analysis(cf_thresholds: list = None, min_duration: int = 24) -> pd.DataFrame:
    """
    Test Dunkelflaute detection across range of CF thresholds.

    Args:
        cf_thresholds: List of CF thresholds to test (default: 0.05 to 0.30 in 0.01 steps)
        min_duration: Minimum event duration in hours

    Returns:
        DataFrame with event counts and statistics per threshold
    """
    from .dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors, detect_dunkelflaute_events

    if cf_thresholds is None:
        cf_thresholds = np.arange(0.05, 0.31, 0.01)

    results = []

    print("\nTesting thresholds across 2019-2024...")
    for threshold in cf_thresholds:
        total_events = 0
        total_duration = 0
        event_list = []

        for year in range(2019, 2025):
            try:
                df_hourly = load_generation_data(year)
                capacity = load_capacity_data(year)
                df_cf = compute_capacity_factors(df_hourly, capacity)

                events = detect_dunkelflaute_events(df_cf, cf_threshold=threshold, min_duration_hours=min_duration)
                total_events += len(events)
                total_duration += sum(e["duration_days"] for e in events)
                event_list.extend(events)

            except Exception as e:
                pass

        mean_severity = np.mean([e["severity"] for e in event_list]) if event_list else 0
        mean_duration = np.mean([e["duration_days"] for e in event_list]) if event_list else 0

        results.append({
            "threshold": threshold,
            "n_events": total_events,
            "total_duration_days": total_duration,
            "mean_duration_days": mean_duration,
            "mean_severity": mean_severity,
            "pct_hours_flagged": total_duration / (365.25 * 6) * 100 if total_events > 0 else 0,
        })

        print(f"  CF < {threshold:.2f}: {total_events} events, {total_duration:.1f} days")

    return pd.DataFrame(results)


def sensitivity_duration_analysis(cf_threshold: float = 0.15, durations: list = None) -> pd.DataFrame:
    """
    Test Dunkelflaute detection across range of minimum durations.

    Args:
        cf_threshold: CF threshold (default 0.15)
        durations: List of minimum durations in hours (default: 6 to 72 in 6h steps)

    Returns:
        DataFrame with event statistics per duration threshold
    """
    if durations is None:
        durations = list(range(6, 73, 6))

    results = []

    print(f"\nTesting durations (CF < {cf_threshold:.2f}) across 2019-2024...")
    for duration in durations:
        total_events = 0
        total_event_hours = 0
        event_list = []

        for year in range(2019, 2025):
            try:
                df_hourly = load_generation_data(year)
                capacity = load_capacity_data(year)
                df_cf = compute_capacity_factors(df_hourly, capacity)

                events = detect_dunkelflaute_events(df_cf, cf_threshold=cf_threshold, min_duration_hours=duration)
                total_events += len(events)
                total_event_hours += sum(e["duration_hours"] for e in events)
                event_list.extend(events)

            except Exception as e:
                pass

        mean_severity = np.mean([e["severity"] for e in event_list]) if event_list else 0
        mean_duration = np.mean([e["duration_hours"] for e in event_list]) if event_list else 0

        results.append({
            "min_duration_hours": duration,
            "n_events": total_events,
            "total_event_hours": total_event_hours,
            "mean_duration_hours": mean_duration,
            "mean_severity": mean_severity,
            "pct_hours_flagged": total_event_hours / (365.25 * 24 * 6) * 100 if total_events > 0 else 0,
        })

        print(f"  ≥{duration}h: {total_events} events, {total_event_hours:.0f} hours ({total_event_hours/24:.1f} days)")

    return pd.DataFrame(results)


def seasonal_robustness(cf_threshold: float = 0.15, min_duration: int = 24, season: str = None) -> dict:
    """
    Test Dunkelflaute detection separately for different seasons.

    Args:
        cf_threshold: CF threshold
        min_duration: Minimum duration in hours
        season: 'winter' (Nov-Feb), 'spring' (Mar-May), 'summer' (Jun-Aug), 'fall' (Sep-Oct)
               or None for all

    Returns:
        Dictionary with seasonal statistics
    """
    season_map = {
        "winter": [11, 12, 1, 2],
        "spring": [3, 4, 5],
        "summer": [6, 7, 8],
        "fall": [9, 10],
    }

    seasons_to_check = {season: season_map[season]} if season else season_map

    results = {}

    for season_name, months in seasons_to_check.items():
        print(f"\nAnalyzing {season_name.upper()}...")
        total_events = 0
        total_duration = 0
        seasonal_events = []

        for year in range(2019, 2025):
            try:
                df_hourly = load_generation_data(year)
                capacity = load_capacity_data(year)
                df_cf = compute_capacity_factors(df_hourly, capacity)

                # Filter by season
                df_cf["month"] = df_cf.index.month
                df_seasonal = df_cf[df_cf["month"].isin(months)]

                events = detect_dunkelflaute_events(df_seasonal, cf_threshold=cf_threshold, min_duration_hours=min_duration)
                total_events += len(events)
                total_duration += sum(e["duration_days"] for e in events)
                seasonal_events.extend(events)

            except Exception as e:
                pass

        mean_severity = np.mean([e["severity"] for e in seasonal_events]) if seasonal_events else 0

        results[season_name] = {
            "n_events": total_events,
            "total_duration_days": total_duration,
            "mean_severity": mean_severity,
            "pct_of_season": total_duration / (365.25 / 4 * 6) * 100,  # Rough estimate
        }

        print(f"  {total_events} events, {total_duration:.1f} days total")

    return results


def bootstrap_confidence_intervals(cf_threshold: float = 0.15, min_duration: int = 24, n_bootstrap: int = 100) -> dict:
    """
    Bootstrap confidence intervals for event counts and severity.

    Simulates sampling with replacement across years to estimate uncertainty.

    Args:
        cf_threshold: CF threshold
        min_duration: Minimum duration
        n_bootstrap: Number of bootstrap resamples

    Returns:
        Dictionary with CI statistics
    """
    print(f"\nGenerating {n_bootstrap} bootstrap resamples (CF < {cf_threshold:.2f}, ≥{min_duration}h)...")

    bootstrap_results = {"n_events": [], "total_duration": [], "mean_severity": []}

    for b in range(n_bootstrap):
        # Resample years with replacement
        years_sample = np.random.choice(range(2019, 2025), size=6, replace=True)

        total_events = 0
        total_duration = 0
        all_events = []

        for year in years_sample:
            try:
                df_hourly = load_generation_data(year)
                capacity = load_capacity_data(year)
                df_cf = compute_capacity_factors(df_hourly, capacity)

                events = detect_dunkelflaute_events(df_cf, cf_threshold=cf_threshold, min_duration_hours=min_duration)
                total_events += len(events)
                total_duration += sum(e["duration_days"] for e in events)
                all_events.extend(events)

            except Exception as e:
                pass

        mean_severity = np.mean([e["severity"] for e in all_events]) if all_events else 0

        bootstrap_results["n_events"].append(total_events)
        bootstrap_results["total_duration"].append(total_duration)
        bootstrap_results["mean_severity"].append(mean_severity)

    # Compute CIs
    ci_dict = {}
    for key, values in bootstrap_results.items():
        values = np.array(values)
        ci_dict[key] = {
            "mean": np.mean(values),
            "ci_lower": np.percentile(values, 2.5),
            "ci_upper": np.percentile(values, 97.5),
            "std": np.std(values),
        }

    return ci_dict


def print_robustness_analysis(cf_threshold: float = 0.15, min_duration: int = 24):
    """Print comprehensive robustness analysis."""
    print("\n" + "="*90)
    print("ROBUSTNESS & SENSITIVITY ANALYSIS")
    print("="*90)

    # Threshold sensitivity
    print("\n1. THRESHOLD SENSITIVITY:")
    print("-" * 90)
    threshold_results = sensitivity_threshold_analysis()
    print(threshold_results.round(4).to_string(index=False))

    # Duration sensitivity
    print("\n2. DURATION SENSITIVITY:")
    print("-" * 90)
    duration_results = sensitivity_duration_analysis(cf_threshold=cf_threshold)
    print(duration_results.round(4).to_string(index=False))

    # Seasonal robustness
    print("\n3. SEASONAL ROBUSTNESS:")
    print("-" * 90)
    seasonal_results = seasonal_robustness(cf_threshold=cf_threshold, min_duration=min_duration)
    for season, stats in seasonal_results.items():
        print(f"\n  {season.upper()}:")
        for key, val in stats.items():
            print(f"    {key}: {val:.3f}" if isinstance(val, float) else f"    {key}: {val}")

    # Bootstrap CIs
    print("\n4. BOOTSTRAP CONFIDENCE INTERVALS (95%):")
    print(f"   (CF < {cf_threshold:.2f}, ≥{min_duration}h, 100 resamples)")
    print("-" * 90)
    ci_results = bootstrap_confidence_intervals(cf_threshold=cf_threshold, min_duration=min_duration, n_bootstrap=100)
    for key, stats in ci_results.items():
        print(f"\n  {key}:")
        print(f"    Mean: {stats['mean']:.2f}")
        print(f"    95% CI: [{stats['ci_lower']:.2f}, {stats['ci_upper']:.2f}]")
        print(f"    Std Dev: {stats['std']:.2f}")

    print("\n" + "="*90)

    return {
        "threshold_sensitivity": threshold_results,
        "duration_sensitivity": duration_results,
        "seasonal_robustness": seasonal_results,
        "bootstrap_ci": ci_results,
    }


if __name__ == "__main__":
    results = print_robustness_analysis()
