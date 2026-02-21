from fastapi import Depends, HTTPException, Query
import datetime

from src.core.contracts.market_data import MarketDataRequest, MarketDataResponse
from src.core.providers.market_data import MarketDataProvider, YahooFinanceProvider
from src.usecases import MarketDataUseCase


def get_market_data_provider() -> MarketDataProvider:
    """Dependency que usa YahooFinanceProvider con yfinance."""
    return YahooFinanceProvider()


async def get_market_data(
    asset: str = Query(..., description="Ticker symbol, e.g., BTC-USD"),
    period: str = Query("d", description="Data period (e.g., d, 1h, 1m)"),
    datetime_param: datetime.datetime = Query(
        ..., alias="datetime", description="ISO 8601 UTC datetime"
    ),
    provider: MarketDataProvider = Depends(get_market_data_provider),
) -> MarketDataResponse:
    """Handler function for market-data. Router registration is done in
    `src/app/web/mapping.py` so all routers are centralized there.
    """
    req = MarketDataRequest(asset=asset, period=period, datetime=datetime_param)

    usecase = MarketDataUseCase(provider)

    try:
        resp = usecase.execute(req)
        return resp

    except NotImplementedError:
        raise HTTPException(status_code=501, detail="MarketDataProvider not implemented")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
