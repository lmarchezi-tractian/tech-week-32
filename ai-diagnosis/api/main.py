import logging

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from routes.llm import router as llm_router
from routes.database import router as database_router

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


app = FastAPI(
    title="AI Diagnosis System",
    version="0.0.1",
    description="An AI-powered diagnosis system with document RAG and sensor data analysis",
)

# Include routers
app.include_router(llm_router)
app.include_router(database_router)


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Main"])
async def health_check():
    return {"status": "ok"}
