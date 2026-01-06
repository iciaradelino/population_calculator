"""
population calculation endpoint
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import httpx

from app.models.schemas import PopulationRequest, PopulationResponse, SourceAttribution
from app.services.isochrone import get_isochrone
from app.services.population import compute_population_within_isochrone
from app.db.session import get_db

router = APIRouter()


@router.post("/population", response_model=PopulationResponse)
async def calculate_population(
    request: PopulationRequest,
    db: Session = Depends(get_db)
):
    """
    calculate population within travel time isochrone
    
    phase 1: isochrone generation ✓
    phase 2: data ingestion ✓
    phase 3: spatial population calculation ✓
    """
    try:
        # step 1: generate isochrone polygon
        isochrone = await get_isochrone(
            lat=request.lat,
            lon=request.lon,
            minutes=request.minutes,
            mode=request.mode,
            db=db
        )
        
        # step 2: calculate population within isochrone
        pop_result = await compute_population_within_isochrone(
            iso_geojson=isochrone,
            db=db,
            method=request.method
        )
        
        # prepare response
        response = PopulationResponse(
            input=request,
            population=pop_result["population"],
            isochrone=isochrone,
            sources=SourceAttribution(),
            demographics=pop_result.get("demographics", {})
        )
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Isochrone service error: {str(e)}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


