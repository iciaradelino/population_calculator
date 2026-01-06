# Phase 2: Population Grid Data Ingestion

## 📋 Overview

Phase 2 is about loading the official Eurostat/GISCO Census Grid 2021 population data into our PostgreSQL database. This data contains population counts for 1km² grid cells across Europe.

## 🎯 What You Need to Do

### Step 1: Install Additional Dependencies

The ingestion script needs `geopandas` and `pandas`. Open a **NEW terminal**, navigate to the backend folder, activate your venv, and install:

```bash
cd backend
source venv/Scripts/activate  # Git Bash
pip install geopandas==0.14.2 pandas==2.1.4
```

### Step 2: Download the Population Grid Dataset

You have several options:

#### Option A: GISCO Official Source (Recommended)

1. **Visit**: https://ec.europa.eu/eurostat/web/gisco/geodata/reference-data/population-distribution-demography/geostat

2. **Look for**: GEOSTAT 2021 dataset (1km grid resolution)

3. **Download**: GeoPackage (.gpkg) format is preferred
   - Common filename: `GEOSTAT_grid_POP_1K_2021_V2_0.gpkg`
   - Size: ~500MB-2GB depending on coverage

4. **Save to**: `backend/data/` folder (create the folder if it doesn't exist)

#### Option B: Test with Smaller Dataset

For initial testing, you can use a single country:

1. **Germany Example**: Search for "Germany census grid 1km" on data portals
2. **Netherlands Example**: https://www.cbs.nl/en-gb/dossier/netherlands-regional/geographical-data
3. Download and use that for testing

#### Option C: Get Download Link via Script

Run this command to see detailed download instructions:

```bash
python scripts/ingest_population_data.py --download-info
```

### Step 3: Run the Ingestion Script

Once you have the data file downloaded:

```bash
# make sure you're in the backend folder with venv activated
python scripts/ingest_population_data.py --file path/to/your/data.gpkg
```

**Examples:**
```bash
# if you saved it in backend/data/
python scripts/ingest_population_data.py --file data/GEOSTAT_grid_POP_1K_2021_V2_0.gpkg

# windows path example
python scripts/ingest_population_data.py --file C:/Users/Iciar/Downloads/census_grid.gpkg

# if the script can't detect the population column automatically
python scripts/ingest_population_data.py --file data/grid.gpkg --pop-column TOT_P
```

### What the Script Does

1. ✅ Reads the spatial data file
2. ✅ Auto-detects population and ID columns
3. ✅ Reprojects to EPSG:3035 (European projection) if needed
4. ✅ Filters out invalid/null records
5. ✅ Creates the `population_grid_2021` table
6. ✅ Inserts data in batches (efficient for large datasets)
7. ✅ Creates spatial index for fast queries
8. ✅ Shows statistics (total cells, total population, etc.)

## ⏱️ Expected Time

- **Small dataset** (1 country): 1-5 minutes
- **Full Europe dataset**: 10-30 minutes depending on your machine

## 🔍 Verify It Worked

After ingestion completes, you can verify the data is loaded:

```bash
# in your backend terminal (where uvicorn is running), press Ctrl+C to stop it
# then start a python shell
python
```

```python
from app.db.session import get_db_session
from sqlalchemy import text

with get_db_session() as session:
    result = session.execute(text("SELECT COUNT(*) FROM population_grid_2021"))
    print(f"Total cells: {result.scalar():,}")
    
    result = session.execute(text("SELECT SUM(population) FROM population_grid_2021"))
    print(f"Total population: {int(result.scalar()):,}")
```

Press `Ctrl+D` (or type `exit()`) to exit Python.

## 🎛️ Alternative: Skip This For Now

**If downloading data is too complex**, I can implement Phase 3 with **mock/test data** so you can see the full system working, and you can add real data later.

Would you like to:
1. ⭐ Try downloading and loading the real data
2. 🚀 Skip to Phase 3 with test data

Let me know which path you prefer!

## 📝 Common Issues

### Issue: "File not found"
- Make sure you're using the correct path
- Use forward slashes `/` even on Windows
- Or use absolute path: `C:/Users/Iciar/Downloads/file.gpkg`

### Issue: "Could not detect population column"
- Use `--pop-column` flag to specify it manually
- The script will show you available columns

### Issue: "Permission denied" or "File in use"
- Close any GIS software that might have the file open
- Make sure the file isn't being used by another program

### Issue: Takes too long
- Use a smaller dataset for testing first
- Or reduce batch size: `--batch-size 5000`

---

**Next**: After Phase 2 completes, we move to **Phase 3** where we implement the actual population calculation using spatial queries! 🎉

