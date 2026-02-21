"""
Modelo SQLAlchemy para MarketData persistencia en MySQL.
"""
from __future__ import annotations
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from datetime import datetime as dt

from src.repositories.database import Base


class MarketDataModel(Base):
    """Modelo ORM que representa una fila en la tabla `market_data`."""
    
    __tablename__ = "market_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset = Column(String(50), nullable=False, index=True)
    period = Column(String(10), nullable=False)
    datetime = Column(DateTime, nullable=False, index=True)
    
    # Datos OHLCV en JSON (más flexible que columnas separadas)
    data = Column(JSON, nullable=False)
    
    # Atributos cíclicos
    month_sin = Column(Float, nullable=True)
    month_cos = Column(Float, nullable=True)
    doy_sin = Column(Float, nullable=True)
    doy_cos = Column(Float, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=dt.utcnow, nullable=False)
    updated_at = Column(DateTime, default=dt.utcnow, onupdate=dt.utcnow)

    def __repr__(self):
        return f"<MarketData(asset={self.asset}, period={self.period}, datetime={self.datetime})>"
