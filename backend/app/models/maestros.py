"""
Modelos SQLAlchemy para tablas maestras.

Este módulo contiene los modelos de configuración operacional
que puede cambiar y requiere historial.
"""

from sqlalchemy import (
    Column, Integer, String, Text, DECIMAL, Boolean, Date,
    TIMESTAMP, ForeignKey, Index, CheckConstraint, UniqueConstraint, text, JSON
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .base import Base, AuditMixin, ActivableMixin, FullAuditMixin, TimestampMixin


class Usuario(Base, AuditMixin, ActivableMixin):
    """Usuarios del sistema"""
    
    __tablename__ = "usuario"
    
    # Identificación
    id_usuario = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, unique=True, index=True)
    
    # Autenticación
    password_hash = Column(String(255), nullable=False)
    
    # Información personal
    nombre_completo = Column(String(200), nullable=False)
    email = Column(String(100))
    telefono = Column(String(20))
    
    # Autorización
    id_rol = Column(Integer, ForeignKey('rol.id_rol', ondelete='RESTRICT'), nullable=False)
    id_sucursal_asignada = Column(Integer, ForeignKey('sucursal.id_sucursal', ondelete='SET NULL'))
    
    # Control
    ultimo_acceso = Column(TIMESTAMP)
    
    # Relaciones
    rol = relationship("Rol", back_populates="usuarios")
    sucursal_asignada = relationship("Sucursal", back_populates="usuarios")
    ventas = relationship("Venta", back_populates="usuario")
    compras = relationship("Compra", back_populates="usuario")
    movimientos = relationship("MovimientoInventario", back_populates="usuario")
    
    __table_args__ = (
        Index('idx_usuario_activo', 'activo'),
        Index('idx_usuario_rol', 'id_rol'),
        Index('idx_usuario_sucursal', 'id_sucursal_asignada'),
    )


class Producto(Base, FullAuditMixin, ActivableMixin):
    """Productos (concepto general, no SKU específico)"""
    
    __tablename__ = "producto"
    
    # Identificación
    id_producto = Column(Integer, primary_key=True, index=True)
    codigo_producto = Column(String(50), nullable=False, unique=True, index=True)
    
    # Clasificación
    id_clase = Column(Integer, ForeignKey('clase.id_clase', ondelete='RESTRICT'), nullable=False)
    id_marca = Column(Integer, ForeignKey('marca.id_marca', ondelete='RESTRICT'))
    
    # Información descriptiva
    nombre = Column(String(200), nullable=False, index=True)
    descripcion = Column(Text)
    
    # Información regulatoria
    registro_sanitario = Column(String(100))
    ingredientes = Column(Text)
    modo_uso = Column(Text)
    
    # Flags de control
    requiere_refrigeracion = Column(Boolean, nullable=False, server_default='false', default=False)
    es_tester = Column(Boolean, nullable=False, server_default='false', default=False)
    
    # Multimedia
    foto_url = Column(String(500))
    
    # Atributos flexibles (JSON)
    atributos = Column(JSON, server_default='{}', default={}, comment="Atributos en JSON: schema_atributos, atributos_base, info_adicional")

    # Relaciones
    clase = relationship("Clase", back_populates="productos")
    marca = relationship("Marca", back_populates="productos")
    variantes = relationship("VarianteProducto", back_populates="producto")
    productos_proveedor = relationship("ProductoProveedor", back_populates="producto")

    __table_args__ = (
        Index('idx_producto_clase', 'id_clase'),
        Index('idx_producto_marca', 'id_marca'),
        Index('idx_producto_activo', 'activo'),
    )


class VarianteProducto(Base, TimestampMixin, ActivableMixin):
    """Variantes/SKU específicos de productos"""
    
    __tablename__ = "variante_producto"
    
    # Identificación
    id_variante = Column(Integer, primary_key=True, index=True)
    id_producto = Column(Integer, ForeignKey('producto.id_producto', ondelete='RESTRICT'), nullable=False)
    sku = Column(String(50), nullable=False, unique=True, index=True)
    codigo_barras = Column(String(50), unique=True, index=True)
    
    # Información descriptiva
    nombre_variante = Column(String(200), nullable=False)
    
    # Atributos específicos de la variante (JSON)
    atributos_variante = Column(JSON, server_default='{}', default={}, comment="Atributos específicos: tono, tamaño, presentación, etc.")

    # Gestión de stock
    stock_minimo = Column(Integer, nullable=False, server_default='0', default=0)
    stock_maximo = Column(Integer, nullable=False, server_default='1000', default=1000)
    punto_reorden = Column(Integer)
    cantidad_reorden = Column(Integer)

    # Relaciones
    producto = relationship("Producto", back_populates="variantes")
    precios = relationship("PrecioProducto", back_populates="variante")
    lotes = relationship("Lote", back_populates="variante")
    inventarios = relationship("Inventario", back_populates="variante")
    movimientos = relationship("MovimientoInventario", back_populates="variante")
    detalles_venta = relationship("DetalleVenta", back_populates="variante")
    detalles_compra = relationship("DetalleCompra", back_populates="variante")

    __table_args__ = (
        CheckConstraint('stock_minimo >= 0', name='chk_variante_stock_minimo'),
        CheckConstraint('stock_maximo >= stock_minimo', name='chk_variante_stock_maximo'),
        CheckConstraint('punto_reorden >= stock_minimo OR punto_reorden IS NULL', name='chk_variante_punto_reorden'),
        Index('idx_variante_producto', 'id_producto'),
        Index('idx_variante_activo', 'activo'),
    )


class PrecioProducto(Base):
    """Historial de precios por variante (SCD Tipo 2)"""
    
    __tablename__ = "precio_producto"
    
    # Identificación
    id_precio = Column(Integer, primary_key=True, index=True)
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='CASCADE'), nullable=False)
    
    # Múltiples precios
    precio_compra = Column(DECIMAL(12, 2))
    precio_venta = Column(DECIMAL(12, 2), nullable=False)
    precio_mayoreo = Column(DECIMAL(12, 2))
    cantidad_minima_mayoreo = Column(Integer)
    
    # Vigencia temporal (SCD Tipo 2)
    vigente_desde = Column(Date, nullable=False)
    vigente_hasta = Column(Date)
    
    # Auditoría
    fecha_registro = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    id_usuario_registro = Column(Integer, nullable=False)
    motivo_cambio = Column(Text)
    
    # Relaciones
    variante = relationship("VarianteProducto", back_populates="precios")
    
    __table_args__ = (
        CheckConstraint('precio_compra > 0 OR precio_compra IS NULL', name='chk_precio_compra'),
        CheckConstraint('precio_venta > 0', name='chk_precio_venta'),
        CheckConstraint('precio_mayoreo > 0 OR precio_mayoreo IS NULL', name='chk_precio_mayoreo'),
        CheckConstraint(
            '(precio_mayoreo IS NULL AND cantidad_minima_mayoreo IS NULL) OR (precio_mayoreo IS NOT NULL AND cantidad_minima_mayoreo > 0)',
            name='chk_precio_cantidad_mayoreo'
        ),
        CheckConstraint('vigente_hasta IS NULL OR vigente_hasta >= vigente_desde', name='chk_precio_vigencia'),
        Index('idx_precio_variante', 'id_variante'),
        Index('idx_precio_vigente', 'id_variante', 'vigente_desde', 'vigente_hasta'),
    )


class ProductoProveedor(Base, TimestampMixin, ActivableMixin):
    """Relación productos-proveedores con condiciones comerciales"""
    
    __tablename__ = "producto_proveedor"
    
    # Identificación
    id = Column(Integer, primary_key=True, index=True)
    id_producto = Column(Integer, ForeignKey('producto.id_producto', ondelete='RESTRICT'), nullable=False)
    id_proveedor = Column(Integer, ForeignKey('proveedor.id_proveedor', ondelete='RESTRICT'), nullable=False)
    
    # Condiciones comerciales
    precio_compra = Column(DECIMAL(12, 2), nullable=False)
    cantidad_minima = Column(Integer, server_default='1', default=1)
    dias_entrega = Column(Integer, server_default='7', default=7)
    es_exclusivo = Column(Boolean, server_default='false', default=False)
    
    # Relaciones
    producto = relationship("Producto", back_populates="productos_proveedor")
    proveedor = relationship("Proveedor", back_populates="productos_proveedor")
    
    __table_args__ = (
        UniqueConstraint('id_producto', 'id_proveedor', name='uk_producto_proveedor'),
        CheckConstraint('precio_compra > 0', name='chk_prod_prov_precio'),
        CheckConstraint('cantidad_minima > 0', name='chk_prod_prov_cantidad'),
        CheckConstraint('dias_entrega > 0', name='chk_prod_prov_dias'),
        Index('idx_prod_prov_producto', 'id_producto'),
        Index('idx_prod_prov_proveedor', 'id_proveedor'),
        Index('idx_prod_prov_activo', 'activo'),
    )
