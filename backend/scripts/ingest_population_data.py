"""
population grid data ingestion script

downloads and imports eurostat/gisco census grid 2021 into postgis

usage:
    python scripts/ingest_population_data.py --file <path_to_data_file>

supported formats: geopackage (.gpkg), shapefile (.shp)
"""
import argparse
import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# load environment variables
load_dotenv()

# add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.db.models import Base, PopulationGrid2021


def download_instructions():
    """print instructions for downloading the dataset"""
    print("\n" + "="*80)
    print("EUROSTAT/GISCO CENSUS GRID 2021 - DOWNLOAD INSTRUCTIONS")
    print("="*80)
    print("\nOption 1: GISCO Direct Download (Recommended)")
    print("-" * 80)
    print("1. Visit: https://ec.europa.eu/eurostat/web/gisco/geodata/reference-data/population-distribution-demography/geostat")
    print("2. Look for 'GEOSTAT 2021' dataset")
    print("3. Download the 1km grid GeoPackage or Shapefile")
    print("4. Common filename: GEOSTAT_grid_POP_1K_2021_V2_0.gpkg")
    print("\nOption 2: Eurostat Data Browser")
    print("-" * 80)
    print("1. Visit: https://ec.europa.eu/eurostat/databrowser/")
    print("2. Search for: 'census grid population 2021'")
    print("3. Download in GeoPackage format if available")
    print("\nOption 3: Smaller Test Dataset")
    print("-" * 80)
    print("For testing, you can download a country-specific subset")
    print("Example (Germany): https://hub.arcgis.com/")
    print("\nAfter downloading, run:")
    print("  python scripts/ingest_population_data.py --file <path_to_file>")
    print("="*80 + "\n")


def detect_population_column(gdf):
    """
    detect the population column name in the geodataframe
    common names: T, TOT_P, population, POP, pop_total, etc.
    """
    possible_names = [
        'T', 'TOT_P', 'TOTAL_POP', 'POP', 'population', 'pop_total', 
        'TOT_P_2021', 'POP_2021', 'inhabitants'
    ]
    
    # check exact matches (case insensitive)
    for col in gdf.columns:
        if col.upper() in [name.upper() for name in possible_names]:
            return col
    
    # check if column contains 'pop'
    for col in gdf.columns:
        if 'pop' in col.lower():
            return col
    
    # if still not found, print available columns and ask user
    print("\n⚠️  Could not automatically detect population column.")
    print("Available columns:")
    for col in gdf.columns:
        print(f"  - {col}")
    
    return None


def detect_cell_id_column(gdf):
    """
    detect the cell id column name
    common names: GRD_ID, CELL_ID, id, grid_id, etc.
    """
    possible_names = [
        'GRD_ID', 'CELL_ID', 'ID', 'grid_id', 'cell_id', 
        'GRID_ID', 'objectid', 'fid'
    ]
    
    # check exact matches (case insensitive)
    for col in gdf.columns:
        if col.upper() in [name.upper() for name in possible_names]:
            return col
    
    # check if column contains 'id'
    for col in gdf.columns:
        if 'id' in col.lower() and 'fid' not in col.lower():
            return col
    
    return 'id'  # fallback


def ingest_data(file_path: str, pop_column: str = None, batch_size: int = 10000):
    """
    ingest population grid data into database
    
    args:
        file_path: path to geopackage or shapefile
        pop_column: name of population column (auto-detected if None)
        batch_size: number of records to insert per batch
    """
    print(f"\n📂 Reading data from: {file_path}")
    
    # read spatial data
    try:
        gdf = gpd.read_file(file_path)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        print("\nSupported formats: .gpkg, .shp, .geojson")
        return False
    
    print(f"✓ Loaded {len(gdf)} records")
    print(f"✓ Original CRS: {gdf.crs}")
    
    # detect population column if not provided
    if pop_column is None:
        pop_column = detect_population_column(gdf)
        if pop_column is None:
            print("\n❌ Please specify population column with --pop-column")
            return False
        print(f"✓ Detected population column: {pop_column}")
    
    # detect cell id column
    cell_id_column = detect_cell_id_column(gdf)
    print(f"✓ Using cell ID column: {cell_id_column}")
    
    # validate population column exists
    if pop_column not in gdf.columns:
        print(f"❌ Population column '{pop_column}' not found!")
        print(f"Available columns: {', '.join(gdf.columns)}")
        return False
    
    # reproject to epsg:3035 if needed
    if gdf.crs.to_epsg() != 3035:
        print(f"🔄 Reprojecting from {gdf.crs} to EPSG:3035...")
        gdf = gdf.to_crs(epsg=3035)
        print("✓ Reprojection complete")
    
    # filter out records with null geometry or null population
    original_count = len(gdf)
    gdf = gdf[gdf.geometry.notnull()]
    gdf = gdf[gdf[pop_column].notnull()]
    
    if len(gdf) < original_count:
        print(f"ℹ️  Filtered out {original_count - len(gdf)} records with null geometry/population")
    
    # create database engine
    engine = create_engine(settings.database_url)
    
    # create table if it doesn't exist
    print("\n🔧 Creating table if not exists...")
    Base.metadata.create_all(engine, tables=[PopulationGrid2021.__table__])
    
    # check if table already has data
    with engine.begin() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM population_grid_2021"))
        existing_count = result.scalar()
        
        if existing_count > 0:
            print(f"\n⚠️  Warning: Table already contains {existing_count} records")
            response = input("Do you want to (c)lear and reload, or (a)ppend? [c/a]: ")
            if response.lower() == 'c':
                print("🗑️  Clearing existing data...")
                conn.execute(text("TRUNCATE TABLE population_grid_2021"))
                print("✓ Table cleared")
    
    # prepare dataframe for insertion
    print(f"\n📊 Preparing {len(gdf)} records for insertion...")
    
    # build column mapping for demographic data
    # these columns may or may not exist in the source data
    demographic_columns = {
        'M': 'male',
        'F': 'female', 
        'EMP': 'employed',
        'Y_LT15': 'age_0_14',
        'Y_1564': 'age_15_64',
        'Y_GE65': 'age_65_plus'
    }
    
    # start with required columns
    columns_to_select = [cell_id_column, pop_column, 'geometry']
    column_renames = {
        cell_id_column: 'cell_id',
        pop_column: 'population',
        'geometry': 'geom'
    }
    
    # add demographic columns if they exist
    for source_col, target_col in demographic_columns.items():
        if source_col in gdf.columns:
            columns_to_select.append(source_col)
            column_renames[source_col] = target_col
            print(f"  ✓ Found demographic column: {source_col}")
    
    # select and rename columns
    gdf_insert = gdf[columns_to_select].copy()
    gdf_insert = gdf_insert.rename(columns=column_renames)
    
    # set 'geom' as the active geometry column
    gdf_insert = gdf_insert.set_geometry('geom')
    
    # ensure cell_id is string
    gdf_insert['cell_id'] = gdf_insert['cell_id'].astype(str)
    
    # ensure population is numeric
    gdf_insert['population'] = pd.to_numeric(gdf_insert['population'], errors='coerce').fillna(0)
    
    # handle demographic columns: convert -9999 to null and ensure numeric
    for col in ['male', 'female', 'employed', 'age_0_14', 'age_15_64', 'age_65_plus']:
        if col in gdf_insert.columns:
            gdf_insert[col] = pd.to_numeric(gdf_insert[col], errors='coerce')
            # replace -9999 (missing data indicator) with null
            gdf_insert[col] = gdf_insert[col].replace(-9999, pd.NA)
    
    # insert in batches
    print(f"⏳ Inserting data in batches of {batch_size}...")
    print(f"   This may take several minutes for large datasets...")
    
    total_inserted = 0
    try:
        # use geopandas to_postgis for efficient insertion
        gdf_insert.to_postgis(
            name='population_grid_2021',
            con=engine,
            if_exists='append',
            index=False,
            chunksize=batch_size
        )
        total_inserted = len(gdf_insert)
        print(f"✓ Successfully inserted {total_inserted:,} records")
        
    except Exception as e:
        print(f"❌ Error during insertion: {e}")
        return False
    
    # create spatial index
    print("\n🔍 Creating spatial index...")
    with engine.begin() as conn:
        try:
            conn.execute(text(
                "CREATE INDEX IF NOT EXISTS idx_population_grid_2021_geom "
                "ON population_grid_2021 USING GIST(geom)"
            ))
            print("✓ Spatial index created")
        except Exception as e:
            print(f"⚠️  Warning: Could not create spatial index: {e}")
    
    # show statistics
    print("\n" + "="*80)
    print("INGESTION COMPLETE")
    print("="*80)
    with engine.begin() as conn:
        result = conn.execute(text(
            "SELECT COUNT(*), SUM(population), MIN(population), MAX(population) "
            "FROM population_grid_2021"
        ))
        count, total_pop, min_pop, max_pop = result.fetchone()
        print(f"Total cells: {count:,}")
        print(f"Total population: {int(total_pop):,}")
        print(f"Min population per cell: {int(min_pop):,}")
        print(f"Max population per cell: {int(max_pop):,}")
    print("="*80 + "\n")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Ingest Eurostat/GISCO Census Grid 2021 population data"
    )
    parser.add_argument(
        '--file',
        type=str,
        help='Path to data file (.gpkg, .shp, .geojson)'
    )
    parser.add_argument(
        '--pop-column',
        type=str,
        help='Name of population column (auto-detected if not specified)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=10000,
        help='Batch size for insertion (default: 10000)'
    )
    parser.add_argument(
        '--download-info',
        action='store_true',
        help='Show download instructions'
    )
    
    args = parser.parse_args()
    
    if args.download_info or not args.file:
        download_instructions()
        if not args.file:
            sys.exit(0)
    
    # check file exists
    if not Path(args.file).exists():
        print(f"❌ File not found: {args.file}")
        sys.exit(1)
    
    # run ingestion
    success = ingest_data(
        file_path=args.file,
        pop_column=args.pop_column,
        batch_size=args.batch_size
    )
    
    if success:
        print("✅ Data ingestion completed successfully!")
        sys.exit(0)
    else:
        print("❌ Data ingestion failed")
        sys.exit(1)


if __name__ == "__main__":
    # need to import pandas here for the script
    try:
        import pandas as pd
    except ImportError:
        print("❌ pandas is required for this script")
        print("Install with: pip install pandas")
        sys.exit(1)
    
    main()

