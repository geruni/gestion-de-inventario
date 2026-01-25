"""
Dependencias comunes para los endpoints de la API.

Este módulo provee funciones de dependency injection usadas
en los endpoints de FastAPI.
"""

from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.settings import settings
from app.models.usuario import Usuario
from app.schemas.usuario import TokenData


# Security scheme para JWT
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """
    Obtener el usuario actual desde el token JWT.
    
    Args:
        credentials: Credenciales HTTP Bearer
        db: Sesión de base de datos
        
    Returns:
        Usuario: Usuario autenticado
        
    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decodificar el token
        token = credentials.credentials
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        
        if username is None or user_id is None:
            raise credentials_exception
            
        token_data = TokenData(username=username, user_id=user_id)
        
    except JWTError:
        raise credentials_exception
    
    # Buscar usuario en la base de datos
    user = db.query(Usuario).filter(
        Usuario.id_usuario == token_data.user_id,
        Usuario.activo == True
    ).first()
    
    if user is None:
        raise credentials_exception
        
    return user


def get_current_active_user(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """
    Verificar que el usuario actual esté activo.
    
    Args:
        current_user: Usuario desde get_current_user
        
    Returns:
        Usuario: Usuario activo
        
    Raises:
        HTTPException: Si el usuario está inactivo
    """
    if not current_user.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo"
        )
    return current_user


def require_role(required_roles: list[str]):
    """
    Dependency factory para requerir roles específicos.
    
    Args:
        required_roles: Lista de nombres de roles permitidos
        
    Returns:
        Función de dependency
        
    Example:
        @router.post("/admin-only")
        async def admin_endpoint(
            user: Usuario = Depends(require_role(["admin"]))
        ):
            pass
    """
    def role_checker(
        current_user: Usuario = Depends(get_current_active_user)
    ) -> Usuario:
        # Cargar el rol si no está cargado
        if not current_user.rol:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta acción"
            )
        
        if current_user.rol.nombre not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requiere uno de los siguientes roles: {', '.join(required_roles)}"
            )
        
        return current_user
    
    return role_checker


def check_permission(permission: str):
    """
    Dependency factory para verificar permisos específicos.
    
    Args:
        permission: Nombre del permiso requerido (ej: "productos.crear")
        
    Returns:
        Función de dependency
        
    Example:
        @router.post("/productos")
        async def crear_producto(
            user: Usuario = Depends(check_permission("productos.crear"))
        ):
            pass
    """
    def permission_checker(
        current_user: Usuario = Depends(get_current_active_user)
    ) -> Usuario:
        if not current_user.rol or not current_user.rol.permisos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta acción"
            )
        
        # Parsear el permiso (módulo.acción)
        parts = permission.split(".")
        if len(parts) != 2:
            raise ValueError(f"Formato de permiso inválido: {permission}")
        
        modulo, accion = parts
        
        # Verificar en el JSON de permisos
        permisos_modulo = current_user.rol.permisos.get(modulo, {})
        
        if not permisos_modulo.get(accion, False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"No tienes permiso para: {permission}"
            )
        
        return current_user
    
    return permission_checker


# Exportar get_db para conveniencia
__all__ = [
    "get_db",
    "get_current_user",
    "get_current_active_user",
    "require_role",
    "check_permission",
]
