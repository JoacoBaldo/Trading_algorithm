"""
Modelo SQLAlchemy dinámico para MarketData persistencia en SQLite.
Crea tablas específicas por cada activo.
"""
from __future__ import annotations
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text
from datetime import datetime as dt
from sqlalchemy.ext.declarative import declarative_base

from src.repositories.database import Base


def create_asset_model(asset_name: str):
    """
    Crea dinámicamente un modelo SQLAlchemy para un activo específico.
    
    Args:
        asset_name: Nombre del activo (ej: 'BTC-USD', 'ETH-USD')
    
    Returns:
        Clase SQLAlchemy model para el activo
    """
    
    # Limpiar el nombre del activo para que sea válido como nombre de tabla
    table_name = f"asset_{asset_name.replace('-', '_').replace('.', '_')}"
    
    class DynamicAssetModel(Base):
        """
        Modelo ORM dinámico para datos de un activo específico.
        """
        __tablename__ = table_name
        
        id = Column(Integer, primary_key=True, autoincrement=True)
        timestamp = Column(DateTime, nullable=False, index=True)
        open = Column(Float, nullable=False)
        high = Column(Float, nullable=False)
        low = Column(Float, nullable=False)
        close = Column(Float, nullable=False)
        volume = Column(Integer, nullable=False)
        period = Column(String(10), nullable=False)
        
        # Atributos cíclicos
        month_sin = Column(Float, nullable=True)
        month_cos = Column(Float, nullable=True)
        doy_sin = Column(Float, nullable=True)
        doy_cos = Column(Float, nullable=True)
        
        # Metadata
        created_at = Column(DateTime, default=dt.utcnow, nullable=False)
        updated_at = Column(DateTime, default=dt.utcnow, onupdate=dt.utcnow)
        
        # Datos adicionales en JSON (opcional)
        extra_data = Column(Text, nullable=True)  # Para datos adicionales si se necesitan
        
        def __repr__(self):
            return f"<{asset_name}(timestamp={self.timestamp}, close={self.close})>"
    
    # Establecer el nombre de la clase dinámicamente
    DynamicAssetModel.__name__ = f"{asset_name.replace('-', '_').replace('.', '_')}Model"
    
    return DynamicAssetModel


def get_asset_model(asset_name: str):
    """
    Obtiene el modelo para un activo específico.
    
    Args:
        asset_name: Nombre del activo
    
    Returns:
        Clase SQLAlchemy model para el activo
    """
    return create_asset_model(asset_name)
