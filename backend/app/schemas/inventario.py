"""
Schemas Pydantic para Inventario.

Este módulo contiene los schemas de validación para gestión de inventario.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, date


class InventarioBase(BaseModel):
    """Schema base con campos comunes de Inventario"""
    id_variante: int = Field(..., gt=0, description="ID de la variante")
    id_ubicacion: int = Field(..., gt=0, description="ID de la ubicación")
    cantidad_disponible: int = Field(0, ge=-100, description="Cantidad disponible")
    cantidad_reservada: int = Field(0, ge=0, description="Cantidad reservada")
    cantidad_tester: int = Field(0, ge=0, description="Cantidad para pruebas/muestras")
    requiere_reconteo: bool = Field(False, description="Indica si requiere reconteo")


class InventarioCreate(InventarioBase):
    """Schema para crear registro de inventario"""
    pass


class InventarioUpdate(BaseModel):
    """Schema para actualizar inventario"""
    cantidad_disponible: Optional[int] = Field(None, ge=-100)
    cantidad_reservada: Optional[int] = Field(None, ge=0)
    cantidad_tester: Optional[int] = Field(None, ge=0)
    fecha_ultimo_conteo: Optional[date] = None
    requiere_reconteo: Optional[bool] = None


class InventarioResponse(InventarioBase):
    """Schema para respuesta con datos del inventario"""
    fecha_ultimo_conteo: Optional[date]
    ultima_actualizacion: datetime
    
    model_config = ConfigDict(from_attributes=True)


class InventarioWithDetails(InventarioResponse):
    """Schema de inventario con detalles adicionales"""
    variante: Optional[dict] = None
    ubicacion: Optional[dict] = None
    producto_nombre: Optional[str] = None
    sku: Optional[str] = None
    ubicacion_nombre: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class StockPorVariante(BaseModel):
    """Schema para consulta de stock por variante"""
    id_variante: int
    sku: str
    nombre_variante: str
    stock_total: int = Field(..., description="Stock total en todas las ubicaciones")
    stock_disponible: int
    stock_reservado: int
    stock_tester: int
    ubicaciones: list[InventarioResponse] = Field(default_factory=list)
    
    model_config = ConfigDict(from_attributes=True)


class AjusteInventario(BaseModel):
    """Schema para ajustes de inventario"""
    id_variante: int = Field(..., gt=0)
    id_ubicacion: int = Field(..., gt=0)
    cantidad_ajuste: int = Field(..., description="Cantidad a ajustar (positiva o negativa)")
    motivo: str = Field(..., min_length=1, max_length=500, description="Motivo del ajuste")
    id_usuario: int = Field(..., gt=0)


class TransferenciaInventario(BaseModel):
    """Schema para transferencia entre ubicaciones"""
    id_variante: int = Field(..., gt=0)
    id_ubicacion_origen: int = Field(..., gt=0)
    id_ubicacion_destino: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0, description="Cantidad a transferir")
    motivo: Optional[str] = Field(None, max_length=500)
    id_usuario: int = Field(..., gt=0)


class AlertaStock(BaseModel):
    """Schema para alertas de stock bajo"""
    id_variante: int
    sku: str
    nombre_variante: str
    producto_nombre: str
    stock_actual: int
    stock_minimo: int
    punto_reorden: Optional[int]
    estado: str = Field(..., description="BAJO, MUY_BAJO, AGOTADO")
    
    model_config = ConfigDict(from_attributes=True)


class InventarioListResponse(BaseModel):
    """Schema para listado de inventario"""
    items: list[InventarioWithDetails]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    model_config = ConfigDict(from_attributes=True)
