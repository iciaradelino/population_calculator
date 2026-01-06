'use client'

import { useEffect, useRef, useState } from 'react'
import maplibregl from 'maplibre-gl'

interface MapProps {
  onMapClick: (lat: number, lon: number) => void
  location: { lat: number; lon: number } | null
  isochrone?: any
}

export default function Map({ onMapClick, location, isochrone }: MapProps) {
  const mapContainer = useRef<HTMLDivElement>(null)
  const map = useRef<maplibregl.Map | null>(null)
  const marker = useRef<maplibregl.Marker | null>(null)
  const [mapLoaded, setMapLoaded] = useState(false)

  useEffect(() => {
    if (!mapContainer.current || map.current) return

    // initialize map with openstreetmap tiles
    map.current = new maplibregl.Map({
      container: mapContainer.current,
      style: {
        version: 8,
        sources: {
          osm: {
            type: 'raster',
            tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
            tileSize: 256,
            attribution:
              '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
          },
        },
        layers: [
          {
            id: 'osm',
            type: 'raster',
            source: 'osm',
            minzoom: 0,
            maxzoom: 19,
          },
        ],
      },
      center: [-3.7038, 40.4168], // default: madrid
      zoom: 10,
    })

    // add navigation controls
    map.current.addControl(new maplibregl.NavigationControl(), 'top-right')

    // handle map clicks
    map.current.on('click', (e) => {
      const { lng, lat } = e.lngLat
      onMapClick(lat, lng)
    })

    map.current.on('load', () => {
      setMapLoaded(true)
    })

    return () => {
      if (map.current) {
        map.current.remove()
        map.current = null
      }
    }
  }, [onMapClick])

  // update marker when location changes
  useEffect(() => {
    if (!map.current || !mapLoaded) return

    // remove existing marker
    if (marker.current) {
      marker.current.remove()
      marker.current = null
    }

    // add new marker if location exists
    if (location) {
      marker.current = new maplibregl.Marker({ 
        color: '#dc2626', // red color for better visibility
        scale: 1.2 // slightly larger marker
      })
        .setLngLat([location.lon, location.lat])
        .addTo(map.current)

      // fly to location
      map.current.flyTo({
        center: [location.lon, location.lat],
        zoom: 12,
      })
    }
  }, [location, mapLoaded])

  // display isochrone polygon when available
  useEffect(() => {
    if (!map.current || !mapLoaded) return

    const sourceId = 'isochrone-source'
    const fillLayerId = 'isochrone-fill'
    const lineLayerId = 'isochrone-line'

    // function to update isochrone on map
    const updateIsochrone = () => {
      if (!map.current) return

      // remove existing layers and source
      if (map.current.getLayer(fillLayerId)) {
        map.current.removeLayer(fillLayerId)
      }
      if (map.current.getLayer(lineLayerId)) {
        map.current.removeLayer(lineLayerId)
      }
      if (map.current.getSource(sourceId)) {
        map.current.removeSource(sourceId)
      }

      // add new isochrone if available
      if (isochrone && isochrone.geometry) {
        // add source
        map.current.addSource(sourceId, {
          type: 'geojson',
          data: isochrone
        })

        // add fill layer
        map.current.addLayer({
          id: fillLayerId,
          type: 'fill',
          source: sourceId,
          paint: {
            'fill-color': '#0ea5e9',
            'fill-opacity': 0.3
          }
        })

        // add outline layer
        map.current.addLayer({
          id: lineLayerId,
          type: 'line',
          source: sourceId,
          paint: {
            'line-color': '#0284c7',
            'line-width': 2
          }
        })

        // fit bounds to isochrone
        const bounds = new maplibregl.LngLatBounds()
        
        // handle both polygon and multipolygon
        const coords = isochrone.geometry.type === 'Polygon'
          ? isochrone.geometry.coordinates[0]
          : isochrone.geometry.coordinates[0][0]
        
        coords.forEach((coord: [number, number]) => {
          bounds.extend(coord as [number, number])
        })

        // include the marker location in bounds to ensure it's visible
        if (location) {
          bounds.extend([location.lon, location.lat])
        }

        map.current.fitBounds(bounds, { padding: 80 })

        // re-add marker on top of isochrone layers to ensure visibility
        if (marker.current && location) {
          marker.current.remove()
          marker.current = new maplibregl.Marker({ 
            color: '#dc2626', // red color for better visibility
            scale: 1.2 // slightly larger marker
          })
            .setLngLat([location.lon, location.lat])
            .addTo(map.current)
        }
      }
    }

    // ensure style is loaded before updating
    if (map.current.isStyleLoaded()) {
      updateIsochrone()
    } else {
      // wait for style to load
      map.current.once('styledata', updateIsochrone)
    }

    // cleanup: remove listener if component unmounts
    return () => {
      if (map.current) {
        map.current.off('styledata', updateIsochrone)
      }
    }
  }, [isochrone, mapLoaded, location])

  return (
    <div className="relative w-full h-full min-h-[400px]">
      <div ref={mapContainer} className="absolute inset-0" />
      
      {/* map instructions overlay */}
      {!location && (
        <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-white px-4 py-2 rounded-lg shadow-lg z-10">
          <p className="text-sm text-gray-700">
            Click on the map to select a location
          </p>
        </div>
      )}
    </div>
  )
}

