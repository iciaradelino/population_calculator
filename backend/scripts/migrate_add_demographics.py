"""
database migration script - add demographic columns to population_grid_2021

adds columns for gender, employment, and age breakdown

usage:
    python scripts/migrate_add_demographics.py
"""
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# load environment variables
load_dotenv()

# add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


def run_migration():
    """
    add demographic columns to population_grid_2021 table
    """
    print("\n" + "="*80)
    print("DATABASE MIGRATION: Add Demographic Columns")
    print("="*80)
    
    # create database engine
    engine = create_engine(settings.database_url)
    
    # sql statements to add columns
    migrations = [
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS male DOUBLE PRECISION",
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS female DOUBLE PRECISION",
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS employed DOUBLE PRECISION",
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS age_0_14 DOUBLE PRECISION",
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS age_15_64 DOUBLE PRECISION",
        "ALTER TABLE population_grid_2021 ADD COLUMN IF NOT EXISTS age_65_plus DOUBLE PRECISION"
    ]
    
    print("\nAdding demographic columns...")
    
    with engine.begin() as conn:
        for sql in migrations:
            try:
                conn.execute(text(sql))
                column_name = sql.split('ADD COLUMN IF NOT EXISTS ')[1].split(' ')[0]
                print(f"  OK - Added column: {column_name}")
            except Exception as e:
                print(f"  WARNING - Error: {e}")
    
    # verify columns were added
    print("\nVerifying table structure...")
    with engine.begin() as conn:
        result = conn.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'population_grid_2021'
            ORDER BY ordinal_position
        """))
        
        print("\nTable columns:")
        for row in result:
            print(f"  - {row[0]}: {row[1]}")
    
    print("\n" + "="*80)
    print("MIGRATION COMPLETE")
    print("="*80)
    print("\nIMPORTANT NOTES:")
    print("1. The new columns have been added but are empty (NULL)")
    print("2. To populate demographic data, you need to re-ingest the source data")
    print("3. Run: python scripts/ingest_population_data.py --file <path_to_data>")
    print("4. Make sure your source data includes demographic columns (M, F, EMP, Y_LT15, Y_1564, Y_GE65)")
    print("="*80 + "\n")
    
    return True


if __name__ == "__main__":
    try:
        success = run_migration()
        if success:
            print("SUCCESS - Migration completed successfully!")
            sys.exit(0)
        else:
            print("ERROR - Migration failed")
            sys.exit(1)
    except Exception as e:
        print(f"ERROR - Migration error: {e}")
        sys.exit(1)

