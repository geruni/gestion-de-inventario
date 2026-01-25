"""
Servicio de lógica de negocio para Usuarios.

Este módulo contiene toda la lógica de negocio relacionada con usuarios.
"""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status

from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate
from app.services.auth_service import get_password_hash, verify_password


class UsuarioService:
    """Servicio para gestión de usuarios"""
    
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        activo: Optional[bool] = None
    ) -> List[Usuario]:
        """Obtener lista de usuarios con paginación"""
        query = db.query(Usuario).options(
            joinedload(Usuario.rol),
            joinedload(Usuario.sucursal_asignada)
        )
        
        if activo is not None:
            query = query.filter(Usuario.activo == activo)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_id(db: Session, usuario_id: int) -> Optional[Usuario]:
        """Obtener usuario por ID"""
        return db.query(Usuario).options(
            joinedload(Usuario.rol),
            joinedload(Usuario.sucursal_asignada)
        ).filter(Usuario.id_usuario == usuario_id).first()
    
    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[Usuario]:
        """Obtener usuario por username"""
        return db.query(Usuario).filter(
            Usuario.username == username
        ).first()
    
    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[Usuario]:
        """Obtener usuario por email"""
        return db.query(Usuario).filter(
            Usuario.email == email
        ).first()
    
    @staticmethod
    def create(db: Session, usuario: UsuarioCreate) -> Usuario:
        """
        Crear un nuevo usuario.
        
        Args:
            db: Sesión de base de datos
            usuario: Datos del usuario a crear
            
        Returns:
            Usuario creado
            
        Raises:
            HTTPException: Si el username o email ya existen
        """
        # Verificar que el username no exista
        existing_username = UsuarioService.get_by_username(db, usuario.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El username '{usuario.username}' ya está en uso"
            )
        
        # Verificar que el email no exista (si se proporciona)
        if usuario.email:
            existing_email = UsuarioService.get_by_email(db, usuario.email)
            if existing_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El email '{usuario.email}' ya está en uso"
                )
        
        # Hashear la contraseña
        hashed_password = get_password_hash(usuario.password)
        
        # Crear usuario
        usuario_data = usuario.model_dump(exclude={'password'})
        db_usuario = Usuario(
            **usuario_data,
            password_hash=hashed_password
        )
        
        db.add(db_usuario)
        db.commit()
        db.refresh(db_usuario)
        
        return db_usuario
    
    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> Optional[Usuario]:
        """
        Autenticar usuario con username y contraseña.
        
        Args:
            db: Sesión de base de datos
            username: Username del usuario
            password: Contraseña en texto plano
            
        Returns:
            Usuario si las credenciales son válidas, None en caso contrario
        """
        usuario = UsuarioService.get_by_username(db, username)
        
        if not usuario:
            return None
        
        if not verify_password(password, usuario.password_hash):
            return None
        
        if not usuario.activo:
            return None
        
        return usuario
    
    @staticmethod
    def update(
        db: Session,
        usuario_id: int,
        usuario_update: UsuarioUpdate
    ) -> Usuario:
        """Actualizar un usuario existente"""
        db_usuario = UsuarioService.get_by_id(db, usuario_id)
        
        if not db_usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Usuario con ID {usuario_id} no encontrado"
            )
        
        # Actualizar solo los campos proporcionados
        update_data = usuario_update.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_usuario, field, value)
        
        db.commit()
        db.refresh(db_usuario)
        
        return db_usuario
    
    @staticmethod
    def change_password(
        db: Session,
        usuario_id: int,
        current_password: str,
        new_password: str
    ) -> Usuario:
        """
        Cambiar la contraseña de un usuario.
        
        Args:
            db: Sesión de base de datos
            usuario_id: ID del usuario
            current_password: Contraseña actual
            new_password: Nueva contraseña
            
        Returns:
            Usuario actualizado
            
        Raises:
            HTTPException: Si la contraseña actual es incorrecta
        """
        db_usuario = UsuarioService.get_by_id(db, usuario_id)
        
        if not db_usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        
        # Verificar contraseña actual
        if not verify_password(current_password, db_usuario.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contraseña actual incorrecta"
            )
        
        # Actualizar contraseña
        db_usuario.password_hash = get_password_hash(new_password)
        
        db.commit()
        db.refresh(db_usuario)
        
        return db_usuario
    
    @staticmethod
    def delete(db: Session, usuario_id: int) -> Usuario:
        """Soft delete de un usuario"""
        db_usuario = UsuarioService.get_by_id(db, usuario_id)
        
        if not db_usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Usuario con ID {usuario_id} no encontrado"
            )
        
        # Soft delete
        db_usuario.activo = False
        
        db.commit()
        db.refresh(db_usuario)
        
        return db_usuario
    
    @staticmethod
    def update_last_access(db: Session, usuario_id: int):
        """Actualizar el tiempo de último acceso del usuario"""
        from datetime import datetime

        db_usuario = UsuarioService.get_by_id(db, usuario_id)
        if db_usuario:
            db_usuario.ultimo_acceso = datetime.now()
            db.commit()

    @staticmethod
    def count(db: Session, activo: Optional[bool] = None) -> int:
        """Contar el total de usuarios con filtro opcional"""
        query = db.query(Usuario)

        if activo is not None:
            query = query.filter(Usuario.activo == activo)

        return query.count()

    @staticmethod
    def activate(db: Session, usuario_id: int) -> Usuario:
        """Reactivar un usuario desactivado"""
        db_usuario = UsuarioService.get_by_id(db, usuario_id)

        if not db_usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Usuario con ID {usuario_id} no encontrado"
            )

        db_usuario.activo = True

        db.commit()
        db.refresh(db_usuario)

        return db_usuario

    @staticmethod
    def reset_password(db: Session, usuario_id: int) -> str:
        """
        Restablecer la contraseña de un usuario a un valor temporal.

        Args:
            db: Sesión de base de datos
            usuario_id: ID del usuario

        Returns:
            Nueva contraseña temporal
        """
        import secrets
        import string

        db_usuario = UsuarioService.get_by_id(db, usuario_id)

        if not db_usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )

        # Generar contraseña temporal segura
        alphabet = string.ascii_letters + string.digits
        temp_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        # Asegurar que tenga al menos una mayúscula, minúscula y número
        temp_password = 'Tmp' + temp_password + '1'

        # Actualizar contraseña
        db_usuario.password_hash = get_password_hash(temp_password)

        db.commit()

        return temp_password
