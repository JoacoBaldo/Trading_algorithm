"""
Handler para el endpoint GET de listado de datos de mercado.
"""
from __future__ import annotations
from typing import Optional
import datetime as dt

from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.core.contracts.market_data.market_data_list_contract import (
    MarketDataListRequest,
    MarketDataListResponse
)
from src.core.wire import Container
from src.repositories.database import get_db_session


def list_market_data(
    asset: str = Query(..., description="Asset symbol (e.g., BTC-USD)"),
    period: Optional[str] = Query(None, description="Period filter (e.g., 1d, 1wk)"),
    start_date: Optional[dt.datetime] = Query(None, description="Start date filter (ISO format)"),
    end_date: Optional[dt.datetime] = Query(None, description="End date filter (ISO format)"),
    limit: Optional[int] = Query(50, description="Maximum number of records to return"),
    session: Session = Depends(get_db_session)
) -> MarketDataListResponse:
    try:
        if not asset or asset.strip() == "":
            raise HTTPException(
                status_code=400, 
                detail="Asset parameter is required"
            )
        
        request = MarketDataListRequest(
            asset=asset.strip(),
            period=period,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        
        usecase = Container.get_market_data_list_usecase(session=session)
        response = usecase.execute(request)
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing market data: {str(e)}"
        )
