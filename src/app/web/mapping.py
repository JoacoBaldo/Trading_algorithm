"""
Central router mapping for the application.

All routers should be registered here (not inside entrypoint modules).
This module imports routers from `src.entrypoints.*` and registers
them on an `APIRouter` that the application can include.
"""
from fastapi import APIRouter

from src.entrypoints.rest import market_data_router, ml_training_router


router = APIRouter()

# Include the market data router with all its endpoints
router.include_router(market_data_router, prefix="/api")
router.include_router(ml_training_router, prefix="/api")

__all__ = ["router"]
