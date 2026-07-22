"""Visualization of capacity factors and Dunkelflaute events."""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
try:
    from .cf_statistics import load_all_cf_data, cf_distribution_stats
except ImportError:
    from cf_statistics import load_all_cf_data, cf_distribution_stats
import os


def set_style():
    """Set consistent plot style."""
    sns.set_style("whitegrid")
    sns.set_palette("husl")
    plt.rcParams["figure.figsize"] = (14, 8)
    plt.rcParams["font.size"] = 10


def plot_cf_timeseries(df_cf: pd.DataFrame, events_df: pd.DataFrame = None):
    """Plot CF time series with Dunkelflaute events highlighted."""
    fig, ax = plt.subplots(figsize=(16, 6))

    # Reset index to get datetime
    df_plot = df_cf.reset_index()

    # Plot combined CF
    ax.plot(df_plot.index, df_plot["CF_Combined"], label="Combined CF", linewidth=0.5, alpha=0.7)

    # Threshold line
    ax.axhline(y=0.15, color="red", linestyle="--", label="Dunkelflaute Threshold (CF=0.15)", linewidth=2)

    # Highlight events if provided
    if events_df is not None:
        for idx, event in events_df.iterrows():
            ax.axvspan(event["start"], event["end"], alpha=0.2, color="red", label="Dunkelflaute Event" if idx == 0 else "")

    ax.set_xlabel("Date")
    ax.set_ylabel("Capacity Factor")
    ax.set_title("Combined Wind+Solar Capacity Factor (2019-2024) with Dunkelflaute Events")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/cf_timeseries.png", dpi=300)
    print("[OK] Saved: figures/cf_timeseries.png")
    plt.close()


def plot_cf_distribution():
    """Plot distribution of capacity factors."""
    df_cf = load_all_cf_data()
    combined_cf = df_cf["CF_Combined"]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Histogram
    axes[0, 0].hist(combined_cf, bins=100, edgecolor="black", alpha=0.7)
    axes[0, 0].axvline(combined_cf.mean(), color="red", linestyle="--", linewidth=2, label=f"Mean: {combined_cf.mean():.3f}")
    axes[0, 0].axvline(combined_cf.median(), color="green", linestyle="--", linewidth=2, label=f"Median: {combined_cf.median():.3f}")
    axes[0, 0].set_xlabel("Capacity Factor")
    axes[0, 0].set_ylabel("Frequency (hours)")
    axes[0, 0].set_title("Histogram of Combined CF")
    axes[0, 0].legend()

    # Log scale histogram
    axes[0, 1].hist(combined_cf, bins=100, edgecolor="black", alpha=0.7)
    axes[0, 1].set_yscale("log")
    axes[0, 1].set_xlabel("Capacity Factor")
    axes[0, 1].set_ylabel("Frequency (hours, log scale)")
    axes[0, 1].set_title("Histogram (Log Scale)")

    # Q-Q plot
    from scipy import stats as sp_stats
    sp_stats.probplot(combined_cf, dist="norm", plot=axes[1, 0])
    axes[1, 0].set_title("Q-Q Plot vs Normal Distribution")

    # Box plot by year
    df_yearly = df_cf.reset_index()
    df_yearly.boxplot(column="CF_Combined", by="Year", ax=axes[1, 1])
    axes[1, 1].set_xlabel("Year")
    axes[1, 1].set_ylabel("Capacity Factor")
    axes[1, 1].set_title("Box Plot by Year")
    plt.suptitle("")  # Remove default title

    plt.tight_layout()
    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/cf_distribution.png", dpi=300)
    print("[OK] Saved: figures/cf_distribution.png")
    plt.close()


def plot_seasonal_heatmap():
    """Plot heatmap of CF by month and hour."""
    df_cf = load_all_cf_data()
    df_cf = df_cf.reset_index()

    # Create pivot table
    pivot = df_cf.pivot_table(values="CF_Combined", index="Hour", columns="Month", aggfunc="mean")
    pivot.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(pivot, cmap="RdYlGn", ax=ax, cbar_kws={"label": "Mean CF"}, vmin=0, vmax=1)
    ax.set_title("Mean Capacity Factor by Hour and Month (2019-2024)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Hour of Day (UTC)")

    plt.tight_layout()
    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/cf_seasonal_heatmap.png", dpi=300)
    print("[OK] Saved: figures/cf_seasonal_heatmap.png")
    plt.close()


def plot_event_statistics(events_df: pd.DataFrame):
    """Plot Dunkelflaute event characteristics."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Duration histogram
    axes[0, 0].bar(range(len(events_df)), events_df["duration_days"], color="steelblue", edgecolor="black")
    axes[0, 0].set_xlabel("Event #")
    axes[0, 0].set_ylabel("Duration (days)")
    axes[0, 0].set_title("Dunkelflaute Event Durations")
    axes[0, 0].grid(True, alpha=0.3, axis="y")

    # Severity scatter
    axes[0, 1].scatter(events_df["duration_days"], events_df["severity"], s=100, alpha=0.6, edgecolor="black")
    for i, row in events_df.iterrows():
        axes[0, 1].annotate(f"{row['year']}", (row["duration_days"], row["severity"]),
                           fontsize=9, ha="center", va="center")
    axes[0, 1].set_xlabel("Duration (days)")
    axes[0, 1].set_ylabel("Severity (1 - mean CF)")
    axes[0, 1].set_title("Event Duration vs. Severity")
    axes[0, 1].grid(True, alpha=0.3)

    # Mean CF distribution
    axes[1, 0].bar(range(len(events_df)), events_df["mean_cf"], color="coral", edgecolor="black")
    axes[1, 0].set_xlabel("Event #")
    axes[1, 0].set_ylabel("Mean Capacity Factor")
    axes[1, 0].set_title("Mean CF During Events")
    axes[1, 0].grid(True, alpha=0.3, axis="y")

    # Events by year
    events_by_year = events_df.groupby("year").size()
    axes[1, 1].bar(events_by_year.index, events_by_year.values, color="mediumseagreen", edgecolor="black")
    axes[1, 1].set_xlabel("Year")
    axes[1, 1].set_ylabel("Number of Events")
    axes[1, 1].set_title("Dunkelflaute Events by Year")
    axes[1, 1].set_xticks(range(2019, 2025))
    axes[1, 1].grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/event_statistics.png", dpi=300)
    print("[OK] Saved: figures/event_statistics.png")
    plt.close()


def plot_wind_vs_solar():
    """Plot wind CF vs solar CF scatter and marginals."""
    df_cf = load_all_cf_data()
    df_sample = df_cf.sample(min(10000, len(df_cf)))  # Sample for clarity

    fig = plt.figure(figsize=(12, 10))
    gs = fig.add_gridspec(3, 3, hspace=0.05, wspace=0.05)

    # Main scatter plot
    ax_main = fig.add_subplot(gs[1:, :-1])
    scatter = ax_main.scatter(df_sample["CF_Wind"], df_sample["CF_Solar"],
                             c=df_sample["CF_Combined"], cmap="viridis",
                             alpha=0.5, s=10, edgecolors="none")
    ax_main.set_xlabel("Wind Capacity Factor")
    ax_main.set_ylabel("Solar Capacity Factor")
    ax_main.set_title("Wind vs Solar Capacity Factors")
    ax_main.grid(True, alpha=0.3)
    plt.colorbar(scatter, ax=ax_main, label="Combined CF")

    # Top histogram (wind)
    ax_top = fig.add_subplot(gs[0, :-1], sharex=ax_main)
    ax_top.hist(df_cf["CF_Wind"], bins=100, color="steelblue", alpha=0.7, edgecolor="black")
    ax_top.set_ylabel("Frequency")
    ax_top.set_title("Wind CF Distribution")
    ax_top.tick_params(labelbottom=False)
    ax_top.grid(True, alpha=0.3, axis="y")

    # Right histogram (solar)
    ax_right = fig.add_subplot(gs[1:, -1], sharey=ax_main)
    ax_right.hist(df_cf["CF_Solar"], bins=100, orientation="horizontal",
                  color="orange", alpha=0.7, edgecolor="black")
    ax_right.set_xlabel("Frequency")
    ax_right.set_title("Solar CF")
    ax_right.tick_params(labelleft=False)
    ax_right.grid(True, alpha=0.3, axis="x")

    plt.tight_layout()
    os.makedirs("figures", exist_ok=True)
    plt.savefig("figures/wind_vs_solar.png", dpi=300)
    print("[OK] Saved: figures/wind_vs_solar.png")
    plt.close()


def generate_all_visualizations(events_df: pd.DataFrame = None):
    """Generate all visualization figures."""
    print("\n" + "="*80)
    print("GENERATING VISUALIZATIONS")
    print("="*80)

    set_style()

    print("\n1. Loading data...")
    df_cf = load_all_cf_data()

    print("2. Creating plots...")
    plot_cf_distribution()
    plot_seasonal_heatmap()
    plot_wind_vs_solar()

    if events_df is not None:
        plot_cf_timeseries(df_cf, events_df)
        plot_event_statistics(events_df)
    else:
        print("  (Skipping event plots—no events data provided)")

    print("\n[OK] All visualizations saved to figures/")


if __name__ == "__main__":
    generate_all_visualizations()
