"""
vercel serverless function entry point for fastapi backend
"""
import sys
from pathlib import Path

# add backend to python path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from app.main import app

# export the fastapi app directly for vercel
# vercel will handle the asgi wrapping
__all__ = ['app']

