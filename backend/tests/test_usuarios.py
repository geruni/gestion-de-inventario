"""
Tests para endpoints de gestión de usuarios (CRUD).

Este módulo prueba las operaciones CRUD de usuarios que requieren rol de admin.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.usuario import Usuario
from app.models.catalogo import Rol


class TestListUsuarios:
    """Tests para listar usuarios"""

    def test_list_usuarios_as_admin(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_admin_user: Usuario
    ):
        """Test listar usuarios como admin"""
        response = client.get(
            "/api/v1/usuarios/",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data
        assert len(data["items"]) >= 1

    def test_list_usuarios_as_vendedor(
        self,
        client: TestClient,
        vendedor_auth_headers: dict
    ):
        """Test que vendedor no puede listar usuarios"""
        response = client.get(
            "/api/v1/usuarios/",
            headers=vendedor_auth_headers
        )

        assert response.status_code == 403
        assert "rol" in response.json()["detail"].lower()

    def test_list_usuarios_unauthenticated(self, client: TestClient):
        """Test listar usuarios sin autenticación"""
        response = client.get("/api/v1/usuarios/")

        assert response.status_code == 403

    def test_list_usuarios_pagination(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        db: Session,
        test_rol: Rol,
        test_admin_user: Usuario
    ):
        """Test paginación de usuarios"""
        # Crear usuarios adicionales
        from datetime import datetime
        from app.services.auth_service import get_password_hash

        for i in range(5):
            usuario = Usuario(
                username=f"user_test_{i}",
                password_hash=get_password_hash("Test123!"),
                nombre_completo=f"Usuario Test {i}",
                email=f"user{i}@test.com",
                id_rol=test_rol.id_rol,
                activo=True,
                id_usuario_creacion=1,
                fecha_creacion=datetime.now()
            )
            db.add(usuario)
        db.commit()

        # Primera página
        response = client.get(
            "/api/v1/usuarios/?skip=0&limit=3",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3
        assert data["page"] == 1

    def test_list_usuarios_filter_activo(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        db: Session,
        test_admin_user: Usuario
    ):
        """Test filtrar usuarios por estado activo"""
        response = client.get(
            "/api/v1/usuarios/?activo=true",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        for item in data["items"]:
            assert item["activo"] is True


class TestGetUsuario:
    """Tests para obtener un usuario por ID"""

    def test_get_usuario_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_admin_user: Usuario
    ):
        """Test obtener usuario existente"""
        response = client.get(
            f"/api/v1/usuarios/{test_admin_user.id_usuario}",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id_usuario"] == test_admin_user.id_usuario
        assert data["username"] == test_admin_user.username

    def test_get_usuario_not_found(
        self,
        client: TestClient,
        admin_auth_headers: dict
    ):
        """Test obtener usuario inexistente"""
        response = client.get(
            "/api/v1/usuarios/99999",
            headers=admin_auth_headers
        )

        assert response.status_code == 404
        assert "no encontrado" in response.json()["detail"]

    def test_get_usuario_as_vendedor(
        self,
        client: TestClient,
        vendedor_auth_headers: dict,
        test_admin_user: Usuario
    ):
        """Test que vendedor no puede obtener usuarios"""
        response = client.get(
            f"/api/v1/usuarios/{test_admin_user.id_usuario}",
            headers=vendedor_auth_headers
        )

        assert response.status_code == 403


class TestCreateUsuario:
    """Tests para crear usuarios"""

    def test_create_usuario_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_rol: Rol
    ):
        """Test crear usuario exitosamente"""
        response = client.post(
            "/api/v1/usuarios/",
            headers=admin_auth_headers,
            json={
                "username": "nuevo_user",
                "password": "Password123!",
                "nombre_completo": "Nuevo Usuario",
                "email": "nuevo@test.com",
                "telefono": "123456789",
                "id_rol": test_rol.id_rol,
                "activo": True,
                "id_usuario_creacion": 1
            }
        )

        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "nuevo_user"
        assert data["nombre_completo"] == "Nuevo Usuario"
        assert data["email"] == "nuevo@test.com"

    def test_create_usuario_duplicate_username(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_admin_user: Usuario,
        test_rol: Rol
    ):
        """Test crear usuario con username duplicado"""
        response = client.post(
            "/api/v1/usuarios/",
            headers=admin_auth_headers,
            json={
                "username": "admin_test",  # Ya existe
                "password": "Password123!",
                "nombre_completo": "Usuario Duplicado",
                "email": "duplicado@test.com",
                "id_rol": test_rol.id_rol,
                "activo": True,
                "id_usuario_creacion": 1
            }
        )

        assert response.status_code == 400
        assert "ya está en uso" in response.json()["detail"]

    def test_create_usuario_duplicate_email(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_admin_user: Usuario,
        test_rol: Rol
    ):
        """Test crear usuario con email duplicado"""
        response = client.post(
            "/api/v1/usuarios/",
            headers=admin_auth_headers,
            json={
                "username": "otro_user",
                "password": "Password123!",
                "nombre_completo": "Usuario Email Dup",
                "email": "admin@test.com",  # Ya existe
                "id_rol": test_rol.id_rol,
                "activo": True,
                "id_usuario_creacion": 1
            }
        )

        assert response.status_code == 400
        assert "ya está en uso" in response.json()["detail"]

    def test_create_usuario_weak_password(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_rol: Rol
    ):
        """Test crear usuario con contraseña débil"""
        response = client.post(
            "/api/v1/usuarios/",
            headers=admin_auth_headers,
            json={
                "username": "weak_user",
                "password": "weak",  # Sin mayúsculas, números
                "nombre_completo": "Usuario Débil",
                "email": "weak@test.com",
                "id_rol": test_rol.id_rol,
                "activo": True,
                "id_usuario_creacion": 1
            }
        )

        assert response.status_code == 422

    def test_create_usuario_as_vendedor(
        self,
        client: TestClient,
        vendedor_auth_headers: dict,
        test_rol: Rol
    ):
        """Test que vendedor no puede crear usuarios"""
        response = client.post(
            "/api/v1/usuarios/",
            headers=vendedor_auth_headers,
            json={
                "username": "forbidden_user",
                "password": "Password123!",
                "nombre_completo": "Usuario Prohibido",
                "email": "forbidden@test.com",
                "id_rol": test_rol.id_rol,
                "activo": True,
                "id_usuario_creacion": 1
            }
        )

        assert response.status_code == 403


class TestUpdateUsuario:
    """Tests para actualizar usuarios"""

    def test_update_usuario_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_vendedor_user: Usuario
    ):
        """Test actualizar usuario exitosamente"""
        response = client.put(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}",
            headers=admin_auth_headers,
            json={
                "nombre_completo": "Nombre Actualizado",
                "telefono": "999888777"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["nombre_completo"] == "Nombre Actualizado"
        assert data["telefono"] == "999888777"

    def test_update_usuario_not_found(
        self,
        client: TestClient,
        admin_auth_headers: dict
    ):
        """Test actualizar usuario inexistente"""
        response = client.put(
            "/api/v1/usuarios/99999",
            headers=admin_auth_headers,
            json={
                "nombre_completo": "No existe"
            }
        )

        assert response.status_code == 404

    def test_update_usuario_partial(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_vendedor_user: Usuario
    ):
        """Test actualización parcial (solo algunos campos)"""
        original_email = test_vendedor_user.email

        response = client.put(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}",
            headers=admin_auth_headers,
            json={
                "telefono": "111222333"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["telefono"] == "111222333"
        # El email no debería cambiar
        assert data["email"] == original_email


class TestDeleteUsuario:
    """Tests para eliminar (desactivar) usuarios"""

    def test_delete_usuario_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_vendedor_user: Usuario
    ):
        """Test eliminar usuario exitosamente"""
        response = client.delete(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        assert "eliminado" in response.json()["message"].lower()

        # Verificar que el usuario está inactivo
        get_response = client.get(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}",
            headers=admin_auth_headers
        )
        assert get_response.json()["activo"] is False

    def test_delete_usuario_not_found(
        self,
        client: TestClient,
        admin_auth_headers: dict
    ):
        """Test eliminar usuario inexistente"""
        response = client.delete(
            "/api/v1/usuarios/99999",
            headers=admin_auth_headers
        )

        assert response.status_code == 404

    def test_delete_self(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_admin_user: Usuario
    ):
        """Test que no se puede auto-eliminar"""
        response = client.delete(
            f"/api/v1/usuarios/{test_admin_user.id_usuario}",
            headers=admin_auth_headers
        )

        assert response.status_code == 400
        assert "propio" in response.json()["detail"].lower()


class TestActivarUsuario:
    """Tests para reactivar usuarios"""

    def test_activar_usuario_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_vendedor_user: Usuario,
        db: Session
    ):
        """Test reactivar usuario desactivado"""
        # Primero desactivar
        test_vendedor_user.activo = False
        db.commit()

        response = client.post(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}/activar",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        assert response.json()["activo"] is True

    def test_activar_usuario_not_found(
        self,
        client: TestClient,
        admin_auth_headers: dict
    ):
        """Test reactivar usuario inexistente"""
        response = client.post(
            "/api/v1/usuarios/99999/activar",
            headers=admin_auth_headers
        )

        assert response.status_code == 404


class TestResetPassword:
    """Tests para restablecer contraseña"""

    def test_reset_password_success(
        self,
        client: TestClient,
        admin_auth_headers: dict,
        test_vendedor_user: Usuario
    ):
        """Test restablecer contraseña exitosamente"""
        response = client.post(
            f"/api/v1/usuarios/{test_vendedor_user.id_usuario}/reset-password",
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "temp_password" in data
        assert len(data["temp_password"]) >= 8

        # Verificar que se puede hacer login con la nueva contraseña
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "username": test_vendedor_user.username,
                "password": data["temp_password"]
            }
        )
        assert login_response.status_code == 200

    def test_reset_password_not_found(
        self,
        client: TestClient,
        admin_auth_headers: dict
    ):
        """Test restablecer contraseña de usuario inexistente"""
        response = client.post(
            "/api/v1/usuarios/99999/reset-password",
            headers=admin_auth_headers
        )

        assert response.status_code == 404

    def test_reset_password_as_vendedor(
        self,
        client: TestClient,
        vendedor_auth_headers: dict,
        test_admin_user: Usuario
    ):
        """Test que vendedor no puede restablecer contraseñas"""
        response = client.post(
            f"/api/v1/usuarios/{test_admin_user.id_usuario}/reset-password",
            headers=vendedor_auth_headers
        )

        assert response.status_code == 403
