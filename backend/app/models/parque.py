"""
Modelos SQLAlchemy para el parque de inventario.

Este módulo contiene los modelos que representan el estado dinámico
y operacional del inventario.
"""

from sqlalchemy import (
    Column, Integer, String, Date, TIMESTAMP, Boolean, 
    ForeignKey, Index, CheckConstraint, PrimaryKeyConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .base import Base


class Lote(Base):
    """Control de lotes por variante"""
    
    __tablename__ = "lote"
    
    # Identificación
    id_lote = Column(Integer, primary_key=True, index=True)
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='RESTRICT'), nullable=False)
    numero_lote = Column(String(50), nullable=False, index=True)
    
    # Información del lote
    fecha_fabricacion = Column(Date)
    fecha_vencimiento = Column(Date, index=True)
    fecha_ingreso = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    
    # Control de cantidades
    cantidad_inicial = Column(Integer, nullable=False)
    cantidad_actual = Column(Integer, nullable=False, index=True)
    
    # Relaciones
    variante = relationship("VarianteProducto", back_populates="lotes")
    movimientos = relationship("MovimientoInventario", back_populates="lote")
    detalles_compra = relationship("DetalleCompra", back_populates="lote")
    
    __table_args__ = (
        Index('uk_lote_numero', 'id_variante', 'numero_lote', unique=True),
        CheckConstraint('cantidad_inicial > 0', name='chk_lote_cantidad_inicial'),
        CheckConstraint('cantidad_actual >= 0', name='chk_lote_cantidad_actual'),
        CheckConstraint('cantidad_actual <= cantidad_inicial', name='chk_lote_cantidad_logica'),
        CheckConstraint(
            'fecha_vencimiento IS NULL OR fecha_fabricacion IS NULL OR fecha_vencimiento > fecha_fabricacion',
            name='chk_lote_fechas'
        ),
        Index('idx_lote_variante', 'id_variante'),
        Index('idx_lote_vencimiento', 'fecha_vencimiento'),
    )


class Inventario(Base):
    """Estado del inventario por variante y ubicación"""
    
    __tablename__ = "inventario"
    
    # Clave compuesta
    id_variante = Column(Integer, ForeignKey('variante_producto.id_variante', ondelete='CASCADE'), nullable=False)
    id_ubicacion = Column(Integer, ForeignKey('ubicacion.id_ubicacion', ondelete='CASCADE'), nullable=False)
    
    # Estado del inventario
    cantidad_disponible = Column(Integer, nullable=False, server_default='0', default=0, index=True)
    cantidad_reservada = Column(Integer, nullable=False, server_default='0', default=0)
    cantidad_tester = Column(Integer, nullable=False, server_default='0', default=0, comment="Productos destinados a pruebas/muestras")
    
    # Control de calidad
    fecha_ultimo_conteo = Column(Date)
    requiere_reconteo = Column(Boolean, nullable=False, server_default='false', default=False, index=True)
    
    # Auditoría
    ultima_actualizacion = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    
    # Relaciones
    variante = relationship("VarianteProducto", back_populates="inventarios")
    ubicacion = relationship("Ubicacion", back_populates="inventarios")
    
    __table_args__ = (
        PrimaryKeyConstraint('id_variante', 'id_ubicacion'),
        CheckConstraint('cantidad_disponible >= -100', name='chk_inventario_disponible'),
        CheckConstraint('cantidad_reservada >= 0', name='chk_inventario_reservada'),
        CheckConstraint('cantidad_tester >= 0', name='chk_inventario_tester'),
        Index('idx_inventario_variante', 'id_variante'),
        Index('idx_inventario_ubicacion', 'id_ubicacion'),
        Index('idx_inventario_reconteo', 'requiere_reconteo'),
    )
