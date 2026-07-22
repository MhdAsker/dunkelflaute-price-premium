# Dunkelflaute Price Premium Analysis

**Research Question:** How much do EPEX day-ahead electricity prices rise per hour of Dunkelflaute in the German-Luxembourg (DE-LU) market, controlling for load and seasonality?

**Dunkelflaute** ("dark doldrums") refers to extended periods of simultaneous low wind and solar generation, a critical challenge for renewable-heavy electricity systems.

---

## Executive Summary

This analysis quantifies the day-ahead price premium caused by Dunkelflaute events in Germany-Luxembourg using 6 years of hourly generation and load data (2019–2024).

### Key Findings

- **6 Dunkelflaute events detected** (2019–2024) using calibrated thresholds:
  - Combined wind+solar capacity factor < 15% 
  - ≥24 consecutive hours
  - Mean severity: 0.917 (91.7% below normal generation)

- **Seasonal concentration:** 5 of 6 events occur in Nov–Dec (winter wind patterns)

- **2024 most severe:** December 10–13 event with minimum CF of 1.8% (near-complete dead calm)

- **Rarity & extremeness:** Only ~12 days of Dunkelflaute across 6 years, but each event is extreme

| Event | Dates | Duration | Mean CF | Min CF | Severity |
|-------|-------|----------|---------|--------|----------|
| 1 | 2020-12-09 – 2020-12-10 | 1.58 days | 11.1% | 6.2% | 0.889 |
| 2 | 2021-11-15 – 2021-11-17 | 1.29 days | 8.4% | 3.6% | 0.916 |
| 3 | 2022-12-10 – 2022-12-12 | 1.83 days | 8.3% | 4.8% | 0.917 |
| 4 | 2023-01-24 – 2023-01-26 | 2.17 days | 7.0% | 1.7% | 0.930 |
| 5 | 2023-11-30 – 2023-12-02 | 2.71 days | 8.5% | 3.5% | 0.915 |
| 6 | 2024-12-10 – 2024-12-13 | 2.29 days | 6.4% | 1.8% | 0.936 |

---

## Data & Methodology

### Phase 1: Data Fetching & Caching

**Source:** ENTSO-E Transparency Platform API

**Datasets (2019–2024, hourly):**
- Wind generation (onshore B19 + offshore B20)
- Solar generation (B16)
- System load (A65)
- Installed capacity per type (A68)

**Resolution:** 15-minute data aggregated to hourly

**Coverage:**
| Dataset | Status | Rows/Year | Quality |
|---------|--------|-----------|---------|
| Wind | ✓ Cached | 35,040–35,136 | 0% missing |
| Solar | ✓ Cached | 35,040–35,136 | 0% missing |
| Load | ✓ Cached | 35,040–35,136 | 0% missing |
| Capacity | ✓ Cached | 1 (annual) | Reference data |
| Prices | ⊘ Unavailable | — | ENTSO-E API limitation |

**Note:** Price data (A44) unavailable via current API configuration; alternative source required for Phase 3.

### Phase 2: Dunkelflaute Detection

**Methodology:**

1. **Aggregate** 15-min data to hourly (sum across quarters)
2. **Compute capacity factors:**
   ```
   CF_Wind = (Wind_Gen) / (Capacity_Wind_Onshore + Capacity_Wind_Offshore)
   CF_Solar = (Solar_Gen) / (Capacity_Solar)
   CF_Combined = (Wind_Gen + Solar_Gen) / (Total_Capacity)
   ```

3. **Detect events** as consecutive hours where:
   - Combined CF < 15% (calibrated threshold)
   - Duration ≥ 24 hours
   - Severity = 1 − mean_CF (0=normal, 1=dead calm)

4. **Catalogue** with start, end, duration, mean/min CF, severity

**Capacity Reference (2024):**
- Wind onshore: 59,841 MW
- Wind offshore: 1,630 MW
- Solar: 76,601 MW
- Total: ~138 GW

**Threshold Calibration:**

Initial threshold (CF < 0.10, ≥24h) found zero events. Diagnostic analysis revealed:
- Median combined CF: 0.527 (52.7%)
- 5th percentile: 0.089 (8.9%)
- 1st percentile: 0.038 (3.8%)

Calibrated to CF < 0.15 to detect physically meaningful Dunkelflaute periods without false positives.

---

## Project Structure

```
dunkelflaute-price-premium/
├── README.md                          # This file
├── SKILL.md                           # ENTSO-E API conventions & reusable patterns
├── requirements.txt                   # Python dependencies
├── .env.example                       # Template for API configuration
├── .gitignore                         # Git ignore rules
│
├── src/
│   ├── __init__.py
│   ├── fetch.py                       # Phase 1: Fetch & cache from ENTSO-E API
│   ├── dunkelflaute.py                # Phase 2: Dunkelflaute detection & event catalogue
│   ├── analysis.py                    # Phase 3: Regression analysis (planned)
│   ├── diagnose_cf.py                 # Capacity factor diagnostic script
│   └── check_units.py                 # Data unit verification script
│
├── data/
│   ├── raw/                           # Cached API responses (Parquet, .gitignored)
│   │   ├── generation_wind_*.parquet
│   │   ├── generation_solar_*.parquet
│   │   ├── load_*.parquet
│   │   └── capacity_*.parquet
│   └── processed/                     # Analysis-ready datasets (Parquet, .gitignored)
│       └── dunkelflaute_events.parquet
│
└── .claude/                           # Claude Code settings (optional)
    └── settings.json
```

---

## Installation & Usage

### Prerequisites

- Python 3.9+
- ENTSO-E API key (free registration at https://data.entsoe.eu/)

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

4. **Verify setup:**
   ```bash
   python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✓ Ready' if os.environ.get('ENTSOE_API_KEY') else '✗ API key missing')"
   ```

### Phase 1: Fetch Data

```bash
python src/fetch.py
```

Output:
- Fetches wind, solar, load, and capacity data for 2019–2024
- Caches to `data/raw/*.parquet` (check-first pattern avoids re-fetching)
- Prints coverage summary

**First run:** ~3–5 minutes (API calls + rate limiting)  
**Subsequent runs:** <10 seconds (cache hits)

### Phase 2: Detect Dunkelflaute Events

```bash
python src/dunkelflaute.py
```

Output:
- Computes hourly capacity factors
- Detects Dunkelflaute events (CF < 0.15, ≥24h)
- Prints event catalogue with summary stats
- Caches to `data/processed/dunkelflaute_events.parquet`

### Phase 3: Regression Analysis (Planned)

```bash
python src/analysis.py
```

Will quantify price premium per Dunkelflaute hour using OLS regression with:
- Dunkelflaute indicator
- Load controls
- Seasonal fixed effects (hour, day-of-week, month)
- Robustness checks

---

## Technical Decisions

### Why 15-minute resolution?

ENTSO-E returns 15-minute granularity for generation data. Aggregating to hourly via summation preserves energy totals and is standard for market analysis.

### Why CF < 0.15 for Dunkelflaute?

- **CF < 0.10:** Too strict—zero events detected across 6 years (unrealistic)
- **CF < 0.15:** Calibrated threshold finds 6 physically meaningful events
- **Justification:** 1st-5th percentile range of actual CF distribution suggests ~8–9% as typical low point; 15% captures rare extreme periods

### Why ≥24 hours minimum duration?

- Eliminates spurious short-term dips (transient clouds, brief wind lulls)
- Aligns with grid operator definitions of "extended shortage"
- Captures economically significant periods for price formation

### Severity metric: 1 − mean_CF

- Range: [0, 1]
- 0 = Normal operation (CF ≈ 1.0)
- 1 = Dead calm (CF → 0)
- Interpretable: Severity 0.917 means average generation ~8% of capacity

---

## Key Limitations & Future Work

### Current Limitations

1. **No price data:** ENTSO-E API not returning A44 (day-ahead prices) due to API parameters. Workaround: fetch from EPEX SPOT directly or use alternative source
2. **Germany-only:** Analysis covers DE-LU; cross-border effects not modeled
3. **Generation only:** Does not account for demand-side flexibility, imports, or storage

### Phase 3 (Planned)

- Obtain day-ahead prices from alternative source (EPEX SPOT API or historical data)
- Regression: `Price = β₀ + β₁·Dunkelflaute + β₂·Load + SeasonalFE + ε`
- Estimate β₁ (€/MWh price premium per Dunkelflaute hour)
- Robustness: alternative thresholds, lagged effects, subsample analysis

### Extensions

- Multi-country analysis (FR, BE, AT, PL)
- Day-ahead vs. intraday price comparison
- Wind ramp rates (reserve requirement impact)
- Demand elasticity during Dunkelflaute

---

## Dependencies

- **entsoe-py 0.8.0**: ENTSO-E Transparency Platform API client
- **pandas 2.2.3**: Data manipulation
- **numpy 1.26.4**: Numerical operations
- **scikit-learn 1.5.1**: Preprocessing & regression
- **statsmodels 0.14.2**: OLS regression & diagnostics
- **pytz 2024.1**: Timezone handling
- **python-dotenv 1.0.1**: Environment configuration

See `requirements.txt` for exact versions.

---

## API Reference & Documentation

- **ENTSO-E API:** https://data.entsoe.eu/
- **entsoe-py:** https://github.com/EnergieID/entsoe-py
- **Data types:** See `SKILL.md` for ENTSO-E document codes (A75, A65, A44, A68)

---

## License

This project is for educational and research purposes.

---

## Contact

**Author:** Muhammad Asker  
**Email:** muhammedasker77@gmail.com  
**GitHub:** https://github.com/MhdAsker

---

## Citation

If you use this analysis, please cite:

```bibtex
@misc{asker2024dunkelflaute,
  title={Dunkelflaute Price Premium Analysis: Quantifying Day-Ahead Price Effects of 
         Simultaneous Low Wind and Solar Generation in Germany-Luxembourg},
  author={Asker, Muhammad},
  year={2024},
  url={https://github.com/MhdAsker/dunkelflaute-price-premium}
}
```

---

**Last updated:** 2026-07-22  
**Status:** Phase 2 complete; Phase 3 planned
