"""
population calculation service
calculates population within isochrone polygons using postgis
"""
import json
from typing import Dict, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session


async def compute_population_within_isochrone(
    iso_geojson: dict,
    db: Session,
    method: str = "area_weighted"
) -> Dict:
    """
    calculate population within isochrone polygon using spatial query
    
    args:
        iso_geojson: geojson feature with polygon geometry
        db: database session
        method: spatial method (centroid, intersects, area_weighted)
    
    returns:
        dict with population count and metadata
    """
    # extract geometry from geojson feature
    if 'geometry' in iso_geojson:
        geometry = iso_geojson['geometry']
    else:
        geometry = iso_geojson
    
    # convert geometry to geojson string
    geojson_str = json.dumps(geometry)
    
    # choose query based on method
    if method == "centroid":
        # include cell if its centroid is within the isochrone
        query = text("""
            WITH iso AS (
                SELECT ST_Transform(
                    ST_SetSRID(ST_GeomFromGeoJSON(:geojson), 4326),
                    3035
                ) AS geom
            )
            SELECT 
                COALESCE(SUM(pg.population), 0) AS total_population,
                COUNT(*) AS cell_count,
                COALESCE(SUM(CASE WHEN pg.male IS NOT NULL AND pg.male >= 0 THEN pg.male ELSE 0 END), 0) AS male_population,
                COALESCE(SUM(CASE WHEN pg.female IS NOT NULL AND pg.female >= 0 THEN pg.female ELSE 0 END), 0) AS female_population,
                COALESCE(SUM(CASE WHEN pg.employed IS NOT NULL AND pg.employed >= 0 THEN pg.employed ELSE 0 END), 0) AS employed_population,
                COALESCE(SUM(CASE WHEN pg.age_0_14 IS NOT NULL AND pg.age_0_14 >= 0 THEN pg.age_0_14 ELSE 0 END), 0) AS age_0_14,
                COALESCE(SUM(CASE WHEN pg.age_15_64 IS NOT NULL AND pg.age_15_64 >= 0 THEN pg.age_15_64 ELSE 0 END), 0) AS age_15_64,
                COALESCE(SUM(CASE WHEN pg.age_65_plus IS NOT NULL AND pg.age_65_plus >= 0 THEN pg.age_65_plus ELSE 0 END), 0) AS age_65_plus
            FROM population_grid_2021 pg, iso
            WHERE ST_Contains(iso.geom, ST_Centroid(pg.geom))
        """)
    
    elif method == "intersects":
        # include cell if it intersects the isochrone at all
        query = text("""
            WITH iso AS (
                SELECT ST_Transform(
                    ST_SetSRID(ST_GeomFromGeoJSON(:geojson), 4326),
                    3035
                ) AS geom
            )
            SELECT 
                COALESCE(SUM(pg.population), 0) AS total_population,
                COUNT(*) AS cell_count,
                COALESCE(SUM(CASE WHEN pg.male IS NOT NULL AND pg.male >= 0 THEN pg.male ELSE 0 END), 0) AS male_population,
                COALESCE(SUM(CASE WHEN pg.female IS NOT NULL AND pg.female >= 0 THEN pg.female ELSE 0 END), 0) AS female_population,
                COALESCE(SUM(CASE WHEN pg.employed IS NOT NULL AND pg.employed >= 0 THEN pg.employed ELSE 0 END), 0) AS employed_population,
                COALESCE(SUM(CASE WHEN pg.age_0_14 IS NOT NULL AND pg.age_0_14 >= 0 THEN pg.age_0_14 ELSE 0 END), 0) AS age_0_14,
                COALESCE(SUM(CASE WHEN pg.age_15_64 IS NOT NULL AND pg.age_15_64 >= 0 THEN pg.age_15_64 ELSE 0 END), 0) AS age_15_64,
                COALESCE(SUM(CASE WHEN pg.age_65_plus IS NOT NULL AND pg.age_65_plus >= 0 THEN pg.age_65_plus ELSE 0 END), 0) AS age_65_plus
            FROM population_grid_2021 pg, iso
            WHERE ST_Intersects(iso.geom, pg.geom)
        """)
    
    elif method == "area_weighted":
        # weight population by intersection area
        query = text("""
            WITH iso AS (
                SELECT ST_Transform(
                    ST_SetSRID(ST_GeomFromGeoJSON(:geojson), 4326),
                    3035
                ) AS geom
            ),
            weighted AS (
                SELECT 
                    pg.population,
                    pg.male,
                    pg.female,
                    pg.employed,
                    pg.age_0_14,
                    pg.age_15_64,
                    pg.age_65_plus,
                    (ST_Area(ST_Intersection(iso.geom, pg.geom)) / ST_Area(pg.geom)) AS weight
                FROM population_grid_2021 pg, iso
                WHERE ST_Intersects(iso.geom, pg.geom)
            )
            SELECT 
                COALESCE(SUM(population * weight), 0) AS total_population,
                COUNT(*) AS cell_count,
                COALESCE(SUM(CASE WHEN male IS NOT NULL AND male >= 0 THEN male * weight ELSE 0 END), 0) AS male_population,
                COALESCE(SUM(CASE WHEN female IS NOT NULL AND female >= 0 THEN female * weight ELSE 0 END), 0) AS female_population,
                COALESCE(SUM(CASE WHEN employed IS NOT NULL AND employed >= 0 THEN employed * weight ELSE 0 END), 0) AS employed_population,
                COALESCE(SUM(CASE WHEN age_0_14 IS NOT NULL AND age_0_14 >= 0 THEN age_0_14 * weight ELSE 0 END), 0) AS age_0_14,
                COALESCE(SUM(CASE WHEN age_15_64 IS NOT NULL AND age_15_64 >= 0 THEN age_15_64 * weight ELSE 0 END), 0) AS age_15_64,
                COALESCE(SUM(CASE WHEN age_65_plus IS NOT NULL AND age_65_plus >= 0 THEN age_65_plus * weight ELSE 0 END), 0) AS age_65_plus
            FROM weighted
        """)
    
    else:
        raise ValueError(f"Unknown method: {method}")
    
    # execute query
    result = db.execute(query, {"geojson": geojson_str})
    row = result.fetchone()
    
    total_population = int(row[0]) if row[0] is not None else 0
    cell_count = int(row[1]) if row[1] is not None else 0
    
    # extract demographic data (if available)
    demographics = {}
    if len(row) >= 8:  # check if demographic columns are in result
        male = int(row[2]) if row[2] is not None else 0
        female = int(row[3]) if row[3] is not None else 0
        employed = int(row[4]) if row[4] is not None else 0
        age_0_14 = int(row[5]) if row[5] is not None else 0
        age_15_64 = int(row[6]) if row[6] is not None else 0
        age_65_plus = int(row[7]) if row[7] is not None else 0
        
        demographics = {
            "male": male,
            "female": female,
            "employed": employed,
            "unemployed": total_population - employed if employed > 0 and total_population >= employed else None,
            "age_0_14": age_0_14,
            "age_15_64": age_15_64,
            "age_65_plus": age_65_plus
        }
    
    return {
        "population": total_population,
        "cell_count": cell_count,
        "method": method,
        "data_source": "Eurostat/GISCO Census grid 2021",
        "demographics": demographics
    }

