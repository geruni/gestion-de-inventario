"""
Endpoints de Gestión de Usuarios.

Este módulo contiene los endpoints CRUD para administración de usuarios.
Solo accesible para administradores.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user, get_current_active_user, require_role
from app.schemas.usuario import (
    UsuarioCreate, UsuarioUpdate, UsuarioResponse,
    UsuarioWithRelations, UsuarioListResponse
)
from app.services.usuario_service import UsuarioService
from app.models.usuario import Usuario


router = APIRouter()


@router.get("/", response_model=UsuarioListResponse)
async def list_usuarios(
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(20, ge=1, le=100, description="Cantidad de registros"),
    activo: Optional[bool] = Query(None, description="Filtrar por estado activo"),
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Listar todos los usuarios con paginación.

    Solo accesible para administradores.

    Args:
        skip: Número de registros a saltar (paginación)
        limit: Cantidad máxima de registros a retornar
        activo: Filtrar por estado activo/inactivo

    Returns:
        Lista paginada de usuarios
    """
    usuarios = UsuarioService.get_all(db, skip=skip, limit=limit, activo=activo)

    # Contar total para paginación
    total = UsuarioService.count(db, activo=activo)
    total_pages = (total + limit - 1) // limit
    current_page = (skip // limit) + 1

    return UsuarioListResponse(
        items=[UsuarioResponse.model_validate(u) for u in usuarios],
        total=total,
        page=current_page,
        page_size=limit,
        total_pages=total_pages
    )


@router.get("/{usuario_id}", response_model=UsuarioWithRelations)
async def get_usuario(
    usuario_id: int,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Obtener un usuario específico por ID.

    Solo accesible para administradores.

    Args:
        usuario_id: ID del usuario a consultar

    Returns:
        Datos del usuario con sus relaciones

    Raises:
        HTTP 404: Si el usuario no existe
    """
    usuario = UsuarioService.get_by_id(db, usuario_id)

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )

    return UsuarioWithRelations.model_validate(usuario)


@router.post("/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def create_usuario(
    usuario_data: UsuarioCreate,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo usuario.

    Solo accesible para administradores.

    Args:
        usuario_data: Datos del nuevo usuario

    Returns:
        Usuario creado

    Raises:
        HTTP 400: Si el username o email ya están en uso
    """
    # Establecer el usuario que crea
    usuario_data_dict = usuario_data.model_dump()
    usuario_data_dict['id_usuario_creacion'] = current_user.id_usuario

    # Reconstruir el objeto con el id_usuario_creacion actualizado
    usuario_create = UsuarioCreate(**usuario_data_dict)

    nuevo_usuario = UsuarioService.create(db, usuario_create)

    return UsuarioResponse.model_validate(nuevo_usuario)


@router.put("/{usuario_id}", response_model=UsuarioResponse)
async def update_usuario(
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Actualizar un usuario existente.

    Solo accesible para administradores.

    Args:
        usuario_id: ID del usuario a actualizar
        usuario_data: Datos a actualizar

    Returns:
        Usuario actualizado

    Raises:
        HTTP 404: Si el usuario no existe
    """
    usuario_actualizado = UsuarioService.update(db, usuario_id, usuario_data)

    return UsuarioResponse.model_validate(usuario_actualizado)


@router.delete("/{usuario_id}", response_model=dict)
async def delete_usuario(
    usuario_id: int,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Eliminar (desactivar) un usuario.

    Realiza un soft delete, marcando al usuario como inactivo.
    Solo accesible para administradores.

    Args:
        usuario_id: ID del usuario a eliminar

    Returns:
        Mensaje de confirmación

    Raises:
        HTTP 404: Si el usuario no existe
        HTTP 400: Si se intenta eliminar al propio usuario
    """
    # Evitar auto-eliminación
    if usuario_id == current_user.id_usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes eliminar tu propio usuario"
        )

    UsuarioService.delete(db, usuario_id)

    return {
        "message": "Usuario eliminado exitosamente",
        "id_usuario": usuario_id
    }


@router.post("/{usuario_id}/activar", response_model=UsuarioResponse)
async def activar_usuario(
    usuario_id: int,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Reactivar un usuario previamente desactivado.

    Solo accesible para administradores.

    Args:
        usuario_id: ID del usuario a activar

    Returns:
        Usuario activado

    Raises:
        HTTP 404: Si el usuario no existe
    """
    usuario = UsuarioService.get_by_id(db, usuario_id)

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )

    usuario_activado = UsuarioService.activate(db, usuario_id)

    return UsuarioResponse.model_validate(usuario_activado)


@router.post("/{usuario_id}/reset-password", response_model=dict)
async def reset_password(
    usuario_id: int,
    current_user: Usuario = Depends(require_role(["ADMINISTRADOR"])),
    db: Session = Depends(get_db)
):
    """
    Restablecer la contraseña de un usuario a un valor temporal.

    Solo accesible para administradores.
    El usuario deberá cambiar su contraseña en el próximo login.

    Args:
        usuario_id: ID del usuario

    Returns:
        Nueva contraseña temporal

    Raises:
        HTTP 404: Si el usuario no existe
    """
    usuario = UsuarioService.get_by_id(db, usuario_id)

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )

    # Generar contraseña temporal
    temp_password = UsuarioService.reset_password(db, usuario_id)

    return {
        "message": "Contraseña restablecida exitosamente",
        "temp_password": temp_password,
        "detail": "El usuario debe cambiar esta contraseña en su próximo login"
    }
