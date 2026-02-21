from __future__ import annotations
from typing import Protocol

from src.entities.market_data.market_data import MarketDataEntity


class MarketDataRepository(Protocol):

    def save(self, entity: MarketDataEntity) -> None:
        ...
