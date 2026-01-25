"""
Endpoints para gestión de Compras.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from decimal import Decimal

from app.api.deps import get_db, get_current_user
from app.schemas.compra import (
    CompraCreate, CompraUpdate, CompraResponse,
    CompraWithDetails, RecepcionCompra
)
from app.models import Compra, DetalleCompra
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=List[CompraResponse])
async def listar_compras(
    id_proveedor: int = Query(None),
    estado: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Listar compras con filtros"""
    query = db.query(Compra)
    
    if id_proveedor:
        query = query.filter(Compra.id_proveedor == id_proveedor)
    if estado:
        query = query.filter(Compra.estado == estado)
    
    compras = query.order_by(Compra.fecha_compra.desc()).offset(skip).limit(limit).all()
    
    return [CompraResponse.from_orm(c) for c in compras]


@router.get("/{id_compra}", response_model=CompraWithDetails)
async def obtener_compra(
    id_compra: int,
    db: Session = Depends(get_db)
):
    """Obtener compra por ID con detalles"""
    from sqlalchemy.orm import joinedload
    
    compra = db.query(Compra).options(
        joinedload(Compra.detalles),
        joinedload(Compra.proveedor),
        joinedload(Compra.usuario)
    ).filter(Compra.id_compra == id_compra).first()
    
    if not compra:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Compra {id_compra} no encontrada"
        )
    
    return CompraWithDetails.from_orm(compra)


@router.post("/", response_model=CompraResponse, status_code=status.HTTP_201_CREATED)
async def crear_compra(
    compra_data: CompraCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear nueva orden de compra"""
    from datetime import datetime
    
    # Generar folio único
    folio = f"C-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    # Calcular totales
    subtotal = sum(
        d.cantidad * d.precio_unitario
        for d in compra_data.detalles
    )
    
    total = subtotal + compra_data.impuestos
    
    # Crear compra
    db_compra = Compra(
        folio=folio,
        id_proveedor=compra_data.id_proveedor,
        id_usuario=current_user.id_usuario,
        fecha_compra=compra_data.fecha_compra,
        fecha_entrega=compra_data.fecha_entrega,
        estado="PENDIENTE",
        subtotal=subtotal,
        impuestos=compra_data.impuestos,
        total=total,
        observaciones=compra_data.observaciones
    )
    
    db.add(db_compra)
    db.flush()
    
    # Crear detalles
    for detalle in compra_data.detalles:
        subtotal_detalle = detalle.cantidad * detalle.precio_unitario
        
        db_detalle = DetalleCompra(
            id_compra=db_compra.id_compra,
            numero_linea=detalle.numero_linea,
            id_variante=detalle.id_variante,
            cantidad=detalle.cantidad,
            precio_unitario=detalle.precio_unitario,
            subtotal=subtotal_detalle,
            numero_lote=detalle.numero_lote,
            fecha_vencimiento=detalle.fecha_vencimiento
        )
        db.add(db_detalle)
    
    db.commit()
    db.refresh(db_compra)
    
    return CompraResponse.from_orm(db_compra)


@router.put("/{id_compra}", response_model=CompraResponse)
async def actualizar_compra(
    id_compra: int,
    compra_update: CompraUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar estado de compra"""
    db_compra = db.query(Compra).filter(Compra.id_compra == id_compra).first()
    
    if not db_compra:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Compra {id_compra} no encontrada"
        )
    
    update_data = compra_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_compra, field, value)
    
    db.commit()
    db.refresh(db_compra)
    
    return CompraResponse.from_orm(db_compra)


@router.post("/{id_compra}/recibir", response_model=dict)
async def recibir_compra(
    id_compra: int,
    recepcion: RecepcionCompra,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Recibir mercadería de una compra"""
    from app.models.movimiento_inventario import MovimientoInventario
    from app.models.lote import Lote
    
    db_compra = db.query(Compra).filter(Compra.id_compra == id_compra).first()
    
    if not db_compra:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Compra {id_compra} no encontrada"
        )
    
    if db_compra.estado == "RECIBIDO":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta compra ya fue recibida"
        )
    
    # Procesar cada detalle de recepción
    for det_recepcion in recepcion.detalles_recepcion:
        detalle = db.query(DetalleCompra).filter(
            DetalleCompra.id_detalle == det_recepcion['id_detalle']
        ).first()
        
        if not detalle:
            continue
        
        # Crear lote si tiene número de lote
        id_lote = None
        if det_recepcion.get('numero_lote'):
            lote = Lote(
                id_variante=detalle.id_variante,
                numero_lote=det_recepcion['numero_lote'],
                fecha_vencimiento=det_recepcion.get('fecha_vencimiento'),
                cantidad_inicial=det_recepcion['cantidad_recibida'],
                cantidad_actual=det_recepcion['cantidad_recibida']
            )
            db.add(lote)
            db.flush()
            id_lote = lote.id_lote
        
        # Crear movimiento de entrada
        movimiento = MovimientoInventario(
            id_variante=detalle.id_variante,
            id_lote=id_lote,
            tipo_movimiento="ENTRADA",
            concepto_movimiento="COMPRA",
            cantidad=det_recepcion['cantidad_recibida'],
            costo_unitario=detalle.precio_unitario,
            id_ubicacion_destino=recepcion.id_ubicacion,
            id_usuario=current_user.id_usuario,
            id_documento_referencia=id_compra,
            tipo_documento="COMPRA"
        )
        db.add(movimiento)
    
    # Actualizar estado de compra
    db_compra.estado = "RECIBIDO"
    
    db.commit()
    
    return {"message": "Compra recibida correctamente"}
