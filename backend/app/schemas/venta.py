"""
Schemas Pydantic para Venta.

Este módulo contiene los schemas de validación para el proceso de ventas (POS).
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class DetalleVentaBase(BaseModel):
    """Schema base para detalle de venta"""
    id_variante: int = Field(..., gt=0, description="ID de la variante a vender")
    cantidad: int = Field(..., gt=0, description="Cantidad a vender")
    precio_unitario: Decimal = Field(..., gt=0, decimal_places=2, description="Precio unitario")
    descuento: Decimal = Field(Decimal('0.00'), ge=0, decimal_places=2, description="Descuento aplicado")
    es_combo: bool = Field(False, description="Indica si es parte de un combo")
    id_combo: Optional[int] = Field(None, gt=0, description="ID del combo si aplica")


class DetalleVentaCreate(DetalleVentaBase):
    """Schema para crear detalle de venta"""
    numero_linea: int = Field(..., gt=0, description="Número de línea en la venta")


class DetalleVentaResponse(DetalleVentaBase):
    """Schema para respuesta de detalle de venta"""
    id_detalle: int
    id_venta: int
    numero_linea: int
    subtotal: Decimal
    id_movimiento: Optional[int]
    
    model_config = ConfigDict(from_attributes=True)


class DetalleVentaWithProduct(DetalleVentaResponse):
    """Schema de detalle con información del producto"""
    sku: Optional[str] = None
    nombre_variante: Optional[str] = None
    producto_nombre: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class VentaBase(BaseModel):
    """Schema base con campos comunes de Venta"""
    tipo_comprobante: str = Field(..., max_length=20, description="BOLETA, FACTURA, TICKET")
    id_cliente: Optional[int] = Field(None, gt=0, description="ID del cliente (opcional)")
    id_forma_pago: int = Field(..., gt=0, description="ID de la forma de pago")
    descuento: Decimal = Field(Decimal('0.00'), ge=0, decimal_places=2, description="Descuento global")
    impuestos: Decimal = Field(Decimal('0.00'), ge=0, decimal_places=2, description="Impuestos (IGV)")
    observaciones: Optional[str] = Field(None, max_length=500)


class VentaCreate(VentaBase):
    """Schema para crear una nueva venta"""
    id_usuario: int = Field(..., gt=0, description="ID del usuario (cajero)")
    detalles: List[DetalleVentaCreate] = Field(..., min_length=1, description="Líneas de detalle de la venta")
    
    @field_validator('tipo_comprobante')
    @classmethod
    def validate_tipo_comprobante(cls, v):
        allowed = ['BOLETA', 'FACTURA', 'TICKET', 'NOTA_VENTA']
        if v not in allowed:
            raise ValueError(f'tipo_comprobante debe ser uno de: {", ".join(allowed)}')
        return v


class VentaUpdate(BaseModel):
    """Schema para actualizar una venta"""
    estado: Optional[str] = Field(None, description="PENDIENTE, PAGADO, ANULADO")
    observaciones: Optional[str] = Field(None, max_length=500)
    
    @field_validator('estado')
    @classmethod
    def validate_estado(cls, v):
        if v is not None:
            allowed = ['PENDIENTE', 'PAGADO', 'ANULADO']
            if v not in allowed:
                raise ValueError(f'estado debe ser uno de: {", ".join(allowed)}')
        return v


class VentaResponse(VentaBase):
    """Schema para respuesta con datos de la venta"""
    id_venta: int
    folio: str
    fecha_venta: datetime
    subtotal: Decimal
    total: Decimal
    estado: str
    id_usuario: int
    fecha_registro: datetime
    
    model_config = ConfigDict(from_attributes=True)


class VentaWithDetails(VentaResponse):
    """Schema de venta con detalles y relaciones"""
    detalles: List[DetalleVentaWithProduct] = Field(default_factory=list)
    cliente: Optional[dict] = None
    usuario: Optional[dict] = None
    forma_pago: Optional[dict] = None
    
    model_config = ConfigDict(from_attributes=True)


class VentaListResponse(BaseModel):
    """Schema para listado paginado de ventas"""
    items: List[VentaResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    total_monto: Decimal = Field(..., description="Suma total de ventas")
    
    model_config = ConfigDict(from_attributes=True)


class CierreVentas(BaseModel):
    """Schema para reporte de cierre de ventas"""
    fecha_inicio: datetime
    fecha_fin: datetime
    total_ventas: int
    monto_total: Decimal
    monto_efectivo: Decimal
    monto_tarjeta: Decimal
    monto_transferencia: Decimal
    ventas_por_estado: dict
    
    model_config = ConfigDict(from_attributes=True)


class VentaQuickPOS(BaseModel):
    """Schema simplificado para venta rápida en POS"""
    items: List[dict] = Field(..., min_length=1, description="[{id_variante, cantidad, precio}]")
    id_forma_pago: int = Field(..., gt=0)
    id_cliente: Optional[int] = None
    descuento_global: Decimal = Field(Decimal('0.00'), ge=0)
    id_usuario: int = Field(..., gt=0)
