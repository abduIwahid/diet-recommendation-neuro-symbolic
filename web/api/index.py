"""Vercel Python function: FastAPI symbolic API under /api.
Core modules in _core are synced from the repo root by backend/sync_vercel_api.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "_core"))
from fastapi import FastAPI
from main import app as backend_app
app = FastAPI(title="Diet Check API (Vercel)")
app.mount("/api", backend_app)
