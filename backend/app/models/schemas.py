"""
pydantic schemas for api request/response validation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any


class PopulationRequest(BaseModel):
    """request schema for population calculation"""
    lat: float = Field(..., ge=-90, le=90, description="latitude in WGS84")
    lon: float = Field(..., ge=-180, le=180, description="longitude in WGS84")
    minutes: int = Field(..., ge=1, le=60, description="travel time in minutes")
    mode: str = Field(..., description="travel mode")
    method: str = Field(default="area_weighted", description="spatial calculation method")
    
    @field_validator('mode')
    @classmethod
    def validate_mode(cls, v: str) -> str:
        """validate travel mode"""
        allowed_modes = ['foot-walking', 'cycling-regular', 'driving-car']
        if v not in allowed_modes:
            raise ValueError(f'mode must be one of {allowed_modes}')
        return v
    
    @field_validator('method')
    @classmethod
    def validate_method(cls, v: str) -> str:
        """validate spatial method"""
        allowed_methods = ['centroid', 'intersects', 'area_weighted']
        if v not in allowed_methods:
            raise ValueError(f'method must be one of {allowed_methods}')
        return v


class SourceAttribution(BaseModel):
    """data source attribution"""
    population_grid: str = "Eurostat/GISCO Census grid 2021"
    routing: str = "openrouteservice (ORS) public API"
    basemap: str = "OpenStreetMap (via MapLibre tiles provider)"


class PopulationResponse(BaseModel):
    """response schema for population calculation"""
    input: PopulationRequest
    population: int = Field(..., description="total population within isochrone")
    isochrone: dict = Field(..., description="isochrone geojson feature")
    sources: SourceAttribution
    demographics: dict = Field(default_factory=dict, description="demographic breakdown (gender, age, employment)")


