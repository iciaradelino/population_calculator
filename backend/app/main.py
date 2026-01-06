from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api import health, population

app = FastAPI(
    title="Population Calculator API",
    description="Calculate population within travel time isochrones",
    version="0.1.0"
)

# cors middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(population.router, prefix="/api", tags=["population"])


@app.get("/")
async def root():
    """root endpoint"""
    return {
        "message": "Population Calculator API",
        "version": "0.1.0",
        "docs": "/docs"
    }

