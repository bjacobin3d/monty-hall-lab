"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_health import router as health_router
from app.api.routes_ml import router as ml_router
from app.api.routes_simulate import router as simulate_router

app = FastAPI(
    title="Monty Hall Lab",
    description="Interactive simulation of the Monty Hall problem with ML components",
    version="0.1.0",
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api", tags=["health"])
app.include_router(simulate_router, prefix="/api", tags=["simulation"])
app.include_router(ml_router, prefix="/api", tags=["ml"])
