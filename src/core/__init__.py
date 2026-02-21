"""
Core module: contratos, proveedores e inyección de dependencias.

Exporta:
- Interfaces/Contracts (MarketDataPoint, MarketDataRequest, MarketDataResponse)
- Providers (MarketDataProvider)
- Container/Wire (para inyección de dependencias)
"""

from src.core.contracts.market_data import (
    MarketDataPoint,
    MarketDataRequest,
    MarketDataResponse,
)
from src.core.providers.market_data import MarketDataProvider
from src.core.wire import Container

__all__ = [
    # Contracts
    "MarketDataPoint",
    "MarketDataRequest",
    "MarketDataResponse",
    # Providers
    "MarketDataProvider",
    # Wire/DI
    "Container",
]
