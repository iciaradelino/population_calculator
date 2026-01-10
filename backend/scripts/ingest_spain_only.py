"""
ingest only spain data for neon free tier (512mb limit)

usage:
    python scripts/ingest_spain_only.py --file data/ESTAT_Census_2021_V2.gpkg
"""
import argparse
import sys
from pathlib import Path
import geopandas as gpd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# load environment variables
load_dotenv()

# add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.db.models import Base, PopulationGrid2021


def ingest_spain_data(file_path: str, batch_size: int = 10000):
    """
    ingest only spanish population grid data into database
    much smaller than full europe dataset - fits in neon free tier
    
    args:
        file_path: path to geopackage
        batch_size: number of records to insert per batch
    """
    print(f"\n📂 Reading data from: {file_path}")
    print("🇪🇸 Filtering for Spain only...")
    
    # read spatial data
    try:
        gdf = gpd.read_file(file_path)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False
    
    print(f"✓ Loaded {len(gdf)} total records")
    
    # filter for spain only
    # common country code columns: CNTR_CODE, CNTR_ID, CNTR
    country_col = None
    for col in ['CNTR_CODE', 'CNTR_ID', 'CNTR', 'Country', 'country']:
        if col in gdf.columns:
            country_col = col
            break
    
    if country_col:
        print(f"✓ Found country column: {country_col}")
        gdf = gdf[gdf[country_col] == 'ES']
        print(f"✓ Filtered to {len(gdf)} Spanish records")
    else:
        print("⚠️  No country column found, trying geographic filter...")
        # filter by bounding box (spain approximate)
        # spain is roughly between -9°W to 3°E and 36°N to 43°N
        # in epsg:3035, approximate bounds
        gdf = gdf.cx[2800000:3400000, 1500000:2100000]
        print(f"✓ Filtered to {len(gdf)} records in spanish geographic area")
    
    if len(gdf) == 0:
        print("❌ No spanish data found!")
        return False
    
    print(f"✓ Original CRS: {gdf.crs}")
    
    # detect population column
    pop_column = None
    for col in ['T', 'TOT_P', 'TOTAL_POP', 'POP', 'population']:
        if col in gdf.columns:
            pop_column = col
            break
    
    if not pop_column:
        print("❌ Could not find population column")
        return False
    
    print(f"✓ Detected population column: {pop_column}")
    
    # detect cell id column
    cell_id_column = None
    for col in ['GRD_ID', 'CELL_ID', 'ID', 'grid_id']:
        if col in gdf.columns:
            cell_id_column = col
            break
    
    if not cell_id_column:
        cell_id_column = 'id'
    
    print(f"✓ Using cell ID column: {cell_id_column}")
    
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
    import pandas as pd
    gdf_insert['population'] = pd.to_numeric(gdf_insert['population'], errors='coerce').fillna(0)
    
    # handle demographic columns: convert -9999 to null and ensure numeric
    for col in ['male', 'female', 'employed', 'age_0_14', 'age_15_64', 'age_65_plus']:
        if col in gdf_insert.columns:
            gdf_insert[col] = pd.to_numeric(gdf_insert[col], errors='coerce')
            # replace -9999 (missing data indicator) with null
            gdf_insert[col] = gdf_insert[col].replace(-9999, pd.NA)
    
    # insert in batches
    print(f"⏳ Inserting data in batches of {batch_size}...")
    print(f"   This should fit in Neon's 512MB free tier...")
    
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
    print("INGESTION COMPLETE - SPAIN ONLY 🇪🇸")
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
        print(f"\nNote: This covers Spain only. App will work for Spanish locations.")
        print(f"      For other countries, data won't be available.")
    print("="*80 + "\n")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Ingest Spain-only census data (for Neon free tier)"
    )
    parser.add_argument(
        '--file',
        type=str,
        required=True,
        help='Path to data file (.gpkg, .shp, .geojson)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=10000,
        help='Batch size for insertion (default: 10000)'
    )
    
    args = parser.parse_args()
    
    # check file exists
    if not Path(args.file).exists():
        print(f"❌ File not found: {args.file}")
        sys.exit(1)
    
    # run ingestion
    success = ingest_spain_data(
        file_path=args.file,
        batch_size=args.batch_size
    )
    
    if success:
        print("✅ Spanish data ingestion completed successfully!")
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

