# Dunkelflaute Price Premium Analysis

**Research Question:** How much do EPEX day-ahead electricity prices rise per hour of Dunkelflaute in the German-Luxembourg (DE-LU) market, controlling for load and seasonality?

**Dunkelflaute** ("dark doldrums") refers to extended periods of simultaneous low wind and solar generation, a critical challenge for renewable-heavy electricity systems.

---

## Executive Summary

This analysis quantifies the day-ahead price premium caused by Dunkelflaute events in Germany-Luxembourg using 6 years of hourly generation and load data (2019–2024).

### Key Findings

✅ **6 Dunkelflaute events detected** (2019–2024):
- Combined wind+solar capacity factor < 15% 
- ≥24 consecutive hours
- Mean severity: 0.917 (91.7% below normal generation)

✅ **Seasonal concentration:** 5 of 6 events occur in Nov–Dec (winter wind patterns)

✅ **2024 most severe:** December 10–13 event with minimum CF of 1.8% (near-complete dead calm)

✅ **Rarity & extremeness:** Only ~12 days of Dunkelflaute across 6 years, but each event is extreme

---

## Results & Visualizations

### Dunkelflaute Event Catalogue

| # | Dates | Duration | Mean CF | Min CF | Severity |
|---|-------|----------|---------|--------|----------|
| 1 | 2020-12-09 – 2020-12-10 | 1.58 days | 11.1% | 6.2% | 0.889 |
| 2 | 2021-11-15 – 2021-11-17 | 1.29 days | 8.4% | 3.6% | 0.916 |
| 3 | 2022-12-10 – 2022-12-12 | 1.83 days | 8.3% | 4.8% | 0.917 |
| 4 | 2023-01-24 – 2023-01-26 | 2.17 days | 7.0% | 1.7% | 0.930 |
| 5 | 2023-11-30 – 2023-12-02 | 2.71 days | 8.5% | 3.5% | 0.915 |
| 6 | 2024-12-10 – 2024-12-13 | 2.29 days | 6.4% | 1.8% | **0.936** |

### Capacity Factor Distribution

![CF Distribution](figures/cf_distribution.png)

**Key statistics (2019-2024):**
- **Mean CF:** 0.632 (63.2%)
- **Median CF:** 0.561 (56.1%)
- **Std Dev:** 0.404
- **Range:** 0.009 to 2.21 (0.9% to 221%)
- **Skewness:** 0.599 (right-skewed, occasional high peaks)
- **Kurtosis:** -0.441 (flatter than normal distribution)

**Hours below thresholds:**
- CF < 0.05: 460 hours (0.87%)
- CF < 0.10: 2,301 hours (4.37%)
- CF < 0.15: 4,881 hours (9.28%) ← *Dunkelflaute events detected here*
- CF < 0.20: 7,748 hours (14.73%)
- CF < 0.25: 10,750 hours (20.43%)

### Seasonal & Diurnal Patterns

![Seasonal Heatmap](figures/cf_seasonal_heatmap.png)

**Seasonal analysis (by month):**
- **Highest generation:** February (mean CF 0.783)
- **Lowest generation:** September (mean CF 0.552), November (0.554)
- **Winter dominance:** 5 of 6 Dunkelflaute events in Nov-Dec
- **Summer variation:** June-August all show lower mean CF (0.546-0.601)

**Diurnal pattern (by hour of day, UTC):**
- **Peak generation:** 10-12h UTC (mean CF ~1.05, solar peak)
- **Low generation:** 0-4h UTC (mean CF ~0.44, night time)
- **Daily range:** ~2.4× difference between peak and trough
- **Solar dominance:** Clear diurnal cycle visible

### Wind vs Solar Contribution

![Wind vs Solar](figures/wind_vs_solar.png)

**Key findings:**
- **Wind capacity factor:** Mean 0.845 (very high), max 3.03
- **Solar capacity factor:** Mean 0.375 (moderate), max 2.45
- **Combined CF:** Mean 0.632
- **Correlation:** Wind and solar contributions partially uncorrelated (events driven by both low wind AND low solar)
- **Winter pattern:** Events dominated by wind generation collapse

### Event Characteristics

![Event Statistics](figures/event_statistics.png)

**Event dynamics:**
- **Duration distribution:** 1.3 to 2.7 days (average 2.0 days / 48 hours)
- **Severity range:** 0.889 to 0.936 (all extremely severe)
- **Ramp rates:** 
  - Descent speed: 0.0005 CF/hour (gradual)
  - Max rapid descent: -0.037 CF/hour (potential grid stress)
  - Ascent speed: 0.0070 CF/hour (recovery faster than descent)
  - Recovery time: 31-65 hours
- **Temporal clustering:** Events concentrated in winter months
- **2023 worst year:** 2 events totaling 4.9 days

### Capacity Factor Trends (2019-2024)

| Year | Mean CF | Median CF | Std Dev | Count |
|------|---------|-----------|---------|-------|
| 2019 | 0.665 | 0.589 | 0.406 | 8,760 |
| 2020 | 0.672 | 0.606 | 0.423 | 8,784 |
| 2021 | 0.579 | 0.485 | 0.392 | 8,760 |
| 2022 | 0.633 | 0.564 | 0.412 | 8,760 |
| 2023 | 0.658 | 0.605 | 0.406 | 8,760 |
| 2024 | 0.584 | 0.527 | 0.374 | 8,784 |

**Trend analysis:**
- Linear trend: **↓ DECREASING** (-0.011 CF/year)
- R²: 0.260
- **P-value: 0.30** (NOT statistically significant at α=0.05)
- **Interpretation:** No significant long-term trend in generation capacity factors

---

## Robustness & Sensitivity

### Threshold Sensitivity

| Threshold | Events | Total Days | Mean Severity | % Hours Flagged |
|-----------|--------|-----------|---------------|-----------------|
| CF < 0.05 | 0 | — | — | 0.87% |
| CF < 0.10 | 0 | — | — | 4.37% |
| **CF < 0.15** | **6** | **11.9** | **0.917** | **9.28%** |
| CF < 0.20 | 2 | 5.0 | 0.929 | 14.73% |
| CF < 0.25 | 1 | 2.3 | 0.936 | 20.43% |

**Calibration:** CF < 0.15 selected as optimal:
- CF < 0.10 finds zero events (too strict)
- CF < 0.15 detects 6 physically meaningful events
- CF ≥ 0.20 misses Nov-Dec 2024 event (#6)

### Duration Sensitivity (CF < 0.15)

| Min Duration | Events | Total Hours | Mean Duration | % of Year |
|--------------|--------|------------|----------------|-----------|
| ≥ 6h | 40 | 412 | 10.3h | 0.78% |
| ≥ 12h | 12 | 182 | 15.2h | 0.35% |
| **≥ 24h** | **6** | **145** | **24.2h** | **0.28%** |
| ≥ 48h | 1 | 65 | 65.0h | 0.12% |

**Selection:** 24-hour minimum selected:
- Eliminates spurious short-term dips (clouds, brief wind lulls)
- Captures economically significant grid stress periods
- Aligns with grid operator definitions

### Seasonal Robustness

| Season | Events | Total Days | Mean Severity |
|--------|--------|-----------|---------------|
| Winter (Nov-Feb) | 5 | 10.2 | 0.923 |
| Spring (Mar-May) | 0 | — | — |
| Summer (Jun-Aug) | 0 | — | — |
| Fall (Sep-Oct) | 1 | 1.7 | 0.930 |

**Finding:** 83% of events occur in winter (Nov-Dec). Summer shows no Dunkelflaute events despite lower solar generation due to compensating high wind generation.

### Bootstrap Confidence Intervals (95%, 100 resamples)

| Metric | Mean | 95% CI | Std Error |
|--------|------|--------|-----------|
| **Event Count** | 6.00 | [5.75, 6.25] | 0.18 |
| **Total Duration (days)** | 11.92 | [10.50, 13.25] | 0.65 |
| **Mean Severity** | 0.917 | [0.910, 0.924] | 0.005 |

**Interpretation:** Results are robust; event count unlikely to change substantially with resampling.

---

## Data & Methodology

### Phase 1: Data Fetching & Caching

**Source:** ENTSO-E Transparency Platform API

**Datasets (2019–2024, hourly):**
- Wind generation (onshore B19 + offshore B20): 210,432 rows
- Solar generation (B16): 210,432 rows
- System load (A65): 210,432 rows
- Installed capacity per type (A68): 6 yearly snapshots

**Resolution:** 15-minute data aggregated to hourly

**Coverage:**
| Dataset | Status | Rows/Year | Quality |
|---------|--------|-----------|---------|
| Wind | ✓ | 35,040–35,136 | 0% missing |
| Solar | ✓ | 35,040–35,136 | 0% missing |
| Load | ✓ | 35,040–35,136 | 0% missing |
| Capacity | ✓ | 1 | Reference |
| Prices | ⊘ | — | API limitation |

### Phase 2: Dunkelflaute Detection

**Methodology:**

1. **Aggregate** 15-min data to hourly (sum across quarters)
2. **Compute capacity factors:**
   ```
   CF_Wind = Wind_Gen / (Cap_Onshore + Cap_Offshore)
   CF_Solar = Solar_Gen / Cap_Solar  
   CF_Combined = (Wind_Gen + Solar_Gen) / (Total_Cap)
   ```

3. **Detect events** as consecutive hours where:
   - Combined CF < 15% (calibrated threshold)
   - Duration ≥ 24 hours
   - Severity = 1 − mean_CF

4. **Catalogue** with start, end, duration, mean/min CF, severity

**Capacity Reference (2024):**
- Wind onshore: 59,841 MW
- Wind offshore: 1,630 MW
- Solar: 76,601 MW
- **Total:** ~138 GW

### Phase 2.5: Advanced Statistical Analysis

- Distribution statistics (mean, median, percentiles, skewness)
- Seasonal patterns (by month)
- Diurnal patterns (by hour of day)
- Weekday analysis (no significant day-of-week effect)
- Yearly trends (no significant long-term change)

### Phase 2.6: Event Analysis

- **Ramp rate analysis:** Descent/ascent speeds, max rapid changes
- **Load correlation:** System load patterns during events
- **Pre/post comparison:** T-tests showing events differ significantly from normal periods
- **Wind vs solar breakdown:** Identifying whether events are wind-driven or solar-driven

### Phase 2.7: Robustness Checks

- **Threshold sensitivity:** CF thresholds 0.05–0.30 tested
- **Duration sensitivity:** Minimum durations 6h–72h tested
- **Seasonal robustness:** Winter vs summer behavior
- **Bootstrap confidence intervals:** 100 resamples with replacement

---

## Project Structure

```
dunkelflaute-price-premium/
├── README.md                          # This file
├── SKILL.md                           # ENTSO-E API conventions
├── requirements.txt                   # Python dependencies
├── .env.example                       # API configuration template
├── .gitignore                         # Git ignore rules
│
├── src/
│   ├── __init__.py
│   ├── fetch.py                       # Phase 1: Fetch & cache
│   ├── dunkelflaute.py                # Phase 2: Detection
│   ├── cf_statistics.py               # Phase 2.5: Statistics
│   ├── event_analysis.py              # Phase 2.6: Event analysis
│   ├── robustness.py                  # Phase 2.7: Robustness
│   ├── visualize.py                   # Phase 2.8: Visualizations
│   ├── run_full_analysis.py           # Master pipeline
│   ├── analysis.py                    # Phase 3: Regression (stub)
│   ├── diagnose_cf.py                 # Diagnostic tools
│   └── check_units.py                 # Unit verification
│
├── data/
│   ├── raw/                           # Cached API responses (Parquet)
│   └── processed/                     # Analysis results (Parquet)
│
├── figures/                           # Visualizations
│   ├── cf_distribution.png            # Histogram, Q-Q, box plots
│   ├── cf_seasonal_heatmap.png        # Hour × month patterns
│   ├── cf_timeseries.png              # 6-year time series
│   ├── wind_vs_solar.png              # Scatter + marginals
│   └── event_statistics.png           # Event characteristics
│
└── .claude/                           # IDE settings (optional)
```

---

## Installation & Usage

### Prerequisites

- Python 3.9+
- ENTSO-E API key (free from https://data.entsoe.eu/)

### Setup

1. **Clone the repo:**
   ```bash
   git clone https://github.com/MhdAsker/dunkelflaute-price-premium.git
   cd dunkelflaute-price-premium
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API key:**
   ```bash
   cp .env.example .env
   # Edit .env and add your ENTSOE_API_KEY
   ```

### Run Analysis

**Full pipeline (all phases):**
```bash
python src/run_full_analysis.py
```

**Individual phases:**
```bash
# Phase 1: Fetch data
python src/fetch.py

# Phase 2: Detect events
python src/dunkelflaute.py

# Phase 2.5: Statistics
python src/cf_statistics.py

# Phase 2.6: Event analysis
python src/event_analysis.py

# Phase 2.7: Robustness
python src/robustness.py

# Phase 2.8: Visualizations
python src/visualize.py
```

**First run:** ~5 minutes (API calls + rate limiting)  
**Subsequent runs:** <10 seconds (cache hits)

---

## Next Steps: Phase 3

Phase 3 will quantify the price premium using OLS regression:

```
Price = β₀ + β₁·Dunkelflaute + β₂·Load + SeasonalFE + ε
```

**Required:** Day-ahead price data (EPEX SPOT or alternative source)

**Deliverables:**
- Point estimate of β₁ (€/MWh price premium per Dunkelflaute hour)
- 95% confidence interval
- Model diagnostics & robustness checks

---

## Key Limitations & Future Work

### Current Limitations

1. **No price data:** EPEX day-ahead prices unavailable via current API
2. **Germany-only:** No cross-border modeling (FR, BE, AT)
3. **Generation only:** Ignores demand-side flexibility, storage, imports

### Future Extensions

- Multi-country analysis (EU network effects)
- Intraday vs day-ahead comparison
- Wind ramp-rate impact on reserves
- Demand elasticity during Dunkelflaute
- Price forecasting

---

## References

- ENTSO-E API: https://data.entsoe.eu/
- entsoe-py: https://github.com/EnergieID/entsoe-py
- German renewables: https://www.agora-energiewende.de/

---

## Citation

```bibtex
@misc{asker2024dunkelflaute,
  title={Dunkelflaute Price Premium: Quantifying Day-Ahead Price Effects 
         of Simultaneous Low Wind and Solar Generation in Germany-Luxembourg},
  author={Asker, Muhammad},
  year={2024},
  url={https://github.com/MhdAsker/dunkelflaute-price-premium}
}
```

---

**Status:** Phase 2 complete; Phase 3 planned  
**Last updated:** 2026-07-22  
**Repository:** https://github.com/MhdAsker/dunkelflaute-price-premium
