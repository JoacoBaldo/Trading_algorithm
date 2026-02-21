"""
Entidad de dominio para Market Data.
"""
from __future__ import annotations
from typing import List
import datetime
from pydantic import BaseModel

from src.core.contracts.market_data import MarketDataPoint


class MarketDataEntity(BaseModel):
    asset: str
    period: str
    datetime: datetime.datetime
    data: List[MarketDataPoint]

    # atributos cíclicos
    month_sin: float | None = None
    month_cos: float | None = None
    doy_sin: float | None = None
    doy_cos: float | None = None

