# Frontend - Population Calculator

Next.js frontend for the Population Calculator application.

## Setup

### 1. Install Dependencies

```bash
npm install
# or
yarn install
```

### 2. Configure Environment

Create `.env.local` file:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
# or
yarn dev
```

Open http://localhost:3000 in your browser.

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx      # root layout
│   │   ├── page.tsx        # home page
│   │   └── globals.css     # global styles
│   ├── components/
│   │   ├── Map.tsx         # maplibre map component
│   │   ├── ControlPanel.tsx        # travel time controls
│   │   ├── ResultDisplay.tsx       # population result display
│   │   └── AttributionFooter.tsx   # data attribution
│   └── lib/
│       └── api.ts          # backend api client
├── tailwind.config.ts
├── tsconfig.json
└── package.json
```

## Features

- **Interactive Map**: Click to select location (MapLibre GL JS with OpenStreetMap tiles)
- **Travel Time Slider**: Adjust travel time (5-60 minutes)
- **Mode Selector**: Choose between walking, cycling, or driving
- **Result Display**: Shows calculated population (Phase 1+)
- **Attribution**: Proper data source attribution

## Technologies

- **Next.js 14+**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **MapLibre GL JS**: Interactive map rendering

## Development

The skeleton is complete with all UI components but no backend integration yet.

API integration will be implemented in Phase 1.

