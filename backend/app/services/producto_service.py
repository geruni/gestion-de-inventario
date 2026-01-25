"""
Servicio de lógica de negocio para Productos.

Este módulo contiene toda la lógica de negocio relacionada con productos.
"""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status

from app.models import Producto
from app.schemas.producto import ProductoCreate, ProductoUpdate


class ProductoService:
    """Servicio para gestión de productos"""
    
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        activo: Optional[bool] = None
    ) -> List[Producto]:
        """
        Obtener lista de productos con paginación.
        
        Args:
            db: Sesión de base de datos
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            activo: Filtrar por estado activo/inactivo
            
        Returns:
            Lista de productos
        """
        query = db.query(Producto).options(
            joinedload(Producto.clase),
            joinedload(Producto.marca)
        )
        
        if activo is not None:
            query = query.filter(Producto.activo == activo)
        
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_id(db: Session, producto_id: int) -> Optional[Producto]:
        """
        Obtener producto por ID.
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto
            
        Returns:
            Producto si existe, None en caso contrario
        """
        return db.query(Producto).options(
            joinedload(Producto.clase),
            joinedload(Producto.marca),
            joinedload(Producto.variantes)
        ).filter(Producto.id_producto == producto_id).first()
    
    @staticmethod
    def get_by_codigo(db: Session, codigo: str) -> Optional[Producto]:
        """
        Obtener producto por código.
        
        Args:
            db: Sesión de base de datos
            codigo: Código del producto
            
        Returns:
            Producto si existe, None en caso contrario
        """
        return db.query(Producto).filter(
            Producto.codigo_producto == codigo
        ).first()
    
    @staticmethod
    def create(db: Session, producto: ProductoCreate) -> Producto:
        """
        Crear un nuevo producto.
        
        Args:
            db: Sesión de base de datos
            producto: Datos del producto a crear
            
        Returns:
            Producto creado
            
        Raises:
            HTTPException: Si el código ya existe
        """
        # Verificar que el código no exista
        existing = ProductoService.get_by_codigo(db, producto.codigo_producto)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un producto con el código: {producto.codigo_producto}"
            )
        
        # Crear producto
        db_producto = Producto(
            **producto.model_dump(exclude={'id_usuario_modificacion'}),
            id_usuario_modificacion=producto.id_usuario_creacion
        )
        
        db.add(db_producto)
        db.commit()
        db.refresh(db_producto)
        
        return db_producto
    
    @staticmethod
    def update(
        db: Session,
        producto_id: int,
        producto_update: ProductoUpdate
    ) -> Producto:
        """
        Actualizar un producto existente.
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto a actualizar
            producto_update: Datos a actualizar
            
        Returns:
            Producto actualizado
            
        Raises:
            HTTPException: Si el producto no existe
        """
        db_producto = ProductoService.get_by_id(db, producto_id)
        
        if not db_producto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto con ID {producto_id} no encontrado"
            )
        
        # Actualizar solo los campos proporcionados
        update_data = producto_update.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_producto, field, value)
        
        db.commit()
        db.refresh(db_producto)
        
        return db_producto
    
    @staticmethod
    def delete(db: Session, producto_id: int, user_id: int) -> Producto:
        """
        Soft delete de un producto.
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto a eliminar
            user_id: ID del usuario que realiza la acción
            
        Returns:
            Producto desactivado
            
        Raises:
            HTTPException: Si el producto no existe
        """
        db_producto = ProductoService.get_by_id(db, producto_id)
        
        if not db_producto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto con ID {producto_id} no encontrado"
            )
        
        # Soft delete
        db_producto.activo = False
        db_producto.id_usuario_modificacion = user_id
        
        db.commit()
        db.refresh(db_producto)
        
        return db_producto
    
    @staticmethod
    def search(
        db: Session,
        query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Producto]:
        """
        Buscar productos por nombre o código.
        
        Args:
            db: Sesión de base de datos
            query: Término de búsqueda
            skip: Número de registros a saltar
            limit: Número máximo de registros
            
        Returns:
            Lista de productos que coinciden
        """
        search_pattern = f"%{query}%"
        
        return db.query(Producto).filter(
            (Producto.nombre.ilike(search_pattern)) |
            (Producto.codigo_producto.ilike(search_pattern))
        ).offset(skip).limit(limit).all()
