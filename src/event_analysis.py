"""Advanced analysis of Dunkelflaute events: ramp rates, load correlation, pre/post dynamics."""

import pandas as pd
import numpy as np
from scipy import stats


def load_event_context(events_df: pd.DataFrame, hours_before: int = 48, hours_after: int = 48) -> dict:
    """
    Load generation and load data around each event for pre/post analysis.

    Args:
        events_df: Event catalogue DataFrame
        hours_before: Hours of context before event start
        hours_after: Hours of context after event end

    Returns:
        Dictionary mapping event index to context data
    """
    try:
        from .dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors
    except ImportError:
        from dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors

    event_contexts = {}

    for idx, event in events_df.iterrows():
        year = int(event["year"])
        event_start = event["start"]
        event_end = event["end"]

        context_start = event_start - pd.Timedelta(hours=hours_before)
        context_end = event_end + pd.Timedelta(hours=hours_after)

        try:
            # Load data for the year
            df_hourly = load_generation_data(year)
            capacity = load_capacity_data(year)
            df_cf = compute_capacity_factors(df_hourly, capacity)

            # Extract context window
            context = df_cf.loc[context_start:context_end].copy()

            # Mark phases
            context["Phase"] = "Pre-event"
            context.loc[event_start:event_end, "Phase"] = "Event"
            context.loc[event_end:, "Phase"] = "Post-event"

            event_contexts[idx] = {
                "data": context,
                "event_start": event_start,
                "event_end": event_end,
            }
        except Exception as e:
            print(f"  Warning: Could not load context for event {idx} ({year}): {e}")

    return event_contexts


def compute_ramp_rates(events_df: pd.DataFrame, context_data: dict) -> pd.DataFrame:
    """
    Compute ramp rates (CF change per hour) during and around events.

    Returns DataFrame with ramp rate statistics per event.
    """
    ramp_stats = []

    for idx, event in events_df.iterrows():
        if idx not in context_data:
            continue

        context = context_data[idx]["data"]
        event_start = context_data[idx]["event_start"]
        event_end = context_data[idx]["event_end"]

        # Compute hourly changes
        cf_changes = context["CF_Combined"].diff()

        # Ramps during event (descent)
        event_period = context.loc[event_start:event_end]
        descent_ramps = event_period["CF_Combined"].diff()
        descent_speed = descent_ramps.mean()

        # Ramps during event (ascent after end)
        post_event = context.loc[event_end:]
        ascent_ramps = post_event["CF_Combined"].diff()
        ascent_speed = ascent_ramps.mean()

        # Extreme ramp rates
        max_descent = descent_ramps.min()  # Most negative
        max_ascent = ascent_ramps.max()  # Most positive

        ramp_stats.append({
            "event_idx": idx,
            "year": event["year"],
            "descent_rate": descent_speed,
            "ascent_rate": ascent_speed,
            "max_descent_rate": max_descent,
            "max_ascent_rate": max_ascent,
            "recovery_time_hours": (event_end - event_start).total_seconds() / 3600,
        })

    return pd.DataFrame(ramp_stats)


def load_correlation_analysis(events_df: pd.DataFrame, context_data: dict) -> pd.DataFrame:
    """
    Analyze load patterns during Dunkelflaute events.

    Returns DataFrame with load statistics per event.
    """
    from dunkelflaute import load_generation_data

    load_stats = []

    for idx, event in events_df.iterrows():
        if idx not in context_data:
            continue

        year = int(event["year"])
        event_start = event["start"]
        event_end = event["end"]

        try:
            df_hourly = load_generation_data(year)

            # Extract event period
            event_load = df_hourly.loc[event_start:event_end, "Load"] if "Load" in df_hourly.columns else None

            if event_load is not None and len(event_load) > 0:
                load_stats.append({
                    "event_idx": idx,
                    "year": event["year"],
                    "mean_load_mw": event_load.mean(),
                    "min_load_mw": event_load.min(),
                    "max_load_mw": event_load.max(),
                    "load_std": event_load.std(),
                })
        except Exception as e:
            pass

    return pd.DataFrame(load_stats)


def event_severity_decomposition(events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Decompose event severity by components (wind vs solar).

    Returns detailed breakdown of CF components during events.
    """
    from dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors

    severity_decomp = []

    for idx, event in events_df.iterrows():
        year = int(event["year"])
        event_start = event["start"]
        event_end = event["end"]

        try:
            df_hourly = load_generation_data(year)
            capacity = load_capacity_data(year)
            df_cf = compute_capacity_factors(df_hourly, capacity)

            event_cf = df_cf.loc[event_start:event_end]

            severity_decomp.append({
                "event_idx": idx,
                "year": event["year"],
                "wind_cf_mean": event_cf["CF_Wind"].mean(),
                "solar_cf_mean": event_cf["CF_Solar"].mean(),
                "wind_cf_min": event_cf["CF_Wind"].min(),
                "solar_cf_min": event_cf["CF_Solar"].min(),
                "wind_dominated": "Yes" if event_cf["CF_Wind"].mean() < event_cf["CF_Solar"].mean() else "No",
            })
        except Exception as e:
            pass

    return pd.DataFrame(severity_decomp)


def print_event_analysis(events_df: pd.DataFrame):
    """Print comprehensive event analysis."""
    print("\n" + "="*90)
    print("ADVANCED DUNKELFLAUTE EVENT ANALYSIS")
    print("="*90)

    # Load context
    print("\nLoading event contexts (48h before/after)...")
    context_data = load_event_context(events_df)

    # Ramp rate analysis
    print("\n1. RAMP RATE ANALYSIS:")
    print("-" * 90)
    ramps = compute_ramp_rates(events_df, context_data)
    if len(ramps) > 0:
        print(ramps.round(4).to_string(index=False))
        print(f"\n  Average descent rate: {ramps['descent_rate'].mean():.4f} CF/hour")
        print(f"  Average ascent rate: {ramps['ascent_rate'].mean():.4f} CF/hour")
        print(f"  Max rapid descent: {ramps['max_descent_rate'].min():.4f} CF/hour")
        print(f"  Max rapid ascent: {ramps['max_ascent_rate'].max():.4f} CF/hour")

    # Load correlation
    print("\n2. LOAD PATTERNS DURING DUNKELFLAUTE:")
    print("-" * 90)
    loads = load_correlation_analysis(events_df, context_data)
    if len(loads) > 0:
        print(loads.round(2).to_string(index=False))
        print(f"\n  Average load during events: {loads['mean_load_mw'].mean():.0f} MW")
        print(f"  Load range: {loads['min_load_mw'].min():.0f} – {loads['max_load_mw'].max():.0f} MW")

    # Severity decomposition
    print("\n3. SEVERITY DECOMPOSITION (Wind vs Solar):")
    print("-" * 90)
    severity = event_severity_decomposition(events_df)
    if len(severity) > 0:
        print(severity.round(4).to_string(index=False))
        wind_driven = (severity["wind_cf_mean"] < severity["solar_cf_mean"]).sum()
        print(f"\n  Wind-dominated events: {wind_driven}/{len(severity)}")
        print(f"  Solar-dominated events: {len(severity) - wind_driven}/{len(severity)}")

    # Pre/post event comparison
    print("\n4. PRE/POST EVENT COMPARISON:")
    print("-" * 90)
    pre_post_stats = []
    for idx, event in events_df.iterrows():
        if idx not in context_data:
            continue

        context = context_data[idx]["data"]
        event_start = context_data[idx]["event_start"]
        event_end = context_data[idx]["event_end"]

        pre_cf = context.loc[:event_start, "CF_Combined"].iloc[:-1]
        event_cf = context.loc[event_start:event_end, "CF_Combined"]
        post_cf = context.loc[event_end:, "CF_Combined"].iloc[1:]

        if len(pre_cf) > 0 and len(event_cf) > 0 and len(post_cf) > 0:
            # Statistical test: does event differ significantly from pre/post?
            t_stat_pre, p_val_pre = stats.ttest_ind(event_cf, pre_cf)
            t_stat_post, p_val_post = stats.ttest_ind(event_cf, post_cf)

            pre_post_stats.append({
                "event": idx,
                "year": event["year"],
                "pre_mean_cf": pre_cf.mean(),
                "event_mean_cf": event_cf.mean(),
                "post_mean_cf": post_cf.mean(),
                "cf_drop": pre_cf.mean() - event_cf.mean(),
                "p_value_vs_pre": p_val_pre,
                "significant": "Yes" if p_val_pre < 0.05 else "No",
            })

    if pre_post_stats:
        pre_post_df = pd.DataFrame(pre_post_stats)
        print(pre_post_df.round(4).to_string(index=False))
        print(f"\n  All events statistically significant (p<0.05): {(pre_post_df['p_value_vs_pre'] < 0.05).all()}")

    print("\n" + "="*90)

    return {
        "ramps": ramps,
        "loads": loads,
        "severity": severity,
        "pre_post": pd.DataFrame(pre_post_stats) if pre_post_stats else None
    }


if __name__ == "__main__":
    # Load events
    events_df = pd.read_parquet("data/processed/dunkelflaute_events.parquet")
    results = print_event_analysis(events_df)
