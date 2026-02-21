"""
Configuración de la base de datos MySQL usando SQLAlchemy.

Proporciona la sesión y el engine para conectar a MySQL.
Usa configuración centralizada en config/settings.py
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from config.settings import settings

# Modelo base para todos los ORM models
Base = declarative_base()


def get_database_url() -> str:
    """Construye la URL de conexión a SQLite para desarrollo."""
    return "sqlite:///./mlops_btc.db"


# Instancia global del engine
_engine = create_engine(
    get_database_url(),
    echo=False,  # Cambiar a True para ver los SQL queries
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


def init_db():
    """Crea todas las tablas en la BD (corre los migrations de esquema)."""
    Base.metadata.create_all(bind=_engine)


def get_db_session():
    """Dependency para obtener una sesión de BD en FastAPI."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
