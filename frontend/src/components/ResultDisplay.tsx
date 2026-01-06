'use client'

interface ResultDisplayProps {
  result: any
  isLoading: boolean
}

export default function ResultDisplay({ result, isLoading }: ResultDisplayProps) {
  if (isLoading) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 text-center">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-3/4 mx-auto mb-4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2 mx-auto"></div>
        </div>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 text-center border-2 border-dashed border-gray-300">
        <p className="text-gray-500 text-sm">
          Select a location and click Calculate to see population data
        </p>
      </div>
    )
  }

  const demographics = result.demographics || {}
  const hasValidDemographics = demographics.male > 0 || demographics.female > 0

  return (
    <div className="bg-gradient-to-br from-primary-50 to-primary-100 rounded-lg p-6 border-2 border-primary-200">
      <h3 className="text-sm font-medium text-primary-800 mb-2">
        Population within Area
      </h3>
      
      {result.population !== undefined ? (
        <>
          <div className="text-4xl font-bold text-primary-900 mb-2">
            {result.population.toLocaleString()}
          </div>
          
          {/* demographic breakdown */}
          {hasValidDemographics && result.population > 0 && (
            <div className="mt-4 space-y-3 text-sm text-primary-800">
              {/* gender split */}
              {(demographics.male > 0 || demographics.female > 0) && (
                <div className="bg-white/60 rounded p-3">
                  <div className="font-semibold mb-2 flex items-center gap-2">
                    <span>👥</span> Gender
                  </div>
                  <div className="space-y-1 text-xs">
                    <div className="flex justify-between">
                      <span>Women:</span>
                      <span className="font-medium">{demographics.female?.toLocaleString() || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Men:</span>
                      <span className="font-medium">{demographics.male?.toLocaleString() || 0}</span>
                    </div>
                  </div>
                </div>
              )}
              
              {/* employment */}
              {demographics.employed > 0 && (
                <div className="bg-white/60 rounded p-3">
                  <div className="font-semibold mb-2 flex items-center gap-2">
                    <span>💼</span> Employment
                  </div>
                  <div className="space-y-1 text-xs">
                    <div className="flex justify-between">
                      <span>Employed:</span>
                      <span className="font-medium">{demographics.employed?.toLocaleString() || 0}</span>
                    </div>
                    {demographics.unemployed !== null && demographics.unemployed !== undefined && (
                      <div className="flex justify-between">
                        <span>Unemployed:</span>
                        <span className="font-medium">{demographics.unemployed?.toLocaleString() || 0}</span>
                      </div>
                    )}
                  </div>
                </div>
              )}
              
              {/* age groups */}
              {(demographics.age_0_14 > 0 || demographics.age_15_64 > 0 || demographics.age_65_plus > 0) && (
                <div className="bg-white/60 rounded p-3">
                  <div className="font-semibold mb-2 flex items-center gap-2">
                    <span>📊</span> Age Groups
                  </div>
                  <div className="space-y-1 text-xs">
                    <div className="flex justify-between">
                      <span>0-14 years:</span>
                      <span className="font-medium">{demographics.age_0_14?.toLocaleString() || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>15-64 years:</span>
                      <span className="font-medium">{demographics.age_15_64?.toLocaleString() || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>65+ years:</span>
                      <span className="font-medium">{demographics.age_65_plus?.toLocaleString() || 0}</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
          
          {result.population === 0 && (
            <p className="text-sm text-primary-700 mt-2 p-3 bg-yellow-50 border border-yellow-200 rounded">
              ℹ️ No population found in this area. Try a different location or check the data.
            </p>
          )}
          
          {result.input && (
            <div className="mt-4 text-xs text-primary-700 space-y-1">
              <p><strong>Location:</strong> {result.input.lat.toFixed(4)}, {result.input.lon.toFixed(4)}</p>
              <p><strong>Travel time:</strong> {result.input.minutes} minutes</p>
              <p><strong>Mode:</strong> {result.input.mode.replace('-', ' ')}</p>
            </div>
          )}
        </>
      ) : null}
      
      {result.message && (
        <p className="text-sm text-primary-700 mt-4 p-3 bg-white/50 rounded">
          {result.message}
        </p>
      )}
    </div>
  )
}
