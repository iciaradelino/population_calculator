# Deployment Guide: Vercel + Neon (100% Free)

This guide walks you through deploying your Population Calculator application using Vercel (frontend + backend) and Neon (PostgreSQL database).

## 📋 Prerequisites

- GitHub account
- Vercel account (sign up at vercel.com with GitHub)
- Neon account (sign up at neon.tech)
- Your 1.8GB population data file (ESTAT_Census_2021_V2.gpkg)

---

## Phase 1: Setup Neon Database (PostgreSQL + PostGIS)

### Step 1: Create Neon Account & Project

1. Go to https://neon.tech
2. Click "Sign Up" and sign in with GitHub
3. Click "Create a project"
   - **Name**: `population-calculator`
   - **Region**: Choose closest to your users (Europe recommended)
   - **PostgreSQL version**: 15 or 16
4. Click "Create Project"

### Step 2: Enable PostGIS Extension

1. In your Neon dashboard, go to "SQL Editor"
2. Run this SQL command:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
```

3. Verify it worked:

```sql
SELECT PostGIS_Version();
```

You should see the PostGIS version number.

### Step 3: Get Connection String

1. In Neon dashboard, click on your project
2. Go to "Connection Details"
3. Copy the connection string (it looks like):
   ```
   postgresql://username:password@ep-xxx-xxx.region.aws.neon.tech/neondb?sslmode=require
   ```
4. **Save this** - you'll need it in multiple places!

### ⚠️ Step 4: Important - Free Tier Storage Limit

**Neon Free Tier: 512 MB storage** (not 10 GB - correction!)

Your full Europe dataset is 1.8 GB, which exceeds this limit. 

**Solution**: We'll load **Spain only** (~80 MB) for the proof of concept.

- ✅ App works perfectly for Spanish locations
- ✅ All features functional
- ❌ Other countries will show 0 population (no data)

See `NEON_FREE_TIER_LIMITS.md` for details and upgrade options.

---

## Phase 2: Upload Data to Neon

**Understanding Your Data:**
- You have a **source file**: `backend/data/ESTAT_Census_2021_V2.gpkg` (1.8GB GeoPackage)
- You already loaded this into your **local Docker PostgreSQL** database
- Now you need to load the **same source file** into **Neon** (your production database)
- These are two separate databases with the same data

Think of it like: You cooked a meal at home (local). Now you need to cook the same meal at a restaurant (Neon). Same recipe, different kitchen!

You need to get your 1.8GB population data into Neon. Here are two options:

### Option A: Direct Upload from Your Laptop (Recommended)

1. **Update your local `.env` file** in the `backend` folder:

**Important**: You already have a local DATABASE_URL. Keep both! Comment/uncomment as needed:

```bash
# Local development (Docker PostgreSQL) - KEEP THIS
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/population_db

# Production (Neon) - UNCOMMENT THIS when uploading to Neon
DATABASE_URL=postgresql://your-neon-connection-string-here
```

After uploading, you can switch back to local for development.

2. **Clear any failed uploads** (if you already tried uploading):

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Quick cleanup
python -c "from sqlalchemy import create_engine, text; from dotenv import load_dotenv; load_dotenv(); from app.config import settings; engine = create_engine(settings.database_url); conn = engine.connect(); conn.execute(text('TRUNCATE TABLE IF EXISTS population_grid_2021')); conn.close(); print('✓ Cleared')"
```

3. **Run the Spain-only ingestion script**:

```bash
python scripts/ingest_spain_only.py --file data/ESTAT_Census_2021_V2.gpkg
```

This will take 3-5 minutes and load only Spanish data (~80 MB, fits in free tier).

4. **Verify the upload**:

```bash
python scripts/test_neon_connection.py
```

You should see ~50,000-100,000 records (Spain only) with total population ~47 million.

### Option B: Using pg_restore (If you have a database dump)

If you already have a PostgreSQL dump file:

```bash
pg_restore -h your-neon-host.neon.tech -U your-username -d neondb -v your_dump.sql
```

---

## Phase 3: Push Code to GitHub

1. **Make sure all changes are committed**:

```bash
git add .
git commit -m "Add Vercel deployment configuration"
git push origin main
```

2. **Verify on GitHub** that these new files are present:
   - `vercel.json`
   - `api/index.py`
   - `api/requirements.txt`
   - `.vercelignore`

---

## Phase 4: Deploy to Vercel

### Step 1: Import Project to Vercel

1. Go to https://vercel.com
2. Click "Add New..." → "Project"
3. Import your GitHub repository: `population_calculator`
4. Vercel will detect it's a monorepo

### Step 2: Configure Build Settings

Vercel should auto-detect the configuration from `vercel.json`, but verify:

**Framework Preset**: Next.js
**Root Directory**: `frontend`
**Build Command**: `npm run build` (default)
**Output Directory**: `.next` (default)

### Step 3: Set Environment Variables

Click "Environment Variables" and add these:

#### For Production:

| Variable Name | Value | Notes |
|--------------|-------|-------|
| `DATABASE_URL` | Your Neon connection string | From Phase 1, Step 3 |
| `CORS_ORIGINS` | `https://your-app.vercel.app,http://localhost:3000` | Replace with your actual domain |
| `ORS_API_KEY` | (leave empty) | Optional - free tier works |

**Important**: 
- The `DATABASE_URL` must include `?sslmode=require` at the end
- You'll update `CORS_ORIGINS` after first deployment with your actual Vercel URL

### Step 4: Deploy!

1. Click "Deploy"
2. Wait 3-5 minutes for build to complete
3. Vercel will give you a URL like: `https://population-calculator-xyz.vercel.app`

### Step 5: Update CORS Origins

1. Copy your deployed URL
2. Go back to Vercel → Your Project → Settings → Environment Variables
3. Edit `CORS_ORIGINS` to include your actual URL:
   ```
   https://population-calculator-xyz.vercel.app,http://localhost:3000
   ```
4. Click "Redeploy" to apply changes

---

## Phase 5: Test Your Deployment

1. Visit your Vercel URL: `https://your-app.vercel.app`
2. Click on the map to select a location
3. Choose travel mode and time
4. Click "Calculate Population"
5. You should see:
   - Blue isochrone polygon on the map
   - Population count in the results panel

### Troubleshooting

**If you see "API request failed":**

1. Open browser DevTools (F12) → Console
2. Check for CORS errors → Update `CORS_ORIGINS` environment variable
3. Check for database errors → Verify `DATABASE_URL` is correct

**Check API directly:**
- Visit: `https://your-app.vercel.app/api/health`
- Should return: `{"status": "ok", "database": "connected"}`

**If database not connected:**
1. Verify PostGIS is enabled in Neon
2. Check DATABASE_URL includes `?sslmode=require`
3. Check Neon project isn't suspended (free tier)

---

## Phase 6: Monitor & Maintain

### Neon Free Tier Limits

- **Storage**: 10GB (you're using ~2GB, plenty of room!)
- **Compute**: 300 hours/month
- **Projects**: 1 project

Your usage: ✅ Well within limits

### Vercel Free Tier Limits

- **Bandwidth**: 100GB/month
- **Serverless Function Execution**: 100GB-hours
- **Build Time**: 6000 minutes/month

For a personal project: ✅ Should be fine

### Check Usage

**Neon:**
- Dashboard → Project → Usage tab

**Vercel:**
- Dashboard → Your Project → Analytics

---

## Cost Breakdown

| Service | Plan | Cost | What You Get |
|---------|------|------|--------------|
| Vercel | Hobby (Free) | $0 | Frontend + Backend hosting |
| Neon | Free Tier | $0 | 10GB PostgreSQL + PostGIS |
| OpenRouteService | Free | $0 | Isochrone API (2000 req/day) |
| **TOTAL** | | **$0/month** | 🎉 |

---

## Local Development After Deployment

Your local setup still works! Keep using:

```bash
# terminal 1 - local database
docker-compose up

# terminal 2 - backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# terminal 3 - frontend
cd frontend
npm run dev
```

The production environment is completely separate.

---

## Updating Your Deployment

Whenever you make code changes:

```bash
git add .
git commit -m "Your changes"
git push origin main
```

Vercel automatically redeploys! 🚀

**Note**: Database changes require manual migration (rerun ingestion script or use SQL scripts).

---

## Advanced: Custom Domain (Optional)

If you own a domain:

1. Vercel → Your Project → Settings → Domains
2. Add your domain (e.g., `population.yourdomain.com`)
3. Update DNS records as Vercel instructs
4. Update `CORS_ORIGINS` environment variable with new domain

---

## Need Help?

**Neon Issues:**
- Docs: https://neon.tech/docs
- Discord: https://discord.gg/neon

**Vercel Issues:**
- Docs: https://vercel.com/docs
- Discord: https://vercel.com/discord

**Check Function Logs:**
- Vercel Dashboard → Your Project → Functions
- Click on any function to see logs

---

## Summary Checklist

- [ ] Neon account created
- [ ] PostGIS extension enabled
- [ ] Database connection string saved
- [ ] 1.8GB population data uploaded to Neon
- [ ] Code pushed to GitHub
- [ ] Vercel project imported
- [ ] Environment variables set
- [ ] First deployment successful
- [ ] CORS origins updated with actual URL
- [ ] Application tested and working
- [ ] Celebrate! 🎉

---

## What's Running Where

```
┌─────────────────────────────────────────┐
│  Your Browser                           │
│  https://population-calc.vercel.app     │
└────────────┬────────────────────────────┘
             │
             ├─→ Next.js Frontend (Vercel)
             │   ├─ MapLibre GL JS
             │   └─ React Components
             │
             └─→ /api/* routes (Vercel Functions)
                 └─ FastAPI Backend
                     ├─→ OpenRouteService API
                     │   (isochrone generation)
                     │
                     └─→ Neon PostgreSQL + PostGIS
                         (population data)
```

All hosted on edge servers, globally distributed! ⚡

