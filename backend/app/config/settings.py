"""
Configuración de la aplicación FastAPI.

Este módulo centraliza todas las variables de configuración de la aplicación,
cargándolas desde variables de entorno usando Pydantic Settings.
"""

from typing import List, Optional
from pydantic import field_validator, EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict
import json


class Settings(BaseSettings):
    """
    Configuración de la aplicación.
    
    Las variables se cargan automáticamente desde:
    1. Variables de entorno del sistema
    2. Archivo .env en la raíz del proyecto
    """
    
    # ========================================================================
    # CONFIGURACIÓN DE BASE DE DATOS
    # ========================================================================
    DATABASE_URL: str
    
    # ========================================================================
    # CONFIGURACIÓN DE SEGURIDAD - JWT
    # ========================================================================
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 horas por defecto
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # ========================================================================
    # CONFIGURACIÓN DE LA API
    # ========================================================================
    PROJECT_NAME: str = "Sistema de Inventario"
    API_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    API_DESCRIPTION: str = "API REST para sistema de control de inventario híbrido"
    
    # ========================================================================
    # CONFIGURACIÓN DEL SERVIDOR
    # ========================================================================
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    DEBUG: bool = True
    
    # ========================================================================
    # CONFIGURACIÓN DE CORS
    # ========================================================================
    BACKEND_CORS_ORIGINS: List[str] = []
    CORS_ALLOW_CREDENTIALS: bool = True
    
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v
    
    # ========================================================================
    # CONFIGURACIÓN DE LA APLICACIÓN
    # ========================================================================
    LOG_LEVEL: str = "INFO"
    TIMEZONE: str = "America/Bogota"
    DEFAULT_LANGUAGE: str = "es"
    
    # ========================================================================
    # CONFIGURACIÓN DE ARCHIVOS
    # ========================================================================
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 10  # MB
    
    # ========================================================================
    # CONFIGURACIÓN DE EMAIL (Opcional)
    # ========================================================================
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: Optional[str] = None
    
    # ========================================================================
    # CONFIGURACIÓN DE PAGINACIÓN
    # ========================================================================
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # ========================================================================
    # USUARIO ADMINISTRADOR INICIAL
    # ========================================================================
    ADMIN_EMAIL: EmailStr = "admin@inventario.com"
    ADMIN_PASSWORD: str = "admin123"
    ADMIN_USERNAME: str = "admin"
    
    # Configuración de Pydantic Settings
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Instancia global de configuración
settings = Settings()


# Función helper para obtener la configuración
def get_settings() -> Settings:
    """
    Obtener la configuración de la aplicación.
    
    Returns:
        Settings: Instancia de configuración con todas las variables.
    """
    return settings
