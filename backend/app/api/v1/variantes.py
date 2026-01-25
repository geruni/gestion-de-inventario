"""
Endpoints para gestión de Variantes de Productos (SKUs).
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.api.deps import get_db, get_current_user
from app.schemas.variante import (
    VarianteCreate, VarianteUpdate, VarianteResponse,
    VarianteWithStock, VarianteListResponse
)
from app.models import VarianteProducto
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=List[VarianteResponse])
async def listar_variantes(
    id_producto: Optional[int] = Query(None, description="Filtrar por producto"),
    activo: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Listar variantes con filtros opcionales"""
    query = db.query(VarianteProducto)
    
    if id_producto:
        query = query.filter(VarianteProducto.id_producto == id_producto)
    if activo is not None:
        query = query.filter(VarianteProducto.activo == activo)
    
    variantes = query.offset(skip).limit(limit).all()
    
    return [VarianteResponse.from_orm(v) for v in variantes]


@router.get("/{id_variante}", response_model=VarianteWithStock)
async def obtener_variante(
    id_variante: int,
    db: Session = Depends(get_db)
):
    """Obtener variante por ID con información de stock"""
    from sqlalchemy import func
    from app.models.inventario import Inventario
    from app.models.precio_producto import PrecioProducto
    
    variante = db.query(VarianteProducto).filter(
        VarianteProducto.id_variante == id_variante
    ).first()
    
    if not variante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Variante {id_variante} no encontrada"
        )
    
    # Calcular stock total
    stock_info = db.query(
        func.sum(Inventario.cantidad_disponible).label('total'),
        func.sum(Inventario.cantidad_reservada).label('reservada')
    ).filter(Inventario.id_variante == id_variante).first()
    
    # Obtener precio actual
    precio_actual = db.query(PrecioProducto).filter(
        PrecioProducto.id_variante == id_variante,
        PrecioProducto.vigente_hasta == None
    ).first()
    
    # Construir respuesta
    response_data = VarianteResponse.from_orm(variante).model_dump()
    response_data.update({
        'stock_total': stock_info.total or 0,
        'stock_disponible': stock_info.total or 0,
        'stock_reservado': stock_info.reservada or 0,
        'precio_actual': float(precio_actual.precio_venta) if precio_actual else None
    })
    
    return VarianteWithStock(**response_data)


@router.post("/", response_model=VarianteResponse, status_code=status.HTTP_201_CREATED)
async def crear_variante(
    variante: VarianteCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear nueva variante"""
    # Verificar que el SKU no exista
    existing = db.query(VarianteProducto).filter(
        VarianteProducto.sku == variante.sku
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe una variante con SKU: {variante.sku}"
        )
    
    db_variante = VarianteProducto(**variante.model_dump())
    db.add(db_variante)
    db.commit()
    db.refresh(db_variante)
    
    return VarianteResponse.from_orm(db_variante)


@router.put("/{id_variante}", response_model=VarianteResponse)
async def actualizar_variante(
    id_variante: int,
    variante: VarianteUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar variante"""
    db_variante = db.query(VarianteProducto).filter(
        VarianteProducto.id_variante == id_variante
    ).first()
    
    if not db_variante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Variante {id_variante} no encontrada"
        )
    
    update_data = variante.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_variante, field, value)
    
    db.commit()
    db.refresh(db_variante)
    
    return VarianteResponse.from_orm(db_variante)


@router.delete("/{id_variante}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_variante(
    id_variante: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Soft delete de variante"""
    db_variante = db.query(VarianteProducto).filter(
        VarianteProducto.id_variante == id_variante
    ).first()
    
    if not db_variante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Variante {id_variante} no encontrada"
        )
    
    db_variante.activo = False
    db.commit()
    
    return None
