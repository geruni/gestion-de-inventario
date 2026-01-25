"""
Clases base y mixins para los modelos SQLAlchemy.

Este módulo define la clase Base declarativa y mixins comunes
utilizados por todos los modelos del sistema.
"""

from sqlalchemy import Column, Integer, TIMESTAMP, Boolean, func
from sqlalchemy.ext.declarative import declarative_base, declared_attr

# Base declarativa para todos los modelos
Base = declarative_base()


class TimestampMixin:
    """
    Mixin para agregar campos de auditoría de timestamps.
    
    Agrega:
    - fecha_creacion: Timestamp de cuando se creó el registro
    """
    
    @declared_attr
    def fecha_creacion(cls):
        return Column(
            TIMESTAMP,
            nullable=False,
            server_default=func.current_timestamp(),
            comment="Fecha y hora de creación del registro"
        )


class AuditMixin(TimestampMixin):
    """
    Mixin para auditoría completa.
    
    Agrega:
    - fecha_creacion: Inherited de TimestampMixin
    - id_usuario_creacion: ID del usuario que creó el registro
    """
    
    @declared_attr
    def id_usuario_creacion(cls):
        return Column(
            Integer,
            nullable=False,
            comment="ID del usuario que creó el registro"
        )


class FullAuditMixin(AuditMixin):
    """
    Mixin para auditoría completa con modificaciones.
    
    Agrega:
    - fecha_creacion: Inherited de AuditMixin
    - id_usuario_creacion: Inherited de AuditMixin
    - fecha_ultima_modificacion: Timestamp de última modificación
    - id_usuario_modificacion: ID del usuario que modificó
    """
    
    @declared_attr
    def fecha_ultima_modificacion(cls):
        return Column(
            TIMESTAMP,
            nullable=False,
            server_default=func.current_timestamp(),
            onupdate=func.current_timestamp(),
            comment="Fecha y hora de última modificación"
        )
    
    @declared_attr
    def id_usuario_modificacion(cls):
        return Column(
            Integer,
            nullable=False,
            comment="ID del usuario que modificó por última vez"
        )


class ActivableMixin:
    """
    Mixin para entidades que pueden activarse/desactivarse.
    
    Agrega:
    - activo: Flag booleano para soft delete
    """
    
    @declared_attr
    def activo(cls):
        return Column(
            Boolean,
            nullable=False,
            server_default='true',
            default=True,
            comment="Indica si el registro está activo"
        )


class OrdenableMixin:
    """
    Mixin para entidades que requieren orden de visualización.
    
    Agrega:
    - orden_visualizacion: Orden para mostrar en UI
    """
    
    @declared_attr
    def orden_visualizacion(cls):
        return Column(
            Integer,
            nullable=False,
            server_default='0',
            default=0,
            comment="Orden de visualización en la UI"
        )
