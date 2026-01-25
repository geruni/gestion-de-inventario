"""
Módulo de modelos SQLAlchemy.

Este módulo exporta todos los modelos del sistema organizados por categoría.
"""

from .base import Base

# Catálogos
from .catalogo import (
    Segmento,
    Familia,
    Clase,
    Marca,
    Sucursal,
    Ubicacion,
    Rol,
    Cliente,
    Proveedor,
    FormaPago,
)

# Maestros
from .maestros import (
    Usuario,
    Producto,
    VarianteProducto,
    PrecioProducto,
    ProductoProveedor,
)

# Parque
from .parque import (
    Lote,
    Inventario,
)

# Bitácoras
from .bitacoras import (
    MovimientoInventario,
    Venta,
    DetalleVenta,
    Compra,
    DetalleCompra,
    Combo,
    DetalleCombo,
)

__all__ = [
    # Base
    "Base",
    # Catálogos
    "Segmento",
    "Familia",
    "Clase",
    "Marca",
    "Sucursal",
    "Ubicacion",
    "Rol",
    "Cliente",
    "Proveedor",
    "FormaPago",
    # Maestros
    "Usuario",
    "Producto",
    "VarianteProducto",
    "PrecioProducto",
    "ProductoProveedor",
    # Parque
    "Lote",
    "Inventario",
    # Bitácoras
    "MovimientoInventario",
    "Venta",
    "DetalleVenta",
    "Compra",
    "DetalleCompra",
    "Combo",
    "DetalleCombo",
]
