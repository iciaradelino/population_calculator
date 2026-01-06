'use client'

import Map from '@/components/Map'
import ControlPanel from '@/components/ControlPanel'
import ResultDisplay from '@/components/ResultDisplay'
import AttributionFooter from '@/components/AttributionFooter'
import { useState } from 'react'
import { calculatePopulation } from '@/lib/api'

export default function Home() {
  const [location, setLocation] = useState<{ lat: number; lon: number } | null>(null)
  const [minutes, setMinutes] = useState<number>(15)
  const [mode, setMode] = useState<string>('driving-car')
  const [result, setResult] = useState<any>(null)
  const [isLoading, setIsLoading] = useState<boolean>(false)
  const [error, setError] = useState<string | null>(null)

  const handleMapClick = (lat: number, lon: number) => {
    setLocation({ lat, lon })
    setResult(null) // clear previous results
    setError(null)
  }

  const handleCalculate = async () => {
    if (!location) return

    setIsLoading(true)
    setResult(null)
    setError(null)

    try {
      const response = await calculatePopulation({
        lat: location.lat,
        lon: location.lon,
        minutes,
        mode,
        method: 'area_weighted'
      })
      
      setResult(response)
    } catch (err: any) {
      setError(err.message || 'Failed to calculate population')
      console.error('Calculation error:', err)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <main className="flex min-h-screen flex-col">
      {/* header */}
      <header className="bg-primary-700 text-white p-4 shadow-lg">
        <div className="container mx-auto">
          <h1 className="text-2xl font-bold">Population Calculator</h1>
          <p className="text-sm text-primary-100">
            Calculate population within travel time in Europe
          </p>
        </div>
      </header>

      {/* main content */}
      <div className="flex-1 flex flex-col lg:flex-row">
        {/* map container */}
        <div className="flex-1 relative">
          <Map 
            onMapClick={handleMapClick} 
            location={location}
            isochrone={result?.isochrone}
          />
        </div>

        {/* sidebar */}
        <aside className="w-full lg:w-96 bg-white shadow-lg p-6 flex flex-col gap-6">
          <ControlPanel
            minutes={minutes}
            mode={mode}
            onMinutesChange={setMinutes}
            onModeChange={setMode}
            onCalculate={handleCalculate}
            disabled={!location || isLoading}
            isLoading={isLoading}
          />

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-sm text-red-700">
                <strong>Error:</strong> {error}
              </p>
            </div>
          )}

          <ResultDisplay result={result} isLoading={isLoading} />
        </aside>
      </div>

      {/* footer */}
      <AttributionFooter />
    </main>
  )
}

