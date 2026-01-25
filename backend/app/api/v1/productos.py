"""
Endpoints para gestión de Productos.

Este módulo contiene todos los endpoints relacionados con productos.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.api.deps import get_db, get_current_user
from app.schemas.producto import (
    ProductoCreate, ProductoUpdate, ProductoResponse,
    ProductoListResponse, ProductoWithRelations
)
from app.services.producto_service import ProductoService
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=ProductoListResponse)
async def listar_productos(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    activo: Optional[bool] = Query(None, description="Filtrar por estado activo"),
    db: Session = Depends(get_db)
):
    """
    Listar productos con paginación.
    
    - **skip**: Número de registros a omitir (para paginación)
    - **limit**: Cantidad máxima de registros a retornar
    - **activo**: Filtrar por productos activos (true) o inactivos (false)
    
    Returns:
        Lista paginada de productos
    """
    productos = ProductoService.get_all(db, skip=skip, limit=limit, activo=activo)
    
    # Contar total (para paginación)
    from app.models import Producto
    query = db.query(Producto)
    if activo is not None:
        query = query.filter(Producto.activo == activo)
    total = query.count()
    
    return ProductoListResponse(
        items=[ProductoResponse.from_orm(p) for p in productos],
        total=total,
        page=skip // limit + 1 if limit > 0 else 1,
        page_size=limit,
        total_pages=(total + limit - 1) // limit if limit > 0 else 0
    )


@router.get("/search", response_model=List[ProductoResponse])
async def buscar_productos(
    q: str = Query(..., min_length=1, description="Término de búsqueda"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Buscar productos por nombre o código.
    
    - **q**: Término de búsqueda (busca en nombre y código)
    - **skip**: Paginación
    - **limit**: Límite de resultados
    
    Returns:
        Lista de productos que coinciden con la búsqueda
    """
    productos = ProductoService.search(db, query=q, skip=skip, limit=limit)
    
    return [ProductoResponse.from_orm(p) for p in productos]


@router.get("/{id_producto}", response_model=ProductoWithRelations)
async def obtener_producto(
    id_producto: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un producto específico por ID.
    
    Incluye información de:
    - Clase (clasificación)
    - Marca
    - Variantes del producto
    
    Args:
        id_producto: ID del producto a obtener
        
    Returns:
        Producto con todas sus relaciones
        
    Raises:
        HTTP 404: Si el producto no existe
    """
    producto = ProductoService.get_by_id(db, id_producto)
    
    if not producto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {id_producto} no encontrado"
        )
    
    return ProductoWithRelations.from_orm(producto)


@router.post("/", response_model=ProductoResponse, status_code=status.HTTP_201_CREATED)
async def crear_producto(
    producto: ProductoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Crear un nuevo producto.
    
    Requiere autenticación.
    
    Args:
        producto: Datos del producto a crear
        
    Returns:
        Producto creado
        
    Raises:
        HTTP 400: Si el código del producto ya existe
        HTTP 401: Si no está autenticado
    """
    # Asegurar que el usuario autenticado es quien crea
    producto.id_usuario_creacion = current_user.id_usuario
    
    nuevo_producto = ProductoService.create(db, producto)
    
    return ProductoResponse.from_orm(nuevo_producto)


@router.put("/{id_producto}", response_model=ProductoResponse)
async def actualizar_producto(
    id_producto: int,
    producto: ProductoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualizar un producto existente.
    
    Requiere autenticación.
    Solo se actualizan los campos proporcionados (PATCH semántico).
    
    Args:
        id_producto: ID del producto a actualizar
        producto: Datos a actualizar
        
    Returns:
        Producto actualizado
        
    Raises:
        HTTP 404: Si el producto no existe
        HTTP 401: Si no está autenticado
    """
    # Agregar el usuario que modifica
    producto.id_usuario_modificacion = current_user.id_usuario
    
    producto_actualizado = ProductoService.update(db, id_producto, producto)
    
    return ProductoResponse.from_orm(producto_actualizado)


@router.delete("/{id_producto}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_producto(
    id_producto: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Eliminar (desactivar) un producto.
    
    Realiza un soft delete, marcando el producto como inactivo.
    El producto no se elimina físicamente de la base de datos.
    
    Requiere autenticación.
    
    Args:
        id_producto: ID del producto a eliminar
        
    Returns:
        No content (204)
        
    Raises:
        HTTP 404: Si el producto no existe
        HTTP 401: Si no está autenticado
    """
    ProductoService.delete(db, id_producto, current_user.id_usuario)
    
    return None


@router.patch("/{id_producto}/activate", response_model=ProductoResponse)
async def activar_producto(
    id_producto: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Reactivar un producto previamente desactivado.
    
    Args:
        id_producto: ID del producto a activar
        
    Returns:
        Producto reactivado
    """
    from app.schemas.producto import ProductoUpdate
    
    update_data = ProductoUpdate(
        activo=True,
        id_usuario_modificacion=current_user.id_usuario
    )
    
    producto_activado = ProductoService.update(db, id_producto, update_data)
    
    return ProductoResponse.from_orm(producto_activado)
