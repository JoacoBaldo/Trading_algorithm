from __future__ import annotations
from typing import Optional

from src.core.contracts.market_data import (
    MarketDataRequest,
    MarketDataResponse,
)
from src.repositories.market_data.repository import MarketDataRepository
from src.repositories.market_data.dynamic_repository import DynamicMarketDataRepository
from src.entities.market_data.market_data import MarketDataEntity
from .tools import cyclic_datetime


class MarketDataUseCase:

    def __init__(self, provider, repository: Optional[MarketDataRepository] = None):
        self._provider = provider
        self._repo = repository

    def execute(self, request: MarketDataRequest) -> MarketDataResponse:
        resp = self._provider.fetch(request)

        # Si tenemos un repository dinámico, guardamos los datos directamente
        if self._repo and isinstance(self._repo, DynamicMarketDataRepository):
            print(f"[DEBUG] Using dynamic repository to save data for {resp.asset}")
            self._repo.save(request, resp)
        elif self._repo:
            # Comportamiento original con entity (para compatibilidad)
            entity_datetime = request.datetime or request.start_date
            if not entity_datetime:
                raise ValueError("Either datetime or start_date must be provided")

            entity = MarketDataEntity(
                asset=resp.asset,
                period=resp.period,
                datetime=entity_datetime,
                data=resp.data,
            )

            cyc = cyclic_datetime(entity_datetime)
            entity.month_sin = cyc["month_sin"]
            entity.month_cos = cyc["month_cos"]
            entity.doy_sin = cyc["doy_sin"]
            entity.doy_cos = cyc["doy_cos"]

            self._repo.save(entity)

        return resp
