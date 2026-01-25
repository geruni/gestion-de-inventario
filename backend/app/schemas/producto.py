"""
Schemas Pydantic para Producto.

Este módulo contiene los schemas de validación para las operaciones
CRUD de productos.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime


class ProductoBase(BaseModel):
    """Schema base con campos comunes de Producto"""
    codigo_producto: str = Field(..., max_length=50, description="Código único del producto")
    nombre: str = Field(..., max_length=200, min_length=1, description="Nombre del producto")
    descripcion: Optional[str] = Field(None, description="Descripción detallada del producto")
    id_clase: int = Field(..., gt=0, description="ID de la clase a la que pertenece")
    id_marca: Optional[int] = Field(None, gt=0, description="ID de la marca")
    registro_sanitario: Optional[str] = Field(None, max_length=100)
    ingredientes: Optional[str] = None
    modo_uso: Optional[str] = None
    requiere_refrigeracion: bool = Field(False, description="Indica si requiere refrigeración")
    es_tester: bool = Field(False, description="Indica si es un producto tester")
    foto_url: Optional[str] = Field(None, max_length=500)
    atributos: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Atributos flexibles en JSON")
    activo: bool = Field(True, description="Indica si el producto está activo")


class ProductoCreate(ProductoBase):
    """Schema para crear un nuevo producto"""
    id_usuario_creacion: int = Field(..., gt=0, description="ID del usuario que crea el producto")


class ProductoUpdate(BaseModel):
    """Schema para actualizar un producto existente"""
    nombre: Optional[str] = Field(None, max_length=200, min_length=1)
    descripcion: Optional[str] = None
    id_clase: Optional[int] = Field(None, gt=0)
    id_marca: Optional[int] = Field(None, gt=0)
    registro_sanitario: Optional[str] = Field(None, max_length=100)
    ingredientes: Optional[str] = None
    modo_uso: Optional[str] = None
    requiere_refrigeracion: Optional[bool] = None
    es_tester: Optional[bool] = None
    foto_url: Optional[str] = Field(None, max_length=500)
    atributos: Optional[Dict[str, Any]] = None
    activo: Optional[bool] = None
    id_usuario_modificacion: int = Field(..., gt=0, description="ID del usuario que modifica")


class ProductoResponse(ProductoBase):
    """Schema para respuesta con datos del producto"""
    id_producto: int
    fecha_creacion: datetime
    fecha_ultima_modificacion: datetime
    id_usuario_creacion: int
    id_usuario_modificacion: int
    
    model_config = ConfigDict(from_attributes=True)


class ProductoListResponse(BaseModel):
    """Schema para listado paginado de productos"""
    items: list[ProductoResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    model_config = ConfigDict(from_attributes=True)


class ProductoWithRelations(ProductoResponse):
    """Schema de producto con relaciones cargadas"""
    clase: Optional[Dict[str, Any]] = None
    marca: Optional[Dict[str, Any]] = None
    variantes: list[Dict[str, Any]] = Field(default_factory=list)
    
    model_config = ConfigDict(from_attributes=True)
