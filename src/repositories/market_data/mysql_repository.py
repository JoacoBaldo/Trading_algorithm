"""
Implementación del MarketDataRepository usando SQLAlchemy + MySQL.
"""
from __future__ import annotations
from sqlalchemy.orm import Session

from src.entities.market_data.market_data import MarketDataEntity
from src.repositories.market_data.DAO import MarketDataModel
from .repository import MarketDataRepository


class MySQLMarketDataRepository(MarketDataRepository):

    def __init__(self, session: Session):
        self._session = session

    def save(self, entity: MarketDataEntity) -> None:

        # Buscar si ya existe un registro con esta clave
        existing = self._session.query(MarketDataModel).filter(
            MarketDataModel.asset == entity.asset,
            MarketDataModel.period == entity.period,
            MarketDataModel.datetime == entity.datetime,
        ).first()

        # Serializar data (lista de MarketDataPoint) a dict/JSON
        data_dicts = []
        for point in entity.data:
            point_dict = point.model_dump()
            # Convert datetime to ISO string for JSON serialization
            if 'timestamp' in point_dict and point_dict['timestamp']:
                point_dict['timestamp'] = point_dict['timestamp'].isoformat()
            data_dicts.append(point_dict)

        if existing:
            # Actualizar
            existing.data = data_dicts
            existing.month_sin = entity.month_sin
            existing.month_cos = entity.month_cos
            existing.doy_sin = entity.doy_sin
            existing.doy_cos = entity.doy_cos
        else:
            # Insertar
            model = MarketDataModel(
                asset=entity.asset,
                period=entity.period,
                datetime=entity.datetime,
                data=data_dicts,
                month_sin=entity.month_sin,
                month_cos=entity.month_cos,
                doy_sin=entity.doy_sin,
                doy_cos=entity.doy_cos,
            )
            self._session.add(model)

        self._session.commit()
