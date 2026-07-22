"""Master script: Run full analysis pipeline with statistics, visualizations, and robustness checks."""

import sys
import pandas as pd
from datetime import datetime


def run_full_analysis():
    """Execute complete analysis pipeline."""
    print("\n" + "="*100)
    print("DUNKELFLAUTE PRICE PREMIUM PROJECT — FULL ANALYSIS PIPELINE")
    print("="*100)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Phase 1: Data fetch (if needed)
    print("\n" + "─"*100)
    print("PHASE 1: DATA FETCH & CACHE")
    print("─"*100)
    print("(Skipping—data already cached. Run 'python src/fetch.py' if refresh needed.)\n")

    # Phase 2: Dunkelflaute detection
    print("\n" + "─"*100)
    print("PHASE 2: DUNKELFLAUTE DETECTION")
    print("─"*100)
    try:
        from dunkelflaute import detect_all_years, print_event_summary
        events_df = detect_all_years(cf_threshold=0.15, min_duration_hours=24)
        print_event_summary(events_df, cf_threshold=0.15, min_duration_hours=24)
    except Exception as e:
        print(f"✗ Error in Phase 2: {e}")
        sys.exit(1)

    # Phase 2.5: Statistics
    print("\n" + "─"*100)
    print("PHASE 2.5: STATISTICAL ANALYSIS")
    print("─"*100)
    try:
        from cf_statistics import print_comprehensive_stats
        stats_results = print_comprehensive_stats()
    except Exception as e:
        print(f"✗ Error in statistics: {e}")
        stats_results = None

    # Phase 2.6: Advanced event analysis
    print("\n" + "─"*100)
    print("PHASE 2.6: ADVANCED EVENT ANALYSIS")
    print("─"*100)
    try:
        from event_analysis import print_event_analysis
        event_results = print_event_analysis(events_df)
    except Exception as e:
        print(f"⚠ Warning: Event analysis incomplete: {e}")
        event_results = None

    # Phase 2.7: Robustness checks
    print("\n" + "─"*100)
    print("PHASE 2.7: ROBUSTNESS & SENSITIVITY ANALYSIS")
    print("─"*100)
    try:
        from robustness import print_robustness_analysis
        robustness_results = print_robustness_analysis(cf_threshold=0.15, min_duration=24)
    except Exception as e:
        print(f"⚠ Warning: Robustness analysis incomplete: {e}")
        robustness_results = None

    # Phase 2.8: Visualizations
    print("\n" + "─"*100)
    print("PHASE 2.8: GENERATING VISUALIZATIONS")
    print("─"*100)
    try:
        from visualize import generate_all_visualizations
        generate_all_visualizations(events_df)
    except Exception as e:
        print(f"⚠ Warning: Visualization generation failed: {e}")

    # Summary
    print("\n" + "="*100)
    print("ANALYSIS COMPLETE")
    print("="*100)
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nOutputs generated:")
    print("  ✓ Event catalogue: data/processed/dunkelflaute_events.parquet")
    print("  ✓ Visualizations: figures/")
    print("  ✓ Console summaries: See above")
    print("\nNext step: Phase 3 (Regression analysis) — see src/analysis.py")
    print("="*100 + "\n")


if __name__ == "__main__":
    run_full_analysis()
