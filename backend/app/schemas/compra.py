"""
Schemas Pydantic para Compra.

Este módulo contiene los schemas de validación para el proceso de compras.
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


class DetalleCompraBase(BaseModel):
    """Schema base para detalle de compra"""
    id_variante: int = Field(..., gt=0, description="ID de la variante a comprar")
    cantidad: int = Field(..., gt=0, description="Cantidad a comprar")
    precio_unitario: Decimal = Field(..., gt=0, decimal_places=2, description="Precio de compra unitario")
    numero_lote: Optional[str] = Field(None, max_length=50, description="Número de lote")
    fecha_vencimiento: Optional[date] = Field(None, description="Fecha de vencimiento del lote")


class DetalleCompraCreate(DetalleCompraBase):
    """Schema para crear detalle de compra"""
    numero_linea: int = Field(..., gt=0, description="Número de línea en la compra")


class DetalleCompraResponse(DetalleCompraBase):
    """Schema para respuesta de detalle de compra"""
    id_detalle: int
    id_compra: int
    numero_linea: int
    subtotal: Decimal
    id_lote: Optional[int]
    id_movimiento: Optional[int]
    
    model_config = ConfigDict(from_attributes=True)


class DetalleCompraWithProduct(DetalleCompraResponse):
    """Schema de detalle con información del producto"""
    sku: Optional[str] = None
    nombre_variante: Optional[str] = None
    producto_nombre: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class CompraBase(BaseModel):
    """Schema base con campos comunes de Compra"""
    id_proveedor: int = Field(..., gt=0, description="ID del proveedor")
    fecha_compra: date = Field(..., description="Fecha de la compra")
    fecha_entrega: Optional[date] = Field(None, description="Fecha estimada de entrega")
    impuestos: Decimal = Field(Decimal('0.00'), ge=0, decimal_places=2, description="Impuestos (IGV)")
    observaciones: Optional[str] = Field(None, max_length=500)


class CompraCreate(CompraBase):
    """Schema para crear una nueva compra"""
    id_usuario: int = Field(..., gt=0, description="ID del usuario que registra")
    detalles: List[DetalleCompraCreate] = Field(..., min_length=1, description="Líneas de detalle de la compra")


class CompraUpdate(BaseModel):
    """Schema para actualizar una compra"""
    estado: Optional[str] = Field(None, description="PENDIENTE, EN_TRANSITO, RECIBIDO, CANCELADO")
    fecha_entrega: Optional[date] = None
    observaciones: Optional[str] = Field(None, max_length=500)
    
    @field_validator('estado')
    @classmethod
    def validate_estado(cls, v):
        if v is not None:
            allowed = ['PENDIENTE', 'EN_TRANSITO', 'RECIBIDO', 'CANCELADO']
            if v not in allowed:
                raise ValueError(f'estado debe ser uno de: {", ".join(allowed)}')
        return v


class CompraResponse(CompraBase):
    """Schema para respuesta con datos de la compra"""
    id_compra: int
    folio: str
    estado: str
    subtotal: Decimal
    total: Decimal
    id_usuario: int
    fecha_registro: datetime
    fecha_creacion: datetime
    
    model_config = ConfigDict(from_attributes=True)


class CompraWithDetails(CompraResponse):
    """Schema de compra con detalles y relaciones"""
    detalles: List[DetalleCompraWithProduct] = Field(default_factory=list)
    proveedor: Optional[dict] = None
    usuario: Optional[dict] = None
    
    model_config = ConfigDict(from_attributes=True)


class CompraListResponse(BaseModel):
    """Schema para listado paginado de compras"""
    items: List[CompraResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    total_monto: Decimal = Field(..., description="Suma total de compras")
    
    model_config = ConfigDict(from_attributes=True)


class RecepcionCompra(BaseModel):
    """Schema para recepción de compra"""
    id_compra: int = Field(..., gt=0)
    id_usuario: int = Field(..., gt=0)
    fecha_recepcion: datetime = Field(default_factory=datetime.now)
    id_ubicacion: int = Field(..., gt=0, description="Ubicación donde se recibe")
    observaciones: Optional[str] = None
    
    # Información de lotes para cada detalle
    detalles_recepcion: List[dict] = Field(
        ..., 
        description="[{id_detalle, cantidad_recibida, numero_lote, fecha_vencimiento}]"
    )


class OrdenCompra(BaseModel):
    """Schema para generar orden de compra"""
    id_proveedor: int = Field(..., gt=0)
    fecha_entrega_estimada: date
    items: List[dict] = Field(
        ..., 
        min_length=1,
        description="[{id_variante, cantidad, precio_unitario}]"
    )
    id_usuario: int = Field(..., gt=0)
    observaciones: Optional[str] = None


class ComprasPorProveedor(BaseModel):
    """Schema para reporte de compras por proveedor"""
    id_proveedor: int
    razon_social: str
    total_compras: int
    monto_total: Decimal
    ultima_compra: Optional[datetime]
    estado_cuenta: str = Field(..., description="AL_DIA, PENDIENTE, VENCIDO")
    
    model_config = ConfigDict(from_attributes=True)
