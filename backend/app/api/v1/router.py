"""
Router principal de la API v1.

Este módulo incluye todos los routers de endpoints de la API.
"""

from fastapi import APIRouter

from app.api.v1 import auth, usuarios, productos, variantes, inventario, ventas, compras


# Router principal de v1
api_router = APIRouter()

# Autenticación
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Autenticación"]
)

# Usuarios (CRUD - solo admin)
api_router.include_router(
    usuarios.router,
    prefix="/usuarios",
    tags=["Usuarios"]
)

# Incluir routers de cada módulo
api_router.include_router(
    productos.router,
    prefix="/productos",
    tags=["Productos"]
)

api_router.include_router(
    variantes.router,
    prefix="/variantes",
    tags=["Variantes"]
)

api_router.include_router(
    inventario.router,
    prefix="/inventario",
    tags=["Inventario"]
)

api_router.include_router(
    ventas.router,
    prefix="/ventas",
    tags=["Ventas"]
)

api_router.include_router(
    compras.router,
    prefix="/compras",
    tags=["Compras"]
)
