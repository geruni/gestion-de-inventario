"""
Endpoints para gestión de Inventario.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.api.deps import get_db, get_current_user
from app.schemas.inventario import (
    InventarioResponse, InventarioWithDetails,
    AjusteInventario, TransferenciaInventario,
    AlertaStock, StockPorVariante
)
from app.models import Inventario, MovimientoInventario
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=List[InventarioWithDetails])
async def listar_inventario(
    id_ubicacion: int = Query(None, description="Filtrar por ubicación"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Listar inventario por ubicación"""
    query = db.query(Inventario)
    
    if id_ubicacion:
        query = query.filter(Inventario.id_ubicacion == id_ubicacion)
    
    inventarios = query.offset(skip).limit(limit).all()
    
    return [InventarioWithDetails.from_orm(i) for i in inventarios]


@router.get("/variante/{id_variante}", response_model=StockPorVariante)
async def obtener_stock_variante(
    id_variante: int,
    db: Session = Depends(get_db)
):
    """Obtener stock de una variante en todas las ubicaciones"""
    from sqlalchemy import func
    from app.models.variante_producto import VarianteProducto
    
    variante = db.query(VarianteProducto).filter(
        VarianteProducto.id_variante == id_variante
    ).first()
    
    if not variante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Variante {id_variante} no encontrada"
        )
    
    # Obtener inventario por ubicación
    inventarios = db.query(Inventario).filter(
        Inventario.id_variante == id_variante
    ).all()
    
    # Calcular totales
    totales = db.query(
        func.sum(Inventario.cantidad_disponible).label('disponible'),
        func.sum(Inventario.cantidad_reservada).label('reservada'),
        func.sum(Inventario.cantidad_tester).label('tester')
    ).filter(Inventario.id_variante == id_variante).first()
    
    return StockPorVariante(
        id_variante=id_variante,
        sku=variante.sku,
        nombre_variante=variante.nombre_variante,
        stock_total=totales.disponible or 0,
        stock_disponible=totales.disponible or 0,
        stock_reservado=totales.reservada or 0,
        stock_tester=totales.tester or 0,
        ubicaciones=[InventarioResponse.from_orm(i) for i in inventarios]
    )


@router.post("/ajuste", response_model=dict, status_code=status.HTTP_201_CREATED)
async def ajustar_inventario(
    ajuste: AjusteInventario,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Realizar ajuste de inventario (positivo o negativo)"""
    # Crear movimiento de inventario
    tipo = "ENTRADA" if ajuste.cantidad_ajuste > 0 else "SALIDA"
    concepto = "AJUSTE_POSITIVO" if ajuste.cantidad_ajuste > 0 else "AJUSTE_NEGATIVO"
    
    movimiento = MovimientoInventario(
        id_variante=ajuste.id_variante,
        tipo_movimiento=tipo,
        concepto_movimiento=concepto,
        cantidad=abs(ajuste.cantidad_ajuste),
        id_ubicacion_destino=ajuste.id_ubicacion if tipo == "ENTRADA" else None,
        id_ubicacion_origen=ajuste.id_ubicacion if tipo == "SALIDA" else None,
        id_usuario=current_user.id_usuario,
        motivo=ajuste.motivo
    )
    
    db.add(movimiento)
    db.commit()
    
    return {"message": "Ajuste registrado correctamente", "id_movimiento": movimiento.id_movimiento}


@router.post("/transferencia", response_model=dict, status_code=status.HTTP_201_CREATED)
async def transferir_inventario(
    transferencia: TransferenciaInventario,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Transferir inventario entre ubicaciones"""
    if transferencia.id_ubicacion_origen == transferencia.id_ubicacion_destino:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Las ubicaciones de origen y destino deben ser diferentes"
        )
    
    # Verificar stock disponible en origen
    inv_origen = db.query(Inventario).filter(
        Inventario.id_variante == transferencia.id_variante,
        Inventario.id_ubicacion == transferencia.id_ubicacion_origen
    ).first()
    
    if not inv_origen or inv_origen.cantidad_disponible < transferencia.cantidad:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock insuficiente en ubicación de origen"
        )
    
    # Crear movimiento de traslado
    movimiento = MovimientoInventario(
        id_variante=transferencia.id_variante,
        tipo_movimiento="TRASLADO",
        concepto_movimiento="TRASLADO",
        cantidad=transferencia.cantidad,
        id_ubicacion_origen=transferencia.id_ubicacion_origen,
        id_ubicacion_destino=transferencia.id_ubicacion_destino,
        id_usuario=current_user.id_usuario,
        motivo=transferencia.motivo
    )
    
    db.add(movimiento)
    db.commit()
    
    return {"message": "Transferencia registrada correctamente", "id_movimiento": movimiento.id_movimiento}


@router.get("/alertas", response_model=List[AlertaStock])
async def obtener_alertas_stock(
    db: Session = Depends(get_db)
):
    """Obtener alertas de stock bajo"""
    from sqlalchemy import func
    from app.models.variante_producto import VarianteProducto
    from app.models.producto import Producto
    
    # Variantes con stock bajo
    query = db.query(
        VarianteProducto,
        func.sum(Inventario.cantidad_disponible).label('stock_total')
    ).join(
        Inventario, Inventario.id_variante == VarianteProducto.id_variante
    ).join(
        Producto, Producto.id_producto == VarianteProducto.id_producto
    ).group_by(
        VarianteProducto.id_variante
    ).having(
        func.sum(Inventario.cantidad_disponible) <= VarianteProducto.stock_minimo
    ).all()
    
    alertas = []
    for variante, stock_total in query:
        if stock_total == 0:
            estado = "AGOTADO"
        elif stock_total <= (variante.stock_minimo * 0.5):
            estado = "MUY_BAJO"
        else:
            estado = "BAJO"
        
        alertas.append(AlertaStock(
            id_variante=variante.id_variante,
            sku=variante.sku,
            nombre_variante=variante.nombre_variante,
            producto_nombre=variante.producto.nombre,
            stock_actual=stock_total,
            stock_minimo=variante.stock_minimo,
            punto_reorden=variante.punto_reorden,
            estado=estado
        ))
    
    return alertas
