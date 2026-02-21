"""
Router para endpoints de datos de mercado.
"""
from fastapi import APIRouter

from .handler import create_market_data
from .list import list_market_data

router = APIRouter(prefix="/market-data", tags=["Market Data"])

# Endpoint POST para crear/guardar datos
router.add_api_route(
    path="/",
    methods=["POST"],
    endpoint=create_market_data,
    summary="Create/Update market data",
    description="Fetch and store market data for a specific asset"
)

# Endpoint GET para listar datos
router.add_api_route(
    path="/",
    methods=["GET"],
    endpoint=list_market_data,
    summary="List market data",
    description="List stored market data with optional filters"
)
