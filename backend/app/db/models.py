"""
sqlalchemy database models
"""
from sqlalchemy import Column, String, Integer, Text, DateTime, Float, Numeric
from sqlalchemy.ext.declarative import declarative_base
from geoalchemy2 import Geometry
from datetime import datetime

Base = declarative_base()


class IsochroneCache(Base):
    """
    cache table for isochrone polygons
    reduces api calls to ors
    """
    __tablename__ = 'isochrone_cache'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    lat_rounded = Column(Float, nullable=False, index=True)
    lon_rounded = Column(Float, nullable=False, index=True)
    minutes = Column(Integer, nullable=False, index=True)
    mode = Column(String(50), nullable=False, index=True)
    geojson = Column(Text, nullable=False)  # stored as json string
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<IsochroneCache(lat={self.lat_rounded}, lon={self.lon_rounded}, minutes={self.minutes}, mode={self.mode})>"


class PopulationGrid2021(Base):
    """
    eurostat/gisco census grid 2021
    contains population data at 1km resolution
    geometry stored in epsg:3035 (european laea projection)
    """
    __tablename__ = 'population_grid_2021'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    cell_id = Column(String(50), nullable=False, unique=True, index=True)
    population = Column(Numeric, nullable=False, default=0)
    geom = Column(Geometry('POLYGON', srid=3035), nullable=False)
    
    # demographic columns (may contain -9999 for missing data)
    male = Column(Float, nullable=True)  # M column
    female = Column(Float, nullable=True)  # F column
    employed = Column(Float, nullable=True)  # EMP column
    age_0_14 = Column(Float, nullable=True)  # Y_LT15 column
    age_15_64 = Column(Float, nullable=True)  # Y_1564 column
    age_65_plus = Column(Float, nullable=True)  # Y_GE65 column
    
    def __repr__(self):
        return f"<PopulationGrid2021(cell_id={self.cell_id}, pop={self.population})>"
