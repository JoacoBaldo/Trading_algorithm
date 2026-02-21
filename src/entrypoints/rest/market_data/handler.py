from fastapi import Depends, HTTPException

from src.core.contracts.market_data import MarketDataRequest, MarketDataResponse
from src.core.providers.market_data import MarketDataProvider
from src.core.wire import Container


def get_market_data_provider() -> MarketDataProvider:
    """Dependency para FastAPI — usa el Container centralizado."""
    return Container.get_market_data_provider()


async def create_market_data(
    request: MarketDataRequest,
    provider: MarketDataProvider = Depends(get_market_data_provider),
) -> MarketDataResponse:
    
    # Validate request: either datetime OR (start_date) must be provided
    if not request.datetime and not request.start_date:
        raise HTTPException(
            status_code=400, 
            detail="Either 'datetime' or 'start_date' must be provided"
        )

    usecase = Container.get_market_data_usecase(provider=provider)

    try:
        resp = usecase.execute(request)
        return resp
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="MarketDataProvider not implemented")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
