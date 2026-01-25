"""
Configuración de la base de datos PostgreSQL.

Este módulo configura SQLAlchemy para conectarse a PostgreSQL y
provee las funciones necesarias para dependency injection.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.config.settings import settings
from app.models.base import Base


# Crear el engine de SQLAlchemy
# pool_pre_ping=True verifica las conexiones antes de usarlas
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG,  # Mostrar SQL queries en modo debug
)

# Crear SessionLocal para las sesiones de base de datos
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Dependency para obtener la sesión de base de datos
def get_db() -> Generator[Session, None, None]:
    """
    Dependency que provee una sesión de base de datos.
    
    La sesión se cierra automáticamente al finalizar la request.
    
    Yields:
        Session: Sesión de SQLAlchemy
        
    Example:
        ```python
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            items = db.query(Item).all()
            return items
        ```
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Función para crear todas las tablas
def create_tables():
    """
    Crear todas las tablas en la base de datos.
    
    Esta función debe llamarse una sola vez al inicializar la aplicación.
    En producción se debe usar Alembic para las migraciones.
    """
    Base.metadata.create_all(bind=engine)


# Función para eliminar todas las tablas (solo para testing)
def drop_tables():
    """
    Eliminar todas las tablas de la base de datos.
    
    ⚠️ CUIDADO: Solo usar en ambiente de testing.
    """
    Base.metadata.drop_all(bind=engine)
