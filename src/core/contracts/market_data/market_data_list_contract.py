"""
Contratos para el listado de datos de mercado.
"""
from __future__ import annotations
from typing import List, Optional
import datetime as dt
from pydantic import BaseModel


class MarketDataListRequest(BaseModel):
    """Parámetros para listar datos de mercado."""
    asset: str
    period: Optional[str] = None
    start_date: Optional[dt.datetime] = None
    end_date: Optional[dt.datetime] = None
    limit: Optional[int] = 50


class MarketDataPointResponse(BaseModel):
    """Punto de datos de mercado para respuesta."""
    timestamp: dt.datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    period: str
    month_sin: Optional[float] = None
    month_cos: Optional[float] = None
    doy_sin: Optional[float] = None
    doy_cos: Optional[float] = None


class MarketDataListResponse(BaseModel):
    """Respuesta con lista de datos de mercado."""
    asset: str
    total_records: int
    data: List[MarketDataPointResponse]
    stats: Optional[dict] = None
