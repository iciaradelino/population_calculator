# Population Grid Data Sources

## 🎯 Primary Source: GISCO (Recommended)

**Eurostat GISCO - Geographic Information System of the Commission**

- **URL**: https://ec.europa.eu/eurostat/web/gisco/geodata/reference-data/population-distribution-demography/geostat
- **Dataset**: GEOSTAT 2021 - Population Grid
- **Resolution**: 1km²
- **Format**: GeoPackage (.gpkg), Shapefile (.shp)
- **Coverage**: All of Europe
- **File size**: ~500MB-2GB
- **License**: Free for use with attribution

### Direct Download Links (if available):

1. **Full Europe Grid**:
   - Check the GISCO download page for the latest link
   - Look for: "GEOSTAT_grid_POP_1K_2021_V2_0"

2. **By Country** (if separate files are available):
   - Often available for individual countries for easier testing

## 📦 Alternative Sources

### 1. Eurostat Data Browser
- **URL**: https://ec.europa.eu/eurostat/databrowser/
- Search for: "GEOSTAT 2021" or "census grid"
- May require registration (free)

### 2. OpenDataSoft
- **URL**: https://public.opendatasoft.com/
- Search: "population grid europe"
- Often has preprocessed versions

### 3. Country-Specific Sources

#### Germany
- Federal Statistical Office (Destatis)
- Census 2021 data

#### France
- INSEE (Institut national de la statistique)
- Gridded population data

#### Spain
- INE (Instituto Nacional de Estadística)

#### Netherlands
- CBS (Centraal Bureau voor de Statistiek)
- URL: https://www.cbs.nl/en-gb

## 📊 Dataset Specifications

### Expected Fields

The dataset should contain:
- **Cell ID**: Unique identifier for each grid cell
  - Common names: `GRD_ID`, `CELL_ID`, `ID`
- **Population**: Total population count
  - Common names: `TOT_P`, `POP`, `TOTAL_POP`, `population`
- **Geometry**: Polygon representing the 1km² cell
  - Should be in EPSG:3035 or convertible

### Coordinate Reference System

- **Expected**: EPSG:3035 (ETRS89 / LAEA Europe)
- **Note**: Our script will automatically reproject if needed
- **Why 3035**: Equal-area projection, best for European spatial analysis

## 🧪 Test Datasets

For quick testing without downloading gigabytes:

### Option 1: Single Country
Download just one country's grid (e.g., Belgium, Netherlands) - typically 10-50MB

### Option 2: Create Sample Data
Run this script to create a small test dataset:

```python
# create_test_data.py
import geopandas as gpd
from shapely.geometry import box
import pandas as pd

# create a small 10x10 grid around Berlin
cells = []
base_x, base_y = 4000000, 3000000  # EPSG:3035 coords near Berlin

for i in range(10):
    for j in range(10):
        x = base_x + (i * 1000)
        y = base_y + (j * 1000)
        cell = {
            'GRD_ID': f'1kmN{y}E{x}',
            'TOT_P': (i + j) * 100,  # fake population
            'geometry': box(x, y, x+1000, y+1000)
        }
        cells.append(cell)

gdf = gpd.GeoDataFrame(cells, crs='EPSG:3035')
gdf.to_file('test_population_grid.gpkg', driver='GPKG')
print("✓ Created test_population_grid.gpkg with 100 cells")
```

## 📝 Data Attribution

When using Eurostat/GISCO data, include this attribution:

```
Population data: © EuroGeographics for the administrative boundaries
© Eurostat GESCO Census Grid 2021
```

This is already included in our API responses.

## ❓ Having Trouble?

1. **Can't find the download link?**
   - The GISCO website layout changes occasionally
   - Try searching "GEOSTAT 2021 population grid download"
   - Check the Eurostat main page: https://ec.europa.eu/eurostat

2. **File too large?**
   - Start with a single country
   - Use the test data option above

3. **Need help?**
   - The ingestion script will show detailed error messages
   - Check `PHASE2_INSTRUCTIONS.md` for troubleshooting

## 🔄 Update Schedule

- The census data is typically updated every 10 years
- 2021 is the most recent as of 2026
- 2031 census data will be released around 2033-2034

