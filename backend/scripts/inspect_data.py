"""
quick script to inspect population dataset
shows columns and first few rows
"""
import sys
from pathlib import Path

# add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import geopandas as gpd
    import pandas as pd
except ImportError:
    print("❌ geopandas and pandas are required")
    print("Install with: pip install geopandas pandas")
    sys.exit(1)


def inspect_data(file_path: str):
    """inspect population data file"""
    print(f"\n📂 Reading: {file_path}\n")
    
    # read the file
    gdf = gpd.read_file(file_path)
    
    print("="*80)
    print("DATASET INFORMATION")
    print("="*80)
    print(f"Total records: {len(gdf):,}")
    print(f"Coordinate system: {gdf.crs}")
    print(f"\nColumns ({len(gdf.columns)}):")
    print("-" * 80)
    
    for col in gdf.columns:
        dtype = gdf[col].dtype
        if col != 'geometry':
            non_null = gdf[col].notna().sum()
            null_count = len(gdf) - non_null
            print(f"  {col:20s} | Type: {str(dtype):15s} | Non-null: {non_null:,} | Null: {null_count:,}")
        else:
            print(f"  {col:20s} | Type: {str(dtype):15s} | (geometry column)")
    
    print("\n" + "="*80)
    print("SAMPLE DATA (first 5 rows)")
    print("="*80)
    
    # show first 5 rows, excluding geometry for readability
    cols_to_show = [col for col in gdf.columns if col != 'geometry']
    sample = gdf[cols_to_show].head(5)
    
    # set pandas display options for better readability
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    pd.set_option('display.max_colwidth', 30)
    
    print(sample.to_string(index=False))
    
    print("\n" + "="*80)
    print("STATISTICS FOR NUMERIC COLUMNS")
    print("="*80)
    
    # show statistics for numeric columns
    numeric_cols = gdf.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns
    numeric_cols = [col for col in numeric_cols if col != 'geometry']
    
    if len(numeric_cols) > 0:
        for col in numeric_cols:
            print(f"\n{col}:")
            print(f"  Min: {gdf[col].min()}")
            print(f"  Max: {gdf[col].max()}")
            print(f"  Mean: {gdf[col].mean():.2f}")
            print(f"  Sum: {gdf[col].sum():,.0f}")
            print(f"  Non-zero values: {(gdf[col] > 0).sum():,}")
    
    print("\n" + "="*80)
    print("\n💡 Look for population columns with names like:")
    print("   TOT_P, POP, TOTAL_POP, POP_2021, inhabitants, etc.")
    print("\n   These should have values > 1 (actual population counts)")
    print("="*80 + "\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Inspect population dataset")
    parser.add_argument(
        '--file',
        type=str,
        default='data/ESTAT_Census_2021_V2.gpkg',
        help='Path to data file (default: data/ESTAT_Census_2021_V2.gpkg)'
    )
    
    args = parser.parse_args()
    
    if not Path(args.file).exists():
        print(f"❌ File not found: {args.file}")
        sys.exit(1)
    
    inspect_data(args.file)

