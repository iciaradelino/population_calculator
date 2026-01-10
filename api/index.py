"""
vercel serverless function entry point for fastapi backend
"""
import sys
from pathlib import Path

# add backend to python path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from app.main import app

# vercel expects a variable named 'app' or handler function
handler = app

