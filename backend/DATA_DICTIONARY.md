# Eurostat/GISCO Census Grid 2021 - Data Dictionary

## Overview

This document describes all columns in the **GEOSTAT 2021** population grid dataset from Eurostat/GISCO.

**Dataset Details:**
- **Source**: Eurostat/GISCO
- **Year**: 2021 Census
- **Resolution**: 1km² grid cells
- **Coverage**: All of Europe
- **Total cells**: 4,595,749
- **Coordinate system**: EPSG:3035 (ETRS89 / LAEA Europe)

---

## Column Descriptions

### Core Identification

| Column | Type | Description | Example Values |
|--------|------|-------------|----------------|
| `GRD_ID` | Text | Unique grid cell identifier | `CRS3035RES1000mN1000000E1966000` |
| `geometry` | Geometry | Polygon geometry of the 1km² cell | POLYGON((x y, ...)) |
| `LAND_SURFACE` | Float | Proportion of cell that is land (0.0-1.0) | 0.6115 = 61.15% land |
| `POPULATED` | Integer | Binary flag: 1 if populated, 0 if empty | 0 or 1 |

---

## Population Data

### Total Population

| Column | Type | Description | Range | Total (Europe) |
|--------|------|-------------|-------|----------------|
| **`T`** | **Integer** | **Total population in cell** | **0 - 56,034** | **455,671,735** |

**This is the main column to use for population counts.**

### Population by Gender

| Column | Type | Description | Range | Notes |
|--------|------|-------------|-------|-------|
| `M` | Float | Male population | 0 - 27,227 | Missing data coded as -9999 |
| `F` | Float | Female population | 0 - 28,804 | Missing data coded as -9999 |

**Note**: M + F should equal T when both are available.

### Population by Age Group

| Column | Type | Description | Range | Notes |
|--------|------|-------------|-------|-------|
| `Y_LT15` | Float | Youth: under 15 years old | 0 - 8,461 | Missing data: -9999 |
| `Y_1564` | Float | Working age: 15-64 years old | 0 - 38,040 | Missing data: -9999 |
| `Y_GE65` | Float | Seniors: 65 years and older | 0 - 12,358 | Missing data: -9999 |

**Note**: Y_LT15 + Y_1564 + Y_GE65 should equal T when all are available.

---

## Additional Demographic Data

### Employment and Citizenship

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| `EMP` | Float | Employed population | Missing data: -9999 |
| `NAT` | Float | National citizens (of the country) | Missing data: -9999 |
| `EU_OTH` | Float | Citizens from other EU countries | Missing data: -9999 |
| `OTH` | Float | Citizens from non-EU countries | Missing data: -9999 |

### Residential Mobility (Past Year)

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| `SAME` | Float | Lived in same residence 1 year ago | Missing data: -9999 |
| `CHG_IN` | Float | Moved in from elsewhere in past year | Missing data: -9999 |
| `CHG_OUT` | Float | Moved out in past year | Missing data: -9999 |

---

## Confidence Interval Columns

All columns ending in `_CI` contain confidence interval values for statistical estimates. 

| Column | Type | Description |
|--------|------|-------------|
| `T_CI` | Float | Confidence interval for total population |
| `M_CI` | Float | Confidence interval for male population |
| `F_CI` | Float | Confidence interval for female population |
| `Y_LT15_CI` | Float | Confidence interval for youth (<15) |
| `Y_1564_CI` | Float | Confidence interval for working age |
| `Y_GE65_CI` | Float | Confidence interval for seniors (65+) |
| `EMP_CI` | Float | Confidence interval for employed |
| `NAT_CI` | Float | Confidence interval for nationals |
| `EU_OTH_CI` | Float | Confidence interval for other EU citizens |
| `OTH_CI` | Float | Confidence interval for non-EU citizens |
| `SAME_CI` | Float | Confidence interval for residential stability |
| `CHG_IN_CI` | Float | Confidence interval for moved in |
| `CHG_OUT_CI` | Float | Confidence interval for moved out |

**Note**: Most CI columns contain -9999 (missing data indicator) as many cells have exact counts rather than estimates.

---

## Missing Data Codes

| Code | Meaning |
|------|---------|
| `-9999` | Data not available or suppressed for privacy |
| `0` | Actual zero (no population, no employment, etc.) |
| `NaN` | Not applicable or not collected |

### Why -9999?

Statistical agencies use `-9999` as a "missing data" indicator because:
- It's clearly not a real value (population can't be negative)
- It's easy to filter out programmatically
- It prevents accidental use in calculations

**Important**: When analyzing, you should treat `-9999` as missing/null, not as a negative number!

---

## Usage Recommendations

### For Population Calculations

**Use column `T` (Total population)**
- Most complete data (non-null for all cells)
- Integer values (no decimals)
- Range: 0 to 56,034 per cell
- Sum: 455,671,735 people across Europe

### For Demographic Analysis

Use the detailed breakdowns when available, but be aware:
- Gender/age breakdowns have some missing values
- Always check for `-9999` and filter it out
- Consider using only cells where T > 0 for percentages

### Example Queries

**Get cells with actual population:**
```sql
SELECT * FROM population_grid_2021 
WHERE population > 0
```

**Get cells with detailed demographics:**
```sql
SELECT * FROM population_grid_2021 
WHERE population > 0 
  AND m > 0 AND m != -9999
  AND f > 0 AND f != -9999
```

---

## Data Quality Notes

1. **Coverage**: Not all cells have detailed breakdowns
   - **T**: 4,595,749 cells (100%)
   - **M/F**: 4,589,371 cells (99.9%)
   - **Age groups**: 4,589,370 cells (99.9%)
   - **Employment**: 3,638,893 cells (79.2%)

2. **Populated cells**: Only 1,945,308 cells (42%) have population > 0

3. **Urban vs Rural**: 
   - High-density urban cells can have 50,000+ people per km²
   - Rural/unpopulated cells have T=0

4. **Privacy protection**: Some cells may have suppressed data to protect individual privacy

---

## References

- **Source**: [Eurostat GISCO](https://ec.europa.eu/eurostat/web/gisco/geodata/reference-data/population-distribution-demography/geostat)
- **Methodology**: [GEOSTAT 2021 Technical Documentation](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Population_grids)
- **License**: Free for use with attribution

## Attribution

When using this data, include:
> Population data: © EuroGeographics for the administrative boundaries  
> © Eurostat GISCO Census Grid 2021

