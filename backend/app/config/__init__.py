"""
Módulo de configuración de la aplicación.

Exporta las configuraciones principales de la aplicación.
"""

from app.config.settings import settings, get_settings
from app.config.database import (
    engine,
    SessionLocal,
    Base,
    get_db,
    create_tables,
    drop_tables
)

__all__ = [
    # Settings
    "settings",
    "get_settings",
    # Database
    "engine",
    "SessionLocal",
    "Base",
    "get_db",
    "create_tables",
    "drop_tables",
]
