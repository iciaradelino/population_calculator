"""
quick script to test neon database connection
run this to verify your database setup before deploying

usage:
    python scripts/test_neon_connection.py
"""
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

# load environment variables
load_dotenv()

# add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


def test_connection():
    """test database connection and postgis"""
    print("="*70)
    print("NEON DATABASE CONNECTION TEST")
    print("="*70)
    
    print(f"\n1️⃣  Testing connection to: {settings.database_url.split('@')[1].split('/')[0]}")
    
    try:
        engine = create_engine(settings.database_url)
        
        # test basic connection
        with engine.begin() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.scalar()
            print(f"   ✅ Connected to PostgreSQL")
            print(f"   Version: {version.split(',')[0]}")
            
        # test postgis
        print(f"\n2️⃣  Checking PostGIS extension...")
        with engine.begin() as conn:
            result = conn.execute(text("SELECT PostGIS_Version();"))
            postgis_version = result.scalar()
            print(f"   ✅ PostGIS is installed")
            print(f"   Version: {postgis_version}")
            
        # check if population table exists
        print(f"\n3️⃣  Checking population_grid_2021 table...")
        with engine.begin() as conn:
            result = conn.execute(text(
                "SELECT EXISTS ("
                "   SELECT FROM information_schema.tables "
                "   WHERE table_name = 'population_grid_2021'"
                ");"
            ))
            table_exists = result.scalar()
            
            if table_exists:
                # get row count
                result = conn.execute(text("SELECT COUNT(*) FROM population_grid_2021;"))
                row_count = result.scalar()
                
                # get total population
                result = conn.execute(text("SELECT SUM(population) FROM population_grid_2021;"))
                total_pop = result.scalar()
                
                print(f"   ✅ Table exists")
                print(f"   Rows: {row_count:,}")
                print(f"   Total population: {int(total_pop):,}")
                
                # check spatial index
                result = conn.execute(text(
                    "SELECT count(*) FROM pg_indexes "
                    "WHERE tablename = 'population_grid_2021' "
                    "AND indexdef LIKE '%USING gist%';"
                ))
                has_spatial_index = result.scalar() > 0
                
                if has_spatial_index:
                    print(f"   ✅ Spatial index exists")
                else:
                    print(f"   ⚠️  No spatial index found - queries may be slow")
                    print(f"      Run: CREATE INDEX ON population_grid_2021 USING GIST(geom);")
                    
            else:
                print(f"   ⚠️  Table does not exist yet")
                print(f"   Run: python scripts/ingest_population_data.py --file <data_file>")
        
        # check isochrone cache table
        print(f"\n4️⃣  Checking isochrone_cache table...")
        with engine.begin() as conn:
            result = conn.execute(text(
                "SELECT EXISTS ("
                "   SELECT FROM information_schema.tables "
                "   WHERE table_name = 'isochrone_cache'"
                ");"
            ))
            cache_exists = result.scalar()
            
            if cache_exists:
                result = conn.execute(text("SELECT COUNT(*) FROM isochrone_cache;"))
                cache_count = result.scalar()
                print(f"   ✅ Cache table exists")
                print(f"   Cached isochrones: {cache_count}")
            else:
                print(f"   ℹ️  Cache table will be created on first API call")
        
        print("\n" + "="*70)
        print("✅ ALL CHECKS PASSED - Database is ready for deployment!")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Connection failed!")
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check DATABASE_URL in .env file")
        print("2. Verify Neon database is not suspended")
        print("3. Ensure connection string includes ?sslmode=require")
        print("4. Check network/firewall settings")
        print("="*70 + "\n")
        return False


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

