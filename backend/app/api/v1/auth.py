"""
Endpoints de Autenticación.

Este módulo contiene los endpoints para login, register y gestión de tokens.
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.schemas.usuario import (
    LoginRequest, LoginResponse, RegisterRequest,
    UsuarioResponse, UsuarioMe, TokenResponse,
    UsuarioChangePassword, UsuarioWithRelations
)
from app.services.usuario_service import UsuarioService
from app.services.auth_service import create_access_token, create_refresh_token
from app.models.usuario import Usuario
from app.config.settings import settings


router = APIRouter()
security = HTTPBearer()


@router.post("/login", response_model=LoginResponse)
async def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Iniciar sesión con username y contraseña.
    
    Retorna un token JWT de acceso y la información del usuario.
    
    Args:
        credentials: Username y contraseña
        
    Returns:
        Token de acceso y datos del usuario
        
    Raises:
        HTTP 401: Si las credenciales son inválidas
    """
    # Autenticar usuario
    usuario = UsuarioService.authenticate(
        db,
        username=credentials.username,
        password=credentials.password
    )
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Actualizar último acceso
    UsuarioService.update_last_access(db, usuario.id_usuario)
    
    # Crear token de acceso
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": usuario.username,
            "user_id": usuario.id_usuario,
            "rol_id": usuario.id_rol
        },
        expires_delta=access_token_expires
    )
    
    # Cargar relaciones para la respuesta
    usuario_completo = UsuarioService.get_by_id(db, usuario.id_usuario)
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # En segundos
        usuario=UsuarioWithRelations.from_orm(usuario_completo)
    )


@router.post("/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Registrar un nuevo usuario.
    
    Crea una cuenta de usuario básica. Los permisos y rol serán asignados
    por un administrador posteriormente.
    
    Args:
        user_data: Datos de registro del usuario
        
    Returns:
        Usuario creado
        
    Raises:
        HTTP 400: Si el username o email ya están en uso
    """
    from app.schemas.usuario import UsuarioCreate
    
    # Por defecto, asignar rol básico (ID 2 = "usuario" o similar)
    # Deberás ajustar esto según tu sistema de roles
    DEFAULT_ROL_ID = 2  # Ajustar según tu configuración
    
    # Convertir RegisterRequest a UsuarioCreate
    usuario_create = UsuarioCreate(
        username=user_data.username,
        password=user_data.password,
        nombre_completo=user_data.nombre_completo,
        email=user_data.email,
        telefono=user_data.telefono,
        id_rol=DEFAULT_ROL_ID,
        id_usuario_creacion=1,  # Usuario del sistema
        activo=True
    )
    
    # Crear usuario
    nuevo_usuario = UsuarioService.create(db, usuario_create)
    
    return UsuarioResponse.from_orm(nuevo_usuario)


@router.get("/me", response_model=UsuarioMe)
async def get_current_user_info(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener información del usuario autenticado actual.
    
    Incluye datos del perfil, rol y permisos.
    
    Returns:
        Información completa del usuario actual
        
    Raises:
        HTTP 401: Si no está autenticado
    """
    # Cargar usuario completo con relaciones
    usuario_completo = UsuarioService.get_by_id(db, current_user.id_usuario)
    
    # Construir respuesta con permisos
    usuario_data = UsuarioWithRelations.from_orm(usuario_completo).model_dump()
    
    # Agregar permisos del rol
    permisos = {}
    if usuario_completo.rol and usuario_completo.rol.permisos:
        permisos = usuario_completo.rol.permisos
    
    usuario_data['permisos'] = permisos
    
    return UsuarioMe(**usuario_data)


@router.post("/change-password", response_model=dict)
async def change_password(
    password_data: UsuarioChangePassword,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cambiar la contraseña del usuario actual.
    
    Args:
        password_data: Contraseña actual, nueva y confirmación
        
    Returns:
        Mensaje de éxito
        
    Raises:
        HTTP 400: Si las contraseñas no coinciden o la actual es incorrecta
    """
    # Validar que las contraseñas nuevas coincidan
    if password_data.password_nueva != password_data.password_confirmacion:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Las contraseñas nuevas no coinciden"
        )
    
    # Cambiar contraseña
    UsuarioService.change_password(
        db,
        usuario_id=current_user.id_usuario,
        current_password=password_data.password_actual,
        new_password=password_data.password_nueva
    )
    
    return {"message": "Contraseña actualizada exitosamente"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Refrescar el token de acceso.
    
    Genera un nuevo token de acceso para extender la sesión.
    
    Returns:
        Nuevo token de acceso
        
    Raises:
        HTTP 401: Si el token actual es inválido
    """
    # Crear nuevo token de acceso
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": current_user.username,
            "user_id": current_user.id_usuario,
            "rol_id": current_user.id_rol
        },
        expires_delta=access_token_expires
    )
    
    # Actualizar último acceso
    UsuarioService.update_last_access(db, current_user.id_usuario)
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer"
    )


@router.post("/logout", response_model=dict)
async def logout(
    current_user: Usuario = Depends(get_current_user)
):
    """
    Cerrar sesión.
    
    Nota: Con JWT, el logout real se maneja en el cliente eliminando el token.
    Este endpoint es principalmente informativo.
    
    Returns:
        Mensaje de confirmación
    """
    return {
        "message": "Sesión cerrada exitosamente",
        "detail": "Elimina el token del cliente para completar el logout"
    }
