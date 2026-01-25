"""
Schemas Pydantic para VarianteProducto.

Este módulo contiene los schemas de validación para las operaciones
CRUD de variantes de productos (SKUs).
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime


class VarianteBase(BaseModel):
    """Schema base con campos comunes de Variante"""
    id_producto: int = Field(..., gt=0, description="ID del producto padre")
    sku: str = Field(..., max_length=50, description="SKU único de la variante")
    codigo_barras: Optional[str] = Field(None, max_length=50, description="Código de barras")
    nombre_variante: str = Field(..., max_length=200, min_length=1, description="Nombre de la variante")
    atributos_variante: Optional[Dict[str, Any]] = Field(
        default_factory=dict, 
        description="Atributos específicos: tono, tamaño, presentación, etc."
    )
    stock_minimo: int = Field(0, ge=0, description="Stock mínimo permitido")
    stock_maximo: int = Field(1000, ge=0, description="Stock máximo permitido")
    punto_reorden: Optional[int] = Field(None, ge=0, description="Punto de reorden")
    cantidad_reorden: Optional[int] = Field(None, gt=0, description="Cantidad a ordenar")
    activo: bool = Field(True, description="Indica si la variante está activa")


class VarianteCreate(VarianteBase):
    """Schema para crear una nueva variante"""
    pass


class VarianteUpdate(BaseModel):
    """Schema para actualizar una variante existente"""
    nombre_variante: Optional[str] = Field(None, max_length=200, min_length=1)
    codigo_barras: Optional[str] = Field(None, max_length=50)
    atributos_variante: Optional[Dict[str, Any]] = None
    stock_minimo: Optional[int] = Field(None, ge=0)
    stock_maximo: Optional[int] = Field(None, ge=0)
    punto_reorden: Optional[int] = Field(None, ge=0)
    cantidad_reorden: Optional[int] = Field(None, gt=0)
    activo: Optional[bool] = None


class VarianteResponse(VarianteBase):
    """Schema para respuesta con datos de la variante"""
    id_variante: int
    fecha_creacion: datetime
    
    model_config = ConfigDict(from_attributes=True)


class VarianteWithStock(VarianteResponse):
    """Schema de variante con información de stock"""
    stock_total: int = Field(0, description="Stock total en todas las ubicaciones")
    stock_disponible: int = Field(0, description="Stock disponible")
    stock_reservado: int = Field(0, description="Stock reservado")
    precio_actual: Optional[float] = Field(None, description="Precio de venta actual")
    
    model_config = ConfigDict(from_attributes=True)


class VarianteWithRelations(VarianteResponse):
    """Schema de variante con relaciones cargadas"""
    producto: Optional[Dict[str, Any]] = None
    precio_actual: Optional[Dict[str, Any]] = None
    inventarios: list[Dict[str, Any]] = Field(default_factory=list)
    
    model_config = ConfigDict(from_attributes=True)


class VarianteListResponse(BaseModel):
    """Schema para listado paginado de variantes"""
    items: list[VarianteResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    model_config = ConfigDict(from_attributes=True)
