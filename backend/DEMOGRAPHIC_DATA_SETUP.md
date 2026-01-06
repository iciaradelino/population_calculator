# Demographic Data Enhancement

## Overview

The population calculator now supports detailed demographic breakdowns including:
- **Gender split**: Male/Female population
- **Employment**: Employed population (unemployed calculated as total - employed)
- **Age groups**: 0-14 years, 15-64 years, 65+ years

## Setup Instructions

### For New Installations

When ingesting population data for the first time, the demographic columns will be automatically imported if they exist in your source data.

```bash
python scripts/ingest_population_data.py --file path/to/GEOSTAT_grid_POP_1K_2021_V2_0.gpkg
```

The script will automatically detect and import these demographic columns:
- `M` (Male) → `male`
- `F` (Female) → `female`
- `EMP` (Employed) → `employed`
- `Y_LT15` (Age 0-14) → `age_0_14`
- `Y_1564` (Age 15-64) → `age_15_64`
- `Y_GE65` (Age 65+) → `age_65_plus`

### For Existing Installations

If you already have population data ingested, you need to:

1. **Run the migration script** to add the new columns:
```bash
python scripts/migrate_add_demographics.py
```

2. **Re-ingest your data** to populate the demographic columns:
```bash
python scripts/ingest_population_data.py --file path/to/GEOSTAT_grid_POP_1K_2021_V2_0.gpkg
```

When prompted, choose **(c)lear and reload** to replace existing data with the enhanced dataset.

## Data Source Requirements

The demographic columns are available in the **GEOSTAT 2021** dataset from Eurostat/GISCO:
- Download from: https://ec.europa.eu/eurostat/web/gisco/geodata/reference-data/population-distribution-demography/geostat
- Look for: `GEOSTAT_grid_POP_1K_2021_V2_0.gpkg`

## Missing Data Handling

The Eurostat dataset uses `-9999` to indicate missing demographic data. The ingestion script automatically:
- Converts `-9999` to `NULL` in the database
- Filters out NULL values during population calculations
- Only displays demographic breakdowns when valid data is available

## Frontend Display

The demographic information appears in the blue results box under the main population number:

```
Population within Area
456,789

👥 Gender
   Women: 234,567
   Men: 222,222

💼 Employment
   Employed: 189,000
   Unemployed: 267,789

📊 Age Groups
   0-14 years: 68,000
   15-64 years: 310,000
   65+ years: 78,789
```

The demographic sections only appear if valid data is available for the selected area.

## Technical Details

### Database Schema

New columns in `population_grid_2021` table:
```sql
male DOUBLE PRECISION           -- male population (NULL if unavailable)
female DOUBLE PRECISION         -- female population (NULL if unavailable)
employed DOUBLE PRECISION       -- employed population (NULL if unavailable)
age_0_14 DOUBLE PRECISION       -- population aged 0-14 (NULL if unavailable)
age_15_64 DOUBLE PRECISION      -- population aged 15-64 (NULL if unavailable)
age_65_plus DOUBLE PRECISION    -- population aged 65+ (NULL if unavailable)
```

### API Response Format

The `/api/population` endpoint now returns:

```json
{
  "population": 456789,
  "cell_count": 234,
  "method": "centroid",
  "data_source": "Eurostat/GISCO Census grid 2021",
  "demographics": {
    "male": 222222,
    "female": 234567,
    "employed": 189000,
    "unemployed": 267789,
    "age_0_14": 68000,
    "age_15_64": 310000,
    "age_65_plus": 78789
  },
  "isochrone": { ... },
  "input": { ... }
}
```

The `demographics` object will be empty `{}` if no demographic data is available.

## Coverage Notes

According to the Eurostat data dictionary:
- **Gender data (M/F)**: Available for 99.9% of cells
- **Age groups**: Available for 99.9% of cells
- **Employment**: Available for only 79.2% of cells

Areas with missing employment data will show only gender and age breakdowns.

