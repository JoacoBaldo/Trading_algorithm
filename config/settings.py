"""
Configuración central de la aplicación.

Carga variables de entorno y proporciona settings para:
- Base de datos
- Cache
- Logging
- Autenticación
- etc.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración general de la app."""
    
    # ========== APP ==========
    app_name: str = "MLOps BTC - Market Data API"
    app_version: str = "0.1.0"
    debug: bool = False
    
    # ========== DATABASE ==========
    db_mysql_user: str = "root"
    db_mysql_password: str = "password"
    db_mysql_host: str = "localhost"
    db_mysql_port: int = 3306
    db_mysql_database: str = "mlops_btc"
    
    # ========== LOGGING ==========
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Instancia global de settings
settings = Settings()
