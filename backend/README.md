# Backend - Population Calculator API

FastAPI backend for calculating population within travel time isochrones.

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create `.env` file:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/population_db
ORS_API_KEY=
```

### 4. Start Database

From project root:

```bash
docker-compose up -d
```

### 5. Initialize Database

Create tables and enable PostGIS:

```bash
python -m app.db.init_db
```

### 6. Run Development Server

```bash
uvicorn app.main:app --reload --port 8000
```

API will be available at http://localhost:8000

API documentation at http://localhost:8000/docs

## Project Structure

```
backend/
├── app/
│   ├── main.py           # application entry point
│   ├── config.py         # configuration settings
│   ├── api/              # api endpoints
│   │   └── health.py     # health check endpoint
│   ├── db/               # database setup
│   │   └── session.py    # database session management
│   └── services/         # business logic
│       ├── isochrone.py  # isochrone generation (phase 1)
│       └── population.py # population calculation (phase 3)
└── requirements.txt
```

## API Endpoints

### GET /api/health
Health check endpoint - verifies database connectivity

### POST /api/population (to be implemented in Phase 1)
Calculate population within isochrone

Request body:
```json
{
  "lat": 52.52,
  "lon": 13.405,
  "minutes": 15,
  "mode": "driving-car",
  "method": "centroid"
}
```

## Development Phases

- ✅ **Phase 0**: Basic skeleton with health endpoint - COMPLETE
- ✅ **Phase 1**: Isochrone generation via ORS API - COMPLETE
- **Phase 2**: Population grid data ingestion script (next)
- **Phase 3**: Spatial intersection and population calculation
- **Phase 4**: Additional optimization

## Phase 1 Implementation ✅

Isochrone generation is now fully functional:

### Features
- OpenRouteService API integration
- Three travel modes: walking, cycling, driving
- Travel time range: 1-60 minutes
- Intelligent caching (reduces API calls)
- Comprehensive error handling
- Rate limit detection

### Caching Strategy
Coordinates are rounded to 3 decimal places (~100m precision) for cache keys. This reduces duplicate API calls for nearby locations while maintaining reasonable accuracy.

### Error Handling
- Invalid coordinates: 400 Bad Request
- ORS rate limits: 503 with helpful message
- Network errors: 503 Service Unavailable
- Invalid travel mode: 400 Bad Request

