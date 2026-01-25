"""
Modelos SQLAlchemy para tablas de catálogo.

Este módulo contiene los modelos de las tablas de catálogo que definen
la estructura de referencia del negocio.
"""

from sqlalchemy import (
    Column, Integer, String, Text, DECIMAL, Boolean,
    Date, ForeignKey, Index, CheckConstraint, JSON
)
from sqlalchemy.orm import relationship

from .base import Base, AuditMixin, ActivableMixin, OrdenableMixin, TimestampMixin


class Segmento(Base, AuditMixin, ActivableMixin, OrdenableMixin):
    """Nivel 1 de clasificación de productos (ej: Cuidado Capilar, Cuidado de Piel)"""
    
    __tablename__ = "segmento"
    
    # Identificación
    id_segmento = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), nullable=False, unique=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    
    # Parámetros de gestión
    margen_objetivo = Column(DECIMAL(5, 2))
    
    # Relaciones
    familias = relationship("Familia", back_populates="segmento")
    
    __table_args__ = (
        CheckConstraint('margen_objetivo >= 0 OR margen_objetivo IS NULL', name='chk_segmento_margen'),
        CheckConstraint('orden_visualizacion >= 0', name='chk_segmento_orden'),
    )


class Familia(Base, AuditMixin, ActivableMixin, OrdenableMixin):
    """Nivel 2 de clasificación de productos (ej: Coloración, Tratamientos)"""
    
    __tablename__ = "familia"
    
    # Identificación
    id_familia = Column(Integer, primary_key=True, index=True)
    id_segmento = Column(Integer, ForeignKey('segmento.id_segmento', ondelete='RESTRICT'), nullable=False)
    codigo = Column(String(20), nullable=False, unique=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    
    # Parámetros de gestión
    margen_objetivo = Column(DECIMAL(5, 2))
    
    # Relaciones
    segmento = relationship("Segmento", back_populates="familias")
    clases = relationship("Clase", back_populates="familia")
    
    __table_args__ = (
        CheckConstraint('margen_objetivo >= 0 OR margen_objetivo IS NULL', name='chk_familia_margen'),
        CheckConstraint('orden_visualizacion >= 0', name='chk_familia_orden'),
        Index('idx_familia_segmento', 'id_segmento'),
        Index('idx_familia_activo', 'activo'),
    )


class Clase(Base, AuditMixin, ActivableMixin, OrdenableMixin):
    """Nivel 3 de clasificación de productos (ej: Tintes Permanentes)"""
    
    __tablename__ = "clase"
    
    # Identificación
    id_clase = Column(Integer, primary_key=True, index=True)
    id_familia = Column(Integer, ForeignKey('familia.id_familia', ondelete='RESTRICT'), nullable=False)
    codigo = Column(String(20), nullable=False, unique=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    
    # Configuración de control
    requiere_lote = Column(Boolean, nullable=False, server_default='false', default=False)
    requiere_vencimiento = Column(Boolean, nullable=False, server_default='false', default=False)
    dias_alerta_vencimiento = Column(Integer)
    
    # Relaciones
    familia = relationship("Familia", back_populates="clases")
    productos = relationship("Producto", back_populates="clase")
    
    __table_args__ = (
        CheckConstraint('dias_alerta_vencimiento > 0 OR dias_alerta_vencimiento IS NULL', name='chk_clase_dias_alerta'),
        CheckConstraint('orden_visualizacion >= 0', name='chk_clase_orden'),
        CheckConstraint(
            'requiere_vencimiento = false OR requiere_lote = true', 
            name='chk_clase_venc_lote'
        ),
        Index('idx_clase_familia', 'id_familia'),
        Index('idx_clase_activo', 'activo'),
        Index('idx_clase_requiere_vencimiento', 'requiere_vencimiento'),
    )


class Marca(Base, AuditMixin, ActivableMixin):
    """Marcas de productos"""
    
    __tablename__ = "marca"
    
    # Identificación
    id_marca = Column(Integer, primary_key=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False, unique=True, index=True)
    descripcion = Column(Text)
    pais_origen = Column(String(100))
    
    # Relaciones
    productos = relationship("Producto", back_populates="marca")
    
    __table_args__ = (
        Index('idx_marca_activo', 'activo'),
    )


class Sucursal(Base, AuditMixin, ActivableMixin):
    """Sucursales/ubicaciones de la empresa"""
    
    __tablename__ = "sucursal"
    
    # Identificación
    id_sucursal = Column(Integer, primary_key=True, index=True)
    codigo_sucursal = Column(String(20), nullable=False, unique=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False)
    direccion = Column(Text, nullable=False)
    telefono = Column(String(20))
    nombre_encargado = Column(String(100))
    
    # Control - renombrado 'activa' a 'activo' para consistencia
    # activo ya viene del mixin
    fecha_apertura = Column(Date, nullable=False)
    
    # Relaciones
    ubicaciones = relationship("Ubicacion", back_populates="sucursal")
    usuarios = relationship("Usuario", back_populates="sucursal_asignada")
    
    __table_args__ = (
        Index('idx_sucursal_activa', 'activo'),
    )


class Ubicacion(Base, TimestampMixin, ActivableMixin):
    """Ubicaciones físicas dentro de cada sucursal"""
    
    __tablename__ = "ubicacion"
    
    # Identificación
    id_ubicacion = Column(Integer, primary_key=True, index=True)
    id_sucursal = Column(Integer, ForeignKey('sucursal.id_sucursal', ondelete='RESTRICT'), nullable=False)
    codigo = Column(String(20), nullable=False)
    
    # Información descriptiva
    nombre = Column(String(100), nullable=False)
    tipo = Column(String(50), comment="ALMACEN, MOSTRADOR, VITRINA, AREA_TESTERS, REFRIGERADOR")
    descripcion = Column(Text)
    
    # Relaciones
    sucursal = relationship("Sucursal", back_populates="ubicaciones")
    inventarios = relationship("Inventario", back_populates="ubicacion")
    movimientos_origen = relationship("MovimientoInventario", foreign_keys="MovimientoInventario.id_ubicacion_origen", back_populates="ubicacion_origen")
    movimientos_destino = relationship("MovimientoInventario", foreign_keys="MovimientoInventario.id_ubicacion_destino", back_populates="ubicacion_destino")
    
    __table_args__ = (
        Index('uk_ubicacion_codigo', 'id_sucursal', 'codigo', unique=True),
        Index('idx_ubicacion_sucursal', 'id_sucursal'),
        Index('idx_ubicacion_activo', 'activo'),
        Index('idx_ubicacion_tipo', 'tipo'),
    )


class Rol(Base, TimestampMixin, ActivableMixin):
    """Roles y permisos del sistema"""
    
    __tablename__ = "rol"
    
    # Identificación
    id_rol = Column(Integer, primary_key=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(50), nullable=False, unique=True, index=True)
    descripcion = Column(Text)
    
    # Permisos (JSON)
    permisos = Column(JSON, nullable=False, server_default='{}', default={}, comment="Estructura JSON con permisos por módulo")

    # Relaciones
    usuarios = relationship("Usuario", back_populates="rol")

    __table_args__ = (
        Index('idx_rol_activo', 'activo'),
    )


class Cliente(Base, AuditMixin, ActivableMixin):
    """Clientes con programa de puntos"""
    
    __tablename__ = "cliente"
    
    # Identificación
    id_cliente = Column(Integer, primary_key=True, index=True)
    tipo_documento = Column(String(20), nullable=False)
    numero_documento = Column(String(20), nullable=False)
    
    # Información personal
    nombre_completo = Column(String(200), nullable=False, index=True)
    telefono = Column(String(20))
    email = Column(String(100))
    fecha_nacimiento = Column(Date)
    direccion = Column(Text)
    
    # Programa de lealtad
    puntos_acumulados = Column(Integer, nullable=False, server_default='0', default=0, index=True)
    
    # Nota: fecha_creacion e id_usuario_creacion vienen de AuditMixin
    
    # Relaciones
    ventas = relationship("Venta", back_populates="cliente")
    
    __table_args__ = (
        Index('uk_cliente_documento', 'tipo_documento', 'numero_documento', unique=True),
        CheckConstraint('puntos_acumulados >= 0', name='chk_cliente_puntos'),
        Index('idx_cliente_activo', 'activo'),
    )


class Proveedor(Base, AuditMixin, ActivableMixin):
    """Proveedores de la empresa"""
    
    __tablename__ = "proveedor"
    
    # Identificrón
    id_proveedor = Column(Integer, primary_key=True, index=True)
    tipo_documento = Column(String(20), nullable=False)
    numero_documento = Column(String(20), nullable=False)
    
    # Información empresarial
    razon_social = Column(String(200), nullable=False, index=True)
    nombre_comercial = Column(String(200))
    direccion = Column(Text)
    telefono = Column(String(20))
    email = Column(String(100))
    
    # Contacto
    contacto_nombre = Column(String(100))
    contacto_telefono = Column(String(20))
    contacto_email = Column(String(100))
    
    # Condiciones comerciales
    dias_credito = Column(Integer, server_default='0', default=0)
    
    # Nota: fecha_creacion e id_usuario_creacion vienen de AuditMixin
    
    # Relaciones
    compras = relationship("Compra", back_populates="proveedor")
    productos_proveedor = relationship("ProductoProveedor", back_populates="proveedor")
    
    __table_args__ = (
        Index('uk_proveedor_documento', 'tipo_documento', 'numero_documento', unique=True),
        CheckConstraint('dias_credito >= 0', name='chk_proveedor_dias_credito'),
        Index('idx_proveedor_activo', 'activo'),
    )


class FormaPago(Base, TimestampMixin, ActivableMixin):
    """Métodos de pago disponibles"""
    
    __tablename__ = "forma_pago"
    
    # Identificación
    id_forma_pago = Column(Integer, primary_key=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(50), nullable=False, unique=True, index=True)
    descripcion = Column(Text)
    
    # Relaciones
    ventas = relationship("Venta", back_populates="forma_pago")
    
    __table_args__ = (
        Index('idx_forma_pago_activo', 'activo'),
    )
