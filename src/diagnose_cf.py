"""Diagnostic script to analyze capacity factor distribution and calibrate thresholds."""

import pandas as pd
import numpy as np
from dunkelflaute import load_generation_data, load_capacity_data, compute_capacity_factors, detect_dunkelflaute_events

# Check 2024 specifically (most recent year)
print("Analyzing 2024 Capacity Factors...\n")
df_hourly = load_generation_data(2024)
capacity = load_capacity_data(2024)
df_cf = compute_capacity_factors(df_hourly, capacity)

print("Capacity Factors - 2024 Statistics:")
print(f"  Wind CF:      mean={df_cf['CF_Wind'].mean():.3f}, median={df_cf['CF_Wind'].median():.3f}, min={df_cf['CF_Wind'].min():.3f}, max={df_cf['CF_Wind'].max():.3f}")
print(f"  Solar CF:     mean={df_cf['CF_Solar'].mean():.3f}, median={df_cf['CF_Solar'].median():.3f}, min={df_cf['CF_Solar'].min():.3f}, max={df_cf['CF_Solar'].max():.3f}")
print(f"  Combined CF:  mean={df_cf['CF_Combined'].mean():.3f}, median={df_cf['CF_Combined'].median():.3f}, min={df_cf['CF_Combined'].min():.3f}, max={df_cf['CF_Combined'].max():.3f}")

print("\nPercentiles (Combined CF):")
for pct in [1, 5, 10, 25, 50, 75, 90, 95, 99]:
    val = df_cf["CF_Combined"].quantile(pct / 100)
    print(f"  {pct:2d}th percentile: {val:.3f}")

print("\nNov-Dec 2024 analysis:")
nov_dec = df_cf["2024-11-01":"2024-12-31"]
print(f"  Hours: {len(nov_dec)}")
print(f"  Mean CF: {nov_dec['CF_Combined'].mean():.3f}")
print(f"  Min CF:  {nov_dec['CF_Combined'].min():.3f}")
print(f"  Hours with CF < 0.05: {len(nov_dec[nov_dec['CF_Combined'] < 0.05])} ({len(nov_dec[nov_dec['CF_Combined'] < 0.05])/len(nov_dec)*100:.1f}%)")
print(f"  Hours with CF < 0.10: {len(nov_dec[nov_dec['CF_Combined'] < 0.10])} ({len(nov_dec[nov_dec['CF_Combined'] < 0.10])/len(nov_dec)*100:.1f}%)")

# Try lower thresholds to see what events we get
print("\n" + "=" * 80)
print("Testing different thresholds:")
print("=" * 80)

for threshold in [0.05, 0.08, 0.10, 0.15, 0.20]:
    events = detect_dunkelflaute_events(df_cf, cf_threshold=threshold, min_duration_hours=24)
    print(f"\nThreshold CF < {threshold:.2f}, ≥ 24h:")
    if len(events) > 0:
        print(f"  Found {len(events)} events")
        for i, evt in enumerate(events[:3]):  # Show first 3
            print(f"    {i+1}. {evt['start'].strftime('%Y-%m-%d %H:%M')} → {evt['end'].strftime('%Y-%m-%d %H:%M')}, {evt['duration_days']:.1f} days, severity={evt['severity']:.3f}")
    else:
        print(f"  No events found")

# Try shorter durations
print("\n" + "=" * 80)
print("Testing different durations (threshold=0.10):")
print("=" * 80)

for duration in [6, 12, 24, 48]:
    events = detect_dunkelflaute_events(df_cf, cf_threshold=0.10, min_duration_hours=duration)
    print(f"\nDuration ≥ {duration}h, CF < 0.10:")
    print(f"  Found {len(events)} events")
    if len(events) > 0:
        print(f"  Total duration: {sum(e['duration_days'] for e in events):.1f} days")
