# ENTSO-E API Conventions & Reusable Patterns

Reference document for consistent API usage across this project. Read this before each phase to avoid re-deriving conventions.

## Timezone & Time Handling

- **ENTSO-E API**: All timestamps are in **UTC** (e.g., `2023-01-15T00:00Z`)
- **Project timezone**: Europe/Berlin (CET/CEST with DST)
- **Pattern**: Fetch in UTC, convert to Europe/Berlin for analysis and visualization
- **DST handling**: Use `pytz` or `zoneinfo` (Python 3.9+). ENTSO-E handles DST automatically; conversion must preserve wall-clock semantics
- **Resolution**: All data is hourly (`PT60M` in ISO 8601)

## Domain & Entity Codes

### Geographic Area
- **DE-LU (Germany-Luxembourg)**: `10Y1001A1001A82H`
- This is the single price area for day-ahead pricing in the German-speaking region

### Document Types (ENTSO-E A_Control_Area_Registrar)
- **A75**: Actual generation per production type (wind, solar, hydro, etc.)
- **A65**: Total system load
- **A44**: Day-ahead electricity prices (euros/MWh)
- **A68**: Installed capacity per production type (as of a given date)
- **A69**: Netting capacity (rarely needed; use A68 for capacity factor calculation)

## Production Types (ActualGenerationPerType)

For this project, focus on wind and solar (the drivers of Dunkelflaute):
- **B19**: Wind Onshore
- **B20**: Wind Offshore
- **B16**: Solar (photovoltaic)
- **B21**: Solar thermal (negligible in DE-LU; skip)

Other types available (hydro, biomass, fossil, nuclear) for context or robustness checks.

## entsoe-py Library vs. Raw Requests

**Recommendation**: Use `entsoe-py` (client = Client(api_key=...)) for:
- Automatic URL construction and parameter validation
- Built-in pagination handling
- Automatic UTC → pandas DatetimeIndex timezone-aware conversion
- Error handling (rate limits, malformed requests)

**Fallback to requests**: Only if entsoe-py doesn't support a specific document type (rare).

## Caching Strategy

- **Location**: `data/raw/{data_type}_{year}.parquet`
- **Structure**: Parquet files with columns `(timestamp, value, ...)` indexed by timestamp
- **Keying**: `data_type` (e.g., "generation_wind", "load", "prices") × `year` (2019–2024)
- **Check-first pattern**: Before calling the API, always check if `data/raw/{data_type}_{year}.parquet` exists. If yes, skip the API call.
- **Update strategy**: If a cached file is stale or incomplete, delete it and re-fetch; do not append or patch.

## .env Configuration

```
ENTSOE_API_KEY=your_api_key_here
```

**Never**:
- Hardcode the key in source code
- Print the key to logs or stdout
- Write the key to any file that gets committed
- Use `git add -f` on .env

**Always**:
- Load via `python-dotenv`: `load_dotenv()` then `api_key = os.environ["ENTSOE_API_KEY"]`
- Ensure `.env` is in `.gitignore`

## Typical Workflow per Data Type

```python
import pandas as pd
from entsoe import Client
import os
from dotenv import load_dotenv

load_dotenv()
client = Client(api_key=os.environ["ENTSOE_API_KEY"])

# Check cache
cache_path = f"data/raw/generation_wind_2023.parquet"
if os.path.exists(cache_path):
    df = pd.read_parquet(cache_path)
else:
    # Fetch from API
    df = client.query_generation(
        country_code="DE",
        start=pd.Timestamp("2023-01-01", tz="UTC"),
        end=pd.Timestamp("2024-01-01", tz="UTC"),
        psr_type=["B19", "B20"]  # Wind onshore & offshore
    )
    # Cache immediately
    os.makedirs("data/raw", exist_ok=True)
    df.to_parquet(cache_path)
```

## Known Quirks & Gotchas

1. **Half-hourly vs. hourly**: ENTSO-E can return 30-min data in some regions. German market is hourly (PT60M); always verify the resolution in responses.
2. **Time jumps during DST**: A day in spring has 23 hours, fall has 25. Use `pd.DatetimeIndex.tz_localize()` with `nonexistent='raise'` and `ambiguous='raise'` to catch issues early.
3. **Missing data**: ENTSO-E occasionally publishes NaN for a few hours (e.g., during system maintenance). Do not interpolate; document and handle in analysis (e.g., exclude from regression).
4. **API rate limits**: 400 requests/hour, max 15 requests/minute. Caching mitigates this; sleep 1–2 sec between API calls if fetching multiple years.
5. **Price units**: Day-ahead prices are in €/MWh. Confirm in API response (sometimes listed as "EUR_per_MWh" or similar).

## References

- ENTSO-E Transparency Platform: https://transparency.entsoe.eu/
- entsoe-py GitHub: https://github.com/EnergieID/entsoe-py
- ENTSO-E Data API Documentation: https://data.entsoe.eu/pages/api-documentation/

---

**Last reviewed**: 2026-07-22 — Update this line after each phase that modifies API understanding.
