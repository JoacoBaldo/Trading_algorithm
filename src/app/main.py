"""
Entrypoint principal de la aplicación FastAPI.

Configura:
- Inicialización de BD (crea tablas)
- Registro de routers
- Dependencias de inyección (via src/core/wire.py)
"""
from fastapi import FastAPI, Depends

from src.repositories.database import init_db
from src.app.web.mapping import router
from src.core.wire import Container
from src.core.providers.market_data import MarketDataProvider

# Crear app
app = FastAPI(
    title="MLOps BTC - Market Data API",
    description="API para obtener datos de mercado con transformaciones cíclicas",
    version="0.1.0",
)

# Inicializar BD (crear tablas)
init_db()

# ========== Inyección de dependencias (via wire) ==========
# Registrar dependencias que FastAPI usará con Depends()

def get_market_data_provider() -> MarketDataProvider:
    """Dependency para FastAPI que usa el Container."""
    return Container.get_market_data_provider()

# Registrar en app.dependency_overrides para los handlers
app.dependency_overrides = {
    # Aquí iría el mapeo si hubiera una firma "genérica"
    # Por ahora, cada handler importa directamente get_market_data_provider
}

# ========== Registro de routers ==========
app.include_router(router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    
    # Ejecutar: python -m src.app.main
    # O: uvicorn src.app.main:app --reload
    uvicorn.run(app, host="0.0.0.0", port=8000)
