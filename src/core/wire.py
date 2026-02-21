"""
Dependency Injection Container (wire.py).

Basado en la arquitectura de robocup (wire.go en Go).
Centraliza la instantiación de todos los servicios, providers, repositories.

Se llama desde src/app/main.py durante la inicialización de la app.
"""
from __future__ import annotations
from typing import Optional

from requests import session
from sqlalchemy.orm import Session

from src.repositories.database import SessionLocal
from src.repositories.market_data import MySQLMarketDataRepository
from src.repositories.market_data.dynamic_repository import DynamicMarketDataRepository
from src.core.providers.market_data import MarketDataProvider, YahooFinanceProvider
from src.usecases import MarketDataUseCase
from src.usecases.market_data.list import MarketDataListUseCase
from src.usecases.ml_training.train import MLTrainingUseCase


class Container:
    """
    Contenedor IoC para inyección de dependencias.
    
    Todos los métodos son estáticos para permitir su uso flexible:
    - Como Depends() en FastAPI
    - Directamente en lógica de negocio
    - En tests (mockeable)
    """

    # ========== DATABASE ==========
    
    @staticmethod
    def get_db_session() -> Session:
        """Proporciona una sesión de BD para operaciones transaccionales."""
        session = SessionLocal()
        return session
    
    # ========== PROVIDERS ==========
    
    @staticmethod
    def get_market_data_provider() -> MarketDataProvider:
        return YahooFinanceProvider()
    
    # ========== REPOSITORIES ==========
    
    @staticmethod
    def get_market_data_repository(session: Optional[Session] = None) -> DynamicMarketDataRepository:
        """Proporciona el repositorio dinámico de market_data.
        
        Args:
            session: Sesión de BD. Si no se proporciona, obtiene una nueva.
        """
        if session is None:
            session = Container.get_db_session()
        return DynamicMarketDataRepository(session)
    
    # ========== USECASES ==========
    
    @staticmethod
    def get_market_data_usecase(
        provider: Optional[MarketDataProvider] = None,
        repository: Optional[DynamicMarketDataRepository] = None,
    ) -> MarketDataUseCase:
        """Proporciona el usecase con sus dependencias inyectadas.
        
        Args:
            provider: MarketDataProvider. Si no se proporciona, usa la del contenedor.
            repository: Repository. Si no se proporciona, crea uno nuevo.
        """
        if provider is None:
            provider = Container.get_market_data_provider()
        if repository is None:
            repository = Container.get_market_data_repository(session)
        return MarketDataUseCase(provider, repository)
    
    @staticmethod
    def get_market_data_list_usecase(
        session: Optional[Session] = None
    ) -> MarketDataListUseCase:
        """Proporciona el usecase de listado con sus dependencias.
        
        Args:
            session: Sesión de BD. Si no se proporciona, obtiene una nueva.
        """
        if session is None:
            session = Container.get_db_session()
        repository = Container.get_market_data_repository(session)
        return MarketDataListUseCase(repository)
    
    @staticmethod
    def get_ml_training_usecase(
        session: Optional[Session] = None
    ) -> MLTrainingUseCase:
        """Proporciona el usecase de ML training con sus dependencias.
        
        Args:
            session: Sesión de BD. Si no se proporciona, obtiene una nueva.
        """
        if session is None:
            session = Container.get_db_session()
        repository = Container.get_market_data_repository(session)
        return MLTrainingUseCase(repository)
