"""
Módulo de schemas Pydantic.

Este módulo exporta todos los schemas de validación organizados por entidad.
"""

# Producto
from .producto import (
    ProductoBase,
    ProductoCreate,
    ProductoUpdate,
    ProductoResponse,
    ProductoListResponse,
    ProductoWithRelations,
)

# Variante
from .variante import (
    VarianteBase,
    VarianteCreate,
    VarianteUpdate,
    VarianteResponse,
    VarianteWithStock,
    VarianteWithRelations,
    VarianteListResponse,
)

# Inventario
from .inventario import (
    InventarioBase,
    InventarioCreate,
    InventarioUpdate,
    InventarioResponse,
    InventarioWithDetails,
    StockPorVariante,
    AjusteInventario,
    TransferenciaInventario,
    AlertaStock,
    InventarioListResponse,
)

# Venta
from .venta import (
    DetalleVentaBase,
    DetalleVentaCreate,
    DetalleVentaResponse,
    DetalleVentaWithProduct,
    VentaBase,
    VentaCreate,
    VentaUpdate,
    VentaResponse,
    VentaWithDetails,
    VentaListResponse,
    CierreVentas,
    VentaQuickPOS,
)

# Compra
from .compra import (
    DetalleCompraBase,
    DetalleCompraCreate,
    DetalleCompraResponse,
    DetalleCompraWithProduct,
    CompraBase,
    CompraCreate,
    CompraUpdate,
    CompraResponse,
    CompraWithDetails,
    CompraListResponse,
    RecepcionCompra,
    OrdenCompra,
    ComprasPorProveedor,
)

# Usuario
from .usuario import (
    UsuarioBase,
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioChangePassword,
    UsuarioResponse,
    UsuarioWithRelations,
    UsuarioListResponse,
    LoginRequest,
    LoginResponse,
    TokenResponse,
    TokenData,
    RegisterRequest,
    UsuarioMe,
)

__all__ = [
    # Producto
    "ProductoBase",
    "ProductoCreate",
    "ProductoUpdate",
    "ProductoResponse",
    "ProductoListResponse",
    "ProductoWithRelations",
    # Variante
    "VarianteBase",
    "VarianteCreate",
    "VarianteUpdate",
    "VarianteResponse",
    "VarianteWithStock",
    "VarianteWithRelations",
    "VarianteListResponse",
    # Inventario
    "InventarioBase",
    "InventarioCreate",
    "InventarioUpdate",
    "InventarioResponse",
    "InventarioWithDetails",
    "StockPorVariante",
    "AjusteInventario",
    "TransferenciaInventario",
    "AlertaStock",
    "InventarioListResponse",
    # Venta
    "DetalleVentaBase",
    "DetalleVentaCreate",
    "DetalleVentaResponse",
    "DetalleVentaWithProduct",
    "VentaBase",
    "VentaCreate",
    "VentaUpdate",
    "VentaResponse",
    "VentaWithDetails",
    "VentaListResponse",
    "CierreVentas",
    "VentaQuickPOS",
    # Compra
    "DetalleCompraBase",
    "DetalleCompraCreate",
    "DetalleCompraResponse",
    "DetalleCompraWithProduct",
    "CompraBase",
    "CompraCreate",
    "CompraUpdate",
    "CompraResponse",
    "CompraWithDetails",
    "CompraListResponse",
    "RecepcionCompra",
    "OrdenCompra",
    "ComprasPorProveedor",
    # Usuario
    "UsuarioBase",
    "UsuarioCreate",
    "UsuarioUpdate",
    "UsuarioChangePassword",
    "UsuarioResponse",
    "UsuarioWithRelations",
    "UsuarioListResponse",
    "LoginRequest",
    "LoginResponse",
    "TokenResponse",
    "TokenData",
    "RegisterRequest",
    "UsuarioMe",
]
