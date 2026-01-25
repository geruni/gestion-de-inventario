"""
Modelos SQLAlchemy para bitácoras/eventos.

Este módulo contiene los modelos de registro inmutable de todas
las transacciones del sistema (Event Source).
"""

from sqlalchemy import (
    Column, Integer, String, Text, DECIMAL, Boolean, Date, TIMESTAMP,
    ForeignKey, Index, CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .base import Base, TimestampMixin, ActivableMixin


class MovimientoInventario(Base):
    """Todos los movimientos de inventario (Event Source)"""
    
    __tablename__ = "movimiento_inventario"
    
    # Identificación
    id_movimiento = Column(Integer, primary_key=True, index=True)
    
    # ¿QUÉ se movió?
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='RESTRICT'), nullable=False)
    id_lote = Column(Integer, ForeignKey('lote.id_lote', ondelete='RESTRICT'))
    
    # ¿CÓMO se movió?
    tipo_movimiento = Column(String(20), nullable=False, comment="ENTRADA, SALIDA o TRASLADO")
    concepto_movimiento = Column(String(50), nullable=False)
    
    # ¿CUÁNTO?
    cantidad = Column(Integer, nullable=False)
    
    # ¿A QUÉ PRECIO/COSTO?
    precio_unitario = Column(DECIMAL(12, 2))
    costo_unitario = Column(DECIMAL(12, 2))
    
    # ¿DÓNDE? (Ubicaciones origen/destino)
    id_ubicacion_origen = Column(Integer, ForeignKey('ubicacion.id_ubicacion', ondelete='RESTRICT'))
    id_ubicacion_destino = Column(Integer, ForeignKey('ubicacion.id_ubicacion', ondelete='RESTRICT'))
    
    # ¿QUIÉN y CUÁNDO?
    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario', ondelete='RESTRICT'), nullable=False)
    fecha_movimiento = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp(), index=True)
    
    # Trazabilidad
    id_documento_referencia = Column(Integer)
    tipo_documento = Column(String(50))
    
    # Observaciones
    motivo = Column(Text)
    observaciones = Column(Text)
    
    # Anulación
    anulado = Column(Boolean, nullable=False, server_default='false', default=False)
    id_movimiento_anulacion = Column(Integer, ForeignKey('movimiento_inventario.id_movimiento', ondelete='RESTRICT'))
    motivo_anulacion = Column(Text)
    fecha_anulacion = Column(TIMESTAMP)
    
    # Relaciones
    variante = relationship("VarianteProducto", back_populates="movimientos")
    lote = relationship("Lote", back_populates="movimientos")
    ubicacion_origen = relationship("Ubicacion", foreign_keys=[id_ubicacion_origen], back_populates="movimientos_origen")
    ubicacion_destino = relationship("Ubicacion", foreign_keys=[id_ubicacion_destino], back_populates="movimientos_destino")
    usuario = relationship("Usuario", back_populates="movimientos")
    
    __table_args__ = (
        CheckConstraint('cantidad > 0', name='chk_mov_cantidad'),
        CheckConstraint("tipo_movimiento IN ('ENTRADA', 'SALIDA', 'TRASLADO')", name='chk_mov_tipo'),
        CheckConstraint(
            "tipo_movimiento != 'ENTRADA' OR concepto_movimiento IN ('COMPRA', 'DEVOLUCION_CLIENTE', 'AJUSTE_POSITIVO', 'PRODUCCION')",
            name='chk_mov_concepto_entrada'
        ),
        CheckConstraint(
            "tipo_movimiento != 'SALIDA' OR concepto_movimiento IN ('VENTA', 'DEVOLUCION_PROVEEDOR', 'AJUSTE_NEGATIVO', 'MERMA', 'MUESTRA', 'CONSUMO_INTERNO')",
            name='chk_mov_concepto_salida'
        ),
        CheckConstraint(
            "tipo_movimiento != 'TRASLADO' OR concepto_movimiento = 'TRASLADO'",
            name='chk_mov_concepto_traslado'
        ),
        CheckConstraint(
            "tipo_movimiento != 'TRASLADO' OR (id_ubicacion_origen IS NOT NULL AND id_ubicacion_destino IS NOT NULL AND id_ubicacion_origen != id_ubicacion_destino)",
            name='chk_mov_traslado_ubicaciones'
        ),
        CheckConstraint(
            "(anulado = false) OR (anulado = true AND id_movimiento_anulacion IS NOT NULL AND motivo_anulacion IS NOT NULL)",
            name='chk_mov_anulacion'
        ),
        Index('idx_mov_variante', 'id_variante'),
        Index('idx_mov_lote', 'id_lote'),
        Index('idx_mov_fecha', 'fecha_movimiento'),
        Index('idx_mov_tipo_concepto', 'tipo_movimiento', 'concepto_movimiento'),
        Index('idx_mov_variante_fecha', 'id_variante', 'fecha_movimiento'),
        Index('idx_mov_no_anulado', 'id_variante', 'anulado'),
        Index('idx_mov_documento', 'tipo_documento', 'id_documento_referencia'),
    )


class Venta(Base, TimestampMixin):
    """Ventas realizadas"""
    
    __tablename__ = "venta"
    
    # Identificación
    id_venta = Column(Integer, primary_key=True, index=True)
    folio = Column(String(50), nullable=False, unique=True, index=True)
    tipo_comprobante = Column(String(20), nullable=False)
    
    # Partes involucradas
    id_cliente = Column(Integer, ForeignKey('cliente.id_cliente', ondelete='RESTRICT'))
    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario', ondelete='RESTRICT'), nullable=False)
    
    # Temporalidad
    fecha_venta = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp(), index=True)
    
    # Montos
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    descuento = Column(DECIMAL(12, 2), nullable=False, server_default='0', default=0)
    impuestos = Column(DECIMAL(12, 2), nullable=False, server_default='0', default=0)
    total = Column(DECIMAL(12, 2), nullable=False)
    
    # Pago
    id_forma_pago = Column(Integer, ForeignKey('forma_pago.id_forma_pago', ondelete='RESTRICT'), nullable=False)
    estado = Column(String(20), nullable=False, server_default="'PENDIENTE'", default='PENDIENTE', index=True)
    
    # Observaciones
    observaciones = Column(Text)
    
    # Auditoría
    fecha_registro = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    
    # Relaciones
    cliente = relationship("Cliente", back_populates="ventas")
    usuario = relationship("Usuario", back_populates="ventas")
    forma_pago = relationship("FormaPago", back_populates="ventas")
    detalles = relationship("DetalleVenta", back_populates="venta", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("estado IN ('PENDIENTE', 'PAGADO', 'ANULADO')", name='chk_venta_estado'),
        CheckConstraint('subtotal >= 0', name='chk_venta_subtotal'),
        CheckConstraint('descuento >= 0', name='chk_venta_descuento'),
        CheckConstraint('impuestos >= 0', name='chk_venta_impuestos'),
        CheckConstraint('total = subtotal + impuestos - descuento', name='chk_venta_total'),
        Index('idx_venta_fecha', 'fecha_venta'),
        Index('idx_venta_cliente', 'id_cliente'),
        Index('idx_venta_usuario', 'id_usuario'),
    )


class DetalleVenta(Base):
    """Líneas de detalle de ventas"""
    
    __tablename__ = "detalle_venta"
    
    # Identificación
    id_detalle = Column(Integer, primary_key=True, index=True)
    id_venta = Column(Integer, ForeignKey('venta.id_venta', ondelete='CASCADE'), nullable=False)
    numero_linea = Column(Integer, nullable=False)
    
    # ¿QUÉ se vendió?
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='RESTRICT'), nullable=False)
    
    # ¿CUÁNTO?
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(DECIMAL(12, 2), nullable=False)
    descuento = Column(DECIMAL(12, 2), nullable=False, server_default='0', default=0)
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    
    # Combos
    es_combo = Column(Boolean, nullable=False, server_default='false', default=False)
    id_combo = Column(Integer, ForeignKey('combo.id_combo', ondelete='RESTRICT'))
    
    # Trazabilidad
    id_movimiento = Column(Integer, ForeignKey('movimiento_inventario.id_movimiento', ondelete='RESTRICT'))
    
    # Relaciones
    venta = relationship("Venta", back_populates="detalles")
    variante = relationship("VarianteProducto", back_populates="detalles_venta")
    combo = relationship("Combo", back_populates="detalles_venta")
    
    __table_args__ = (
        Index('uk_detalle_venta_linea', 'id_venta', 'numero_linea', unique=True),
        CheckConstraint('cantidad > 0', name='chk_detalle_cantidad'),
        CheckConstraint('precio_unitario > 0', name='chk_detalle_precio'),
        CheckConstraint('descuento >= 0', name='chk_detalle_descuento'),
        CheckConstraint('subtotal = (cantidad * precio_unitario) - descuento', name='chk_detalle_subtotal'),
        Index('idx_detalle_venta', 'id_venta'),
        Index('idx_detalle_variante', 'id_variante'),
        Index('idx_detalle_combo', 'id_combo'),
    )


class Compra(Base, TimestampMixin):
    """Compras realizadas a proveedores"""
    
    __tablename__ = "compra"
    
    # Identificación
    id_compra = Column(Integer, primary_key=True, index=True)
    folio = Column(String(50), nullable=False, unique=True, index=True)
    
    # Partes involucradas
    id_proveedor = Column(Integer, ForeignKey('proveedor.id_proveedor', ondelete='RESTRICT'), nullable=False)
    id_usuario = Column(Integer, ForeignKey('usuario.id_usuario', ondelete='RESTRICT'), nullable=False)
    
    # Temporalidad
    fecha_compra = Column(Date, nullable=False, index=True)
    fecha_entrega = Column(Date)
    
    # Estado
    estado = Column(String(20), nullable=False, server_default="'PENDIENTE'", default='PENDIENTE', index=True)
    
    # Montos
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    impuestos = Column(DECIMAL(12, 2), nullable=False, server_default='0', default=0)
    total = Column(DECIMAL(12, 2), nullable=False)
    
    # Observaciones
    observaciones = Column(Text)
    
    # Auditoría
    fecha_registro = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    
    # Relaciones
    proveedor = relationship("Proveedor", back_populates="compras")
    usuario = relationship("Usuario", back_populates="compras")
    detalles = relationship("DetalleCompra", back_populates="compra", cascade="all, delete-orphan")
    
    __table_args__ = (
        CheckConstraint("estado IN ('PENDIENTE', 'EN_TRANSITO', 'RECIBIDO', 'CANCELADO')", name='chk_compra_estado'),
        CheckConstraint('subtotal >= 0', name='chk_compra_subtotal'),
        CheckConstraint('impuestos >= 0', name='chk_compra_impuestos'),
        CheckConstraint('total = subtotal + impuestos', name='chk_compra_total'),
        Index('idx_compra_proveedor', 'id_proveedor'),
    )


class DetalleCompra(Base):
    """Líneas de detalle de compras"""
    
    __tablename__ = "detalle_compra"
    
    # Identificación
    id_detalle = Column(Integer, primary_key=True, index=True)
    id_compra = Column(Integer, ForeignKey('compra.id_compra', ondelete='CASCADE'), nullable=False)
    numero_linea = Column(Integer, nullable=False)
    
    # ¿QUÉ se compró?
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='RESTRICT'), nullable=False)
    
    # ¿CUÁNTO?
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(DECIMAL(12, 2), nullable=False)
    subtotal = Column(DECIMAL(12, 2), nullable=False)
    
    # Lote
    id_lote = Column(Integer, ForeignKey('lote.id_lote', ondelete='RESTRICT'))
    numero_lote = Column(String(50))
    fecha_vencimiento = Column(Date)
    
    # Trazabilidad
    id_movimiento = Column(Integer, ForeignKey('movimiento_inventario.id_movimiento', ondelete='RESTRICT'))
    
    # Relaciones
    compra = relationship("Compra", back_populates="detalles")
    variante = relationship("VarianteProducto", back_populates="detalles_compra")
    lote = relationship("Lote", back_populates="detalles_compra")
    
    __table_args__ = (
        Index('uk_detcompra_linea', 'id_compra', 'numero_linea', unique=True),
        CheckConstraint('cantidad > 0', name='chk_detcompra_cantidad'),
        CheckConstraint('precio_unitario > 0', name='chk_detcompra_precio'),
        CheckConstraint('subtotal = cantidad * precio_unitario', name='chk_detcompra_subtotal'),
        Index('idx_detcompra_compra', 'id_compra'),
        Index('idx_detcompra_variante', 'id_variante'),
        Index('idx_detcompra_lote', 'id_lote'),
    )


class Combo(Base, TimestampMixin, ActivableMixin):
    """Paquetes/Promociones de productos"""
    
    __tablename__ = "combo"
    
    # Identificación
    id_combo = Column(Integer, primary_key=True, index=True)
    codigo_combo = Column(String(50), nullable=False, unique=True, index=True)
    
    # Información descriptiva
    nombre = Column(String(200), nullable=False)
    descripcion = Column(Text)
    
    # Precio
    precio_combo = Column(DECIMAL(12, 2), nullable=False)
    descuento_porcentaje = Column(DECIMAL(5, 2))
    
    # Vigencia
    fecha_inicio = Column(Date, nullable=False)
    fecha_fin = Column(Date)
    
    # Relaciones
    detalles = relationship("DetalleCombo", back_populates="combo", cascade="all, delete-orphan")
    detalles_venta = relationship("DetalleVenta", back_populates="combo")
    
    __table_args__ = (
        CheckConstraint('precio_combo > 0', name='chk_combo_precio'),
        CheckConstraint('descuento_porcentaje >= 0 AND descuento_porcentaje <= 100', name='chk_combo_descuento'),
        CheckConstraint('fecha_fin IS NULL OR fecha_fin >= fecha_inicio', name='chk_combo_vigencia'),
    )


class DetalleCombo(Base):
    """Productos componentes de un combo"""
    
    __tablename__ = "detalle_combo"
    
    # Identificación
    id_detalle = Column(Integer, primary_key=True, index=True)
    id_combo = Column(Integer, ForeignKey('combo.id_combo', ondelete='CASCADE'), nullable=False)
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='RESTRICT'), nullable=False)
    
    # Cantidad
    cantidad = Column(Integer, nullable=False)
    
    # Relaciones
    combo = relationship("Combo", back_populates="detalles")
    variante = relationship("VarianteProducto")
    
    __table_args__ = (
        CheckConstraint('cantidad > 0', name='chk_detcombo_cantidad'),
        Index('idx_detcombo_combo', 'id_combo'),
        Index('idx_detcombo_variante', 'id_variante'),
    )
