from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.db.session import get_db_session

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    health check endpoint
    verifies api and database connectivity
    """
    try:
        # test database connection
        with get_db_session() as session:
            result = session.execute(text("SELECT 1"))
            result.fetchone()
            
            # check postgis extension
            result = session.execute(text("SELECT PostGIS_version()"))
            postgis_version = result.fetchone()
            
        return {
            "status": "ok",
            "database": "connected",
            "postgis": str(postgis_version[0]) if postgis_version else "unknown"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}"
        )

