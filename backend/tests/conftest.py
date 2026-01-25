"""
Configuración de pytest y fixtures para testing.

Este módulo provee fixtures reutilizables para todos los tests.
"""

import pytest
from typing import Generator, Dict, Any
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.config.database import get_db
from app.models.base import Base
from app.models.catalogo import Rol, Sucursal
from app.models.usuario import Usuario
from app.services.auth_service import get_password_hash, create_access_token


# Base de datos en memoria para testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db() -> Generator[Session, None, None]:
    """Override de get_db para testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override de la dependencia de base de datos
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """
    Fixture que provee una sesión de base de datos limpia para cada test.
    """
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Limpiar tablas después del test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db: Session) -> Generator[TestClient, None, None]:
    """
    Fixture que provee un cliente de prueba para la API.
    """
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="function")
def test_rol(db: Session) -> Rol:
    """
    Fixture que crea un rol de administrador para testing.
    """
    rol = Rol(
        nombre="ADMINISTRADOR",
        descripcion="Rol de administrador para testing",
        permisos={
            "usuarios": {"crear": True, "modificar": True, "eliminar": True, "listar": True},
            "productos": {"crear": True, "modificar": True, "eliminar": True, "listar": True},
            "ventas": {"crear": True, "modificar": True, "anular": True},
            "inventario": {"ajustar": True, "consultar": True},
            "reportes": {"todos": True}
        },
        activo=True
    )
    db.add(rol)
    db.commit()
    db.refresh(rol)
    return rol


@pytest.fixture(scope="function")
def test_rol_vendedor(db: Session) -> Rol:
    """
    Fixture que crea un rol de vendedor para testing.
    """
    rol = Rol(
        nombre="VENDEDOR",
        descripcion="Rol de vendedor para testing",
        permisos={
            "ventas": {"crear": True},
            "inventario": {"consultar": True}
        },
        activo=True
    )
    db.add(rol)
    db.commit()
    db.refresh(rol)
    return rol


@pytest.fixture(scope="function")
def test_sucursal(db: Session) -> Sucursal:
    """
    Fixture que crea una sucursal para testing.
    """
    from datetime import date

    sucursal = Sucursal(
        codigo_sucursal="SUC001",
        nombre="Sucursal Principal",
        direccion="Av. Principal 123",
        telefono="123456789",
        fecha_apertura=date(2024, 1, 1),
        activo=True,
        id_usuario_creacion=1
    )
    db.add(sucursal)
    db.commit()
    db.refresh(sucursal)
    return sucursal


@pytest.fixture(scope="function")
def test_admin_user(db: Session, test_rol: Rol, test_sucursal: Sucursal) -> Usuario:
    """
    Fixture que crea un usuario administrador para testing.
    """
    from datetime import datetime

    usuario = Usuario(
        username="admin_test",
        password_hash=get_password_hash("Admin123!"),
        nombre_completo="Administrador de Prueba",
        email="admin@test.com",
        telefono="987654321",
        id_rol=test_rol.id_rol,
        id_sucursal_asignada=test_sucursal.id_sucursal,
        activo=True,
        id_usuario_creacion=1,
        fecha_creacion=datetime.now()
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@pytest.fixture(scope="function")
def test_vendedor_user(db: Session, test_rol_vendedor: Rol, test_sucursal: Sucursal) -> Usuario:
    """
    Fixture que crea un usuario vendedor para testing.
    """
    from datetime import datetime

    usuario = Usuario(
        username="vendedor_test",
        password_hash=get_password_hash("Vendedor123!"),
        nombre_completo="Vendedor de Prueba",
        email="vendedor@test.com",
        telefono="123123123",
        id_rol=test_rol_vendedor.id_rol,
        id_sucursal_asignada=test_sucursal.id_sucursal,
        activo=True,
        id_usuario_creacion=1,
        fecha_creacion=datetime.now()
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@pytest.fixture(scope="function")
def admin_token(test_admin_user: Usuario) -> str:
    """
    Fixture que genera un token JWT para el usuario admin.
    """
    token = create_access_token(
        data={
            "sub": test_admin_user.username,
            "user_id": test_admin_user.id_usuario,
            "rol_id": test_admin_user.id_rol
        }
    )
    return token


@pytest.fixture(scope="function")
def vendedor_token(test_vendedor_user: Usuario) -> str:
    """
    Fixture que genera un token JWT para el usuario vendedor.
    """
    token = create_access_token(
        data={
            "sub": test_vendedor_user.username,
            "user_id": test_vendedor_user.id_usuario,
            "rol_id": test_vendedor_user.id_rol
        }
    )
    return token


@pytest.fixture(scope="function")
def admin_auth_headers(admin_token: str) -> Dict[str, str]:
    """
    Fixture que provee headers de autenticación para admin.
    """
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture(scope="function")
def vendedor_auth_headers(vendedor_token: str) -> Dict[str, str]:
    """
    Fixture que provee headers de autenticación para vendedor.
    """
    return {"Authorization": f"Bearer {vendedor_token}"}


@pytest.fixture(scope="function")
def sample_usuario_data(test_rol: Rol) -> Dict[str, Any]:
    """
    Fixture que provee datos de ejemplo para crear un usuario.
    """
    return {
        "username": "nuevo_usuario",
        "password": "Password123!",
        "nombre_completo": "Usuario Nuevo de Prueba",
        "email": "nuevo@test.com",
        "telefono": "555555555",
        "id_rol": test_rol.id_rol,
        "activo": True,
        "id_usuario_creacion": 1
    }
