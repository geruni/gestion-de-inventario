"""
Punto de entrada principal de la aplicación FastAPI.

Este módulo inicializa la aplicación FastAPI con todas sus configuraciones,
middleware, routers y eventos.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.config.settings import settings
from app.config.database import create_tables

# Importar routers (cuando estén implementados)
# from app.api.v1.router import api_router

# Configurar logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Eventos de ciclo de vida de la aplicación
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestión del ciclo de vida de la aplicación.
    
    Ejecuta código al inicio y al final de la aplicación.
    """
    # Startup
    logger.info("🚀 Iniciando aplicación...")
    logger.info(f"📦 Proyecto: {settings.PROJECT_NAME}")
    logger.info(f"🔧 Versión: {settings.API_VERSION}")
    logger.info(f"🌐 Entorno: {'Desarrollo' if settings.DEBUG else 'Producción'}")
    
    # Opcional: Crear tablas (en producción usar Alembic)
    # create_tables()
    
    yield
    
    # Shutdown
    logger.info("🛑 Deteniendo aplicación...")


# Crear instancia de FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION,
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    lifespan=lifespan,
)


# ============================================================================
# MIDDLEWARE - CORS
# ============================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],  # Permitir todos los métodos (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Permitir todos los headers
)


# ============================================================================
# ROUTERS
# ============================================================================

# Router principal v1
from app.api.v1.router import api_router

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX
)


# ============================================================================
# ENDPOINTS BÁSICOS
# ============================================================================

@app.get("/", tags=["Sistema"])
async def root():
    """
    Endpoint raíz de la API.
    
    Retorna información básica de la API.
    """
    return {
        "message": "Bienvenido al Sistema de Inventario API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "status": "online"
    }


@app.get("/health", tags=["Sistema"])
async def health_check():
    """
    Endpoint de health check.
    
    Verifica que la API esté funcionando correctamente.
    """
    return {
        "status": "healthy",
        "version": settings.API_VERSION,
        "environment": "development" if settings.DEBUG else "production"
    }


@app.get(f"{settings.API_V1_PREFIX}/status", tags=["Sistema"])
async def api_status():
    """
    Estado de la API v1.
    
    Retorna información detallada del estado de la API.
    """
    return {
        "api_version": settings.API_VERSION,
        "project_name": settings.PROJECT_NAME,
        "status": "operational",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "openapi": f"{settings.API_V1_PREFIX}/openapi.json"
        }
    }


# ============================================================================
# MANEJADORES DE EXCEPCIONES
# ============================================================================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Manejador para errores 404."""
    # Si es un HTTPException de FastAPI, preservar el detail
    if hasattr(exc, 'detail'):
        return JSONResponse(
            status_code=404,
            content={"detail": exc.detail}
        )
    # Para otros errores 404 (rutas no encontradas)
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "El recurso solicitado no existe",
            "path": str(request.url)
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Manejador para errores 500."""
    logger.error(f"Error interno: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "Ha ocurrido un error interno en el servidor"
        }
    )


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.SERVER_HOST,
        port=settings.SERVER_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
