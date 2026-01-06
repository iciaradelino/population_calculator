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

      {/* bottom right links */}
      <div className="fixed bottom-3 right-6 flex flex-col gap-3 z-50">
        {/* github repo link */}
        <a
          href="https://github.com/iciaradelino/population_calculator"
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 bg-gray-600 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-gray-500 transition-colors"
        >
          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
            <path fillRule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z" clipRule="evenodd" />
          </svg>
          <span className="text-sm font-medium">GitHub</span>
        </a>

        {/* personal website link */}
        <a
          href="https://iciaradelino.vercel.app/"
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 bg-primary-700 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-primary-600 transition-colors"
        >
          <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 3c1.66 0 3 1.34 3 3s-1.34 3-3 3-3-1.34-3-3 1.34-3 3-3zm0 14.2c-2.5 0-4.71-1.28-6-3.22.03-1.99 4-3.08 6-3.08 1.99 0 5.97 1.09 6 3.08-1.29 1.94-3.5 3.22-6 3.22z"/>
          </svg>
          <span className="text-sm font-medium">Made by Iciar Adeliño</span>
        </a>
      </div>
    </main>
  )
}

