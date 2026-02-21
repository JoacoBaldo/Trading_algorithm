"""
Guía de uso del Repository con MySQL
=====================================

Para usar el `MySQLMarketDataRepository` que guarda datos en MySQL:

1. VARIABLES DE ENTORNO
   Configura estas variables antes de ejecutar la app (o en un .env):
   
   DB_MYSQL_USER=root
   DB_MYSQL_PASSWORD=tu_password
   DB_MYSQL_HOST=localhost
   DB_MYSQL_PORT=3306
   DB_MYSQL_DATABASE=mlops_btc

2. CREAR LA BASE DE DATOS (una sola vez)

   mysql -u root -p
   > CREATE DATABASE mlops_btc CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   > EXIT;

3. INICIALIZAR LAS TABLAS
   
   Desde la app Python:
   ```python
   from src.repositories.database import init_db
   init_db()  # Crea todas las tablas
   ```

4. USAR EL REPOSITORY EN TU USECASE

   from src.repositories.database import SessionLocal
   from src.repositories.market_data import MySQLMarketDataRepository
   from src.usecases.market_data.usecase import MarketDataUseCase

   # Obtener una sesión
   session = SessionLocal()
   repo = MySQLMarketDataRepository(session)
   
   # Pasar el repo al usecase
   usecase = MarketDataUseCase(provider, repository=repo)
   resp = usecase.execute(request)

5. INYECCIÓN DE DEPENDENCIA EN FASTAPI (RECOMENDADO)

   En `src/entrypoints/rest/market_data.py`:
   
   from fastapi import Depends
   from src.repositories.database import get_db_session
   from src.repositories.market_data import MySQLMarketDataRepository
   
   async def create_market_data(
       request: MarketDataRequest,
       provider: MarketDataProvider = Depends(get_market_data_provider),
       session = Depends(get_db_session),
   ):
       repo = MySQLMarketDataRepository(session)
       usecase = MarketDataUseCase(provider, repository=repo)
       return usecase.execute(request)

INSTALACIÓN DE DEPENDENCIAS
    pip install -r requirements.txt

ESTRUCTURA
   src/
   ├── repositories/
   │   ├── database.py              # Configuración de SQLAlchemy + MySQL
   │   └── market_data/
   │       ├── repository.py        # Contrato (Protocol)
   │       ├── models.py            # Modelo SQLAlchemy
   │       ├── mysql_repository.py  # Implementación con MySQL
   │       └── __init__.py
"""
