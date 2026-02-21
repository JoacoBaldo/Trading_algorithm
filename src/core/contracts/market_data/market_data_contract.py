from __future__ import annotations
from typing import List, Optional, Union
import datetime as dt
from pydantic import BaseModel


class MarketDataPoint(BaseModel):
    timestamp: dt.datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class MarketDataRequest(BaseModel):
    asset: str
    period: str = "d" 
    datetime: Optional[dt.datetime] = None  
    start_date: Optional[dt.datetime] = None  
    end_date: Optional[dt.datetime] = None  


class MarketDataResponse(BaseModel):
    asset: str
    period: str
    data: List[MarketDataPoint]
