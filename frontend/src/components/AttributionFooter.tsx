'use client'

export default function AttributionFooter() {
  return (
    <footer className="bg-gray-800 text-gray-300 py-4 px-6">
      <div className="container mx-auto">
        <div className="text-xs space-y-1">
          <p>
            <strong className="text-white">Data Sources:</strong>
          </p>
          <ul className="list-disc list-inside pl-2 space-y-1">
            <li>
              Population: Eurostat/GISCO Census grid 2021{' '}
              <a 
                href="https://gisco-services.ec.europa.eu/census/2021/Eurostat_Census-GRID_2021_V2.2.zip" 
                className="underline hover:text-white"
                target="_blank"
                rel="noopener noreferrer"
              >
                (download)
              </a>
            </li>
            <li>
              Isochrones: openrouteservice (ORS) public API
            </li>
            <li>
              Map data © <a href="https://www.openstreetmap.org/copyright" className="underline hover:text-white">OpenStreetMap</a> contributors
            </li>
          </ul>
        </div>
      </div>
    </footer>
  )
}

