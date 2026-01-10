/**
 * api client for backend communication
 */

// in production (vercel), backend is at /api on same domain
// in development, backend runs on port 8000
const API_URL = process.env.NEXT_PUBLIC_API_URL || 
  (process.env.NODE_ENV === 'production' ? '' : 'http://localhost:8000')

export interface PopulationRequest {
  lat: number
  lon: number
  minutes: number
  mode: string
  method?: string
}

export interface PopulationResponse {
  input: PopulationRequest
  population: number
  isochrone: any
  sources: {
    population_grid: string
    routing: string
    basemap: string
  }
}

/**
 * calculate population within isochrone
 */
export async function calculatePopulation(
  request: PopulationRequest
): Promise<PopulationResponse> {
  const response = await fetch(`${API_URL}/api/population`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || `API request failed: ${response.statusText}`)
  }

  return response.json()
}

/**
 * check backend health
 */
export async function checkHealth(): Promise<any> {
  const response = await fetch(`${API_URL}/api/health`)
  
  if (!response.ok) {
    throw new Error(`Health check failed: ${response.statusText}`)
  }

  return response.json()
}
