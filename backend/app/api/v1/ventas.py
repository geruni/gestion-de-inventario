"""
Endpoints para gestión de Ventas (POS).
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date
from decimal import Decimal

from app.api.deps import get_db, get_current_user
from app.schemas.venta import (
    VentaCreate, VentaUpdate, VentaResponse,
    VentaWithDetails, VentaQuickPOS
)
from app.models import Venta, DetalleVenta
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=List[VentaResponse])
async def listar_ventas(
    fecha_desde: date = Query(None),
    fecha_hasta: date = Query(None),
    estado: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Listar ventas con filtros"""
    query = db.query(Venta)
    
    if fecha_desde:
        query = query.filter(Venta.fecha_venta >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Venta.fecha_venta <= fecha_hasta)
    if estado:
        query = query.filter(Venta.estado == estado)
    
    ventas = query.order_by(Venta.fecha_venta.desc()).offset(skip).limit(limit).all()
    
    return [VentaResponse.from_orm(v) for v in ventas]


@router.get("/{id_venta}", response_model=VentaWithDetails)
async def obtener_venta(
    id_venta: int,
    db: Session = Depends(get_db)
):
    """Obtener venta por ID con detalles"""
    from sqlalchemy.orm import joinedload
    
    venta = db.query(Venta).options(
        joinedload(Venta.detalles),
        joinedload(Venta.cliente),
        joinedload(Venta.usuario)
    ).filter(Venta.id_venta == id_venta).first()
    
    if not venta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Venta {id_venta} no encontrada"
        )
    
    return VentaWithDetails.from_orm(venta)


@router.post("/", response_model=VentaResponse, status_code=status.HTTP_201_CREATED)
async def crear_venta(
   venta_data: VentaCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Crear nueva venta"""
    # Generar folio único
    from datetime import datetime
    folio = f"V-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    # Calcular totales
    subtotal = sum(
        d.cantidad * d.precio_unitario - d.descuento
        for d in venta_data.detalles
    )
    
    total = subtotal + venta_data.impuestos - venta_data.descuento
    
    # Crear venta
    db_venta = Venta(
        folio=folio,
        tipo_comprobante=venta_data.tipo_comprobante,
        id_cliente=venta_data.id_cliente,
        id_usuario=current_user.id_usuario,
        subtotal=subtotal,
        descuento=venta_data.descuento,
        impuestos=venta_data.impuestos,
        total=total,
        id_forma_pago=venta_data.id_forma_pago,
        estado="PENDIENTE",
        observaciones=venta_data.observaciones
    )
    
    db.add(db_venta)
    db.flush()  # Para obtener el ID
    
    # Crear detalles
    for detalle in venta_data.detalles:
        subtotal_detalle = detalle.cantidad * detalle.precio_unitario - detalle.descuento
        
        db_detalle = DetalleVenta(
            id_venta=db_venta.id_venta,
            numero_linea=detalle.numero_linea,
            id_variante=detalle.id_variante,
            cantidad=detalle.cantidad,
            precio_unitario=detalle.precio_unitario,
            descuento=detalle.descuento,
            subtotal=subtotal_detalle,
            es_combo=detalle.es_combo,
            id_combo=detalle.id_combo
        )
        db.add(db_detalle)
    
    db.commit()
    db.refresh(db_venta)
    
    return VentaResponse.from_orm(db_venta)


@router.post("/quick", response_model=VentaResponse, status_code=status.HTTP_201_CREATED)
async def venta_rapida_pos(
    venta_pos: VentaQuickPOS,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Venta rápida para POS (simplificada)"""
    # Generar folio
    folio = f"V-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    # Calcular totales
    subtotal = Decimal('0.00')
    for idx, item in enumerate(venta_pos.items):
        subtotal += Decimal(str(item['cantidad'])) * Decimal(str(item['precio']))
    
    total = subtotal - venta_pos.descuento_global
    
    # Crear venta
    db_venta = Venta(
        folio=folio,
        tipo_comprobante="TICKET",
        id_cliente=venta_pos.id_cliente,
        id_usuario=current_user.id_usuario,
        subtotal=subtotal,
        descuento=venta_pos.descuento_global,
        impuestos=Decimal('0.00'),
        total=total,
        id_forma_pago=venta_pos.id_forma_pago,
        estado="PAGADO"
    )
    
    db.add(db_venta)
    db.flush()
    
    # Crear detalles
    for idx, item in enumerate(venta_pos.items, start=1):
        subtotal_item = Decimal(str(item['cantidad'])) * Decimal(str(item['precio']))
        
        db_detalle = DetalleVenta(
            id_venta=db_venta.id_venta,
            numero_linea=idx,
            id_variante=item['id_variante'],
            cantidad=item['cantidad'],
            precio_unitario=Decimal(str(item['precio'])),
            descuento=Decimal('0.00'),
            subtotal=subtotal_item
        )
        db.add(db_detalle)
    
    db.commit()
    db.refresh(db_venta)
    
    return VentaResponse.from_orm(db_venta)


@router.put("/{id_venta}", response_model=VentaResponse)
async def actualizar_venta(
    id_venta: int,
    venta_update: VentaUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Actualizar venta (principalmente estado)"""
    db_venta = db.query(Venta).filter(Venta.id_venta == id_venta).first()
    
    if not db_venta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Venta {id_venta} no encontrada"
        )
    
    update_data = venta_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_venta, field, value)
    
    db.commit()
    db.refresh(db_venta)
    
    return VentaResponse.from_orm(db_venta)
