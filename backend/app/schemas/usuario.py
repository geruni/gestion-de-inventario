"""
Schemas Pydantic para Usuario.

Este módulo contiene los schemas de validación para gestión de usuarios.
"""

from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from typing import Optional
from datetime import datetime
import re


class UsuarioBase(BaseModel):
    """Schema base con campos comunes de Usuario"""
    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario único")
    nombre_completo: str = Field(..., min_length=1, max_length=200, description="Nombre completo")
    email: Optional[EmailStr] = Field(None, description="Correo electrónico")
    telefono: Optional[str] = Field(None, max_length=20, description="Teléfono de contacto")
    id_rol: int = Field(..., gt=0, description="ID del rol asignado")
    id_sucursal_asignada: Optional[int] = Field(None, gt=0, description="ID de sucursal asignada")
    activo: bool = Field(True, description="Indica si el usuario está activo")
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        """Validar formato del username"""
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Username solo puede contener letras, números, guiones y guiones bajos')
        return v.lower()
    
    @field_validator('telefono')
    @classmethod
    def validate_telefono(cls, v):
        """Validar formato de teléfono"""
        if v is not None:
            # Eliminar espacios y guiones
            phone = re.sub(r'[\s-]', '', v)
            if not re.match(r'^\+?\d{7,15}$', phone):
                raise ValueError('Formato de teléfono inválido')
        return v


class UsuarioCreate(UsuarioBase):
    """Schema para crear un nuevo usuario"""
    password: str = Field(..., min_length=8, max_length=100, description="Contraseña")
    id_usuario_creacion: int = Field(..., gt=0, description="ID del usuario que crea")
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Validar requisitos de contraseña"""
        if len(v) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres')
        if not re.search(r'[A-Z]', v):
            raise ValueError('La contraseña debe contener al menos una mayúscula')
        if not re.search(r'[a-z]', v):
            raise ValueError('La contraseña debe contener al menos una minúscula')
        if not re.search(r'[0-9]', v):
            raise ValueError('La contraseña debe contener al menos un número')
        return v


class UsuarioUpdate(BaseModel):
    """Schema para actualizar un usuario existente"""
    nombre_completo: Optional[str] = Field(None, min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(None, max_length=20)
    id_rol: Optional[int] = Field(None, gt=0)
    id_sucursal_asignada: Optional[int] = Field(None, gt=0)
    activo: Optional[bool] = None


class UsuarioChangePassword(BaseModel):
    """Schema para cambio de contraseña"""
    password_actual: str = Field(..., min_length=1, description="Contraseña actual")
    password_nueva: str = Field(..., min_length=8, max_length=100, description="Contraseña nueva")
    password_confirmacion: str = Field(..., min_length=8, max_length=100, description="Confirmación")
    
    @field_validator('password_nueva')
    @classmethod
    def validate_password(cls, v):
        """Validar requisitos de contraseña"""
        if len(v) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres')
        if not re.search(r'[A-Z]', v):
            raise ValueError('La contraseña debe contener al menos una mayúscula')
        if not re.search(r'[a-z]', v):
            raise ValueError('La contraseña debe contener al menos una minúscula')
        if not re.search(r'[0-9]', v):
            raise ValueError('La contraseña debe contener al menos un número')
        return v


class UsuarioResponse(UsuarioBase):
    """Schema para respuesta con datos del usuario"""
    id_usuario: int
    ultimo_acceso: Optional[datetime]
    fecha_creacion: datetime
    id_usuario_creacion: int

    model_config = ConfigDict(from_attributes=True)


# Schemas embebidos para relaciones
class RolEmbedded(BaseModel):
    """Schema embebido para Rol"""
    id_rol: int
    nombre: str
    descripcion: Optional[str] = None
    permisos: Optional[dict] = None
    activo: bool = True

    model_config = ConfigDict(from_attributes=True)


class SucursalEmbedded(BaseModel):
    """Schema embebido para Sucursal"""
    id_sucursal: int
    codigo_sucursal: str
    nombre: str
    direccion: Optional[str] = None
    activo: bool = True

    model_config = ConfigDict(from_attributes=True)


class UsuarioWithRelations(UsuarioResponse):
    """Schema de usuario con relaciones cargadas"""
    rol: Optional[RolEmbedded] = Field(None, description="Información del rol")
    sucursal_asignada: Optional[SucursalEmbedded] = Field(None, description="Información de la sucursal")

    model_config = ConfigDict(from_attributes=True)


class UsuarioListResponse(BaseModel):
    """Schema para listado paginado de usuarios"""
    items: list[UsuarioResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# SCHEMAS DE AUTENTICACIÓN
# ============================================================================

class LoginRequest(BaseModel):
    """Schema para solicitud de login"""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=100)


class LoginResponse(BaseModel):
    """Schema para respuesta de login"""
    access_token: str = Field(..., description="Token JWT de acceso")
    token_type: str = Field("bearer", description="Tipo de token")
    expires_in: int = Field(..., description="Tiempo de expiración en segundos")
    usuario: UsuarioWithRelations = Field(..., description="Información del usuario")


class TokenResponse(BaseModel):
    """Schema para respuesta de token"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema para datos decodificados del token"""
    username: Optional[str] = None
    user_id: Optional[int] = None
    rol_id: Optional[int] = None


class RegisterRequest(BaseModel):
    """Schema para registro de nuevo usuario"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=100)
    nombre_completo: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    telefono: Optional[str] = None
    
    @field_validator('username')
    @classmethod
    def validate_username(cls, v):
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Username solo puede contener letras, números, guiones y guiones bajos')
        return v.lower()
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres')
        if not re.search(r'[A-Z]', v):
            raise ValueError('La contraseña debe contener al menos una mayúscula')
        if not re.search(r'[a-z]', v):
            raise ValueError('La contraseña debe contener al menos una minúscula')
        if not re.search(r'[0-9]', v):
            raise ValueError('La contraseña debe contener al menos un número')
        return v


class UsuarioMe(UsuarioWithRelations):
    """Schema extendido para el usuario actual (perfil)"""
    permisos: dict = Field(default_factory=dict, description="Permisos del usuario")
    
    model_config = ConfigDict(from_attributes=True)
