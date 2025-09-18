"""
Legacy main routes file - DEPRECATED

The routes have been reorganized:
- LLM/RAG routes: routes/llm.py
- Database/Sensor routes: routes/database.py

This file is kept for backwards compatibility but should not be used.
"""

from fastapi import APIRouter
from routes.llm import router as llm_router  
from routes.database import router as database_router

# Legacy router for backwards compatibility
api = APIRouter()

# Include sub-routers for backwards compatibility
api.include_router(llm_router, prefix="")
api.include_router(database_router, prefix="")

# Note: This approach is deprecated. Use the individual routers directly in main.py instead.
