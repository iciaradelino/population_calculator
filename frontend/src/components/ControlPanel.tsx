'use client'

interface ControlPanelProps {
  minutes: number
  mode: string
  onMinutesChange: (minutes: number) => void
  onModeChange: (mode: string) => void
  onCalculate: () => void
  disabled: boolean
  isLoading: boolean
}

export default function ControlPanel({
  minutes,
  mode,
  onMinutesChange,
  onModeChange,
  onCalculate,
  disabled,
  isLoading,
}: ControlPanelProps) {
  const travelModes = [
    { value: 'foot-walking', label: 'Walking', icon: '🚶' },
    { value: 'cycling-regular', label: 'Cycling', icon: '🚴' },
    { value: 'driving-car', label: 'Driving', icon: '🚗' },
  ]

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h2 className="text-lg font-semibold mb-4 text-gray-800">
          Travel Time Settings
        </h2>

        {/* minutes slider */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Travel Time: <span className="text-primary-600 font-bold">{minutes}</span> minutes
          </label>
          <input
            type="range"
            min="5"
            max="60"
            step="5"
            value={minutes}
            onChange={(e) => onMinutesChange(Number(e.target.value))}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-primary-600"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>5 min</span>
            <span>60 min</span>
          </div>
        </div>

        {/* travel mode selector */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Travel Mode
          </label>
          <div className="grid grid-cols-3 gap-2">
            {travelModes.map((m) => (
              <button
                key={m.value}
                onClick={() => onModeChange(m.value)}
                className={`
                  p-3 rounded-lg border-2 transition-all
                  ${
                    mode === m.value
                      ? 'border-primary-600 bg-primary-50 text-primary-700'
                      : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                <div className="text-2xl mb-1">{m.icon}</div>
                <div className="text-xs font-medium">{m.label}</div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* calculate button */}
      <button
        onClick={onCalculate}
        disabled={disabled}
        className={`
          w-full py-3 px-4 rounded-lg font-semibold text-white
          transition-all duration-200
          ${
            disabled
              ? 'bg-gray-300 cursor-not-allowed'
              : 'bg-primary-600 hover:bg-primary-700 active:scale-95'
          }
        `}
      >
        {isLoading ? (
          <span className="flex items-center justify-center gap-2">
            <svg
              className="animate-spin h-5 w-5"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              ></path>
            </svg>
            Calculating...
          </span>
        ) : (
          'Calculate Population'
        )}
      </button>
    </div>
  )
}

