"""
Alias para el modelo Usuario.

Este módulo re-exporta el modelo Usuario desde maestros.py
para mantener consistencia en las importaciones.
"""

from app.models.maestros import Usuario

__all__ = ["Usuario"]
