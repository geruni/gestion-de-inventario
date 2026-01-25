"""
Script para generar automáticamente el archivo .env con la configuración correcta.

Este script crea el archivo .env con tu configuración de PostgreSQL.
"""

import secrets
from pathlib import Path

# Ruta del archivo .env
backend_dir = Path(__file__).parent.parent
env_file = backend_dir / ".env"

# Generar una SECRET_KEY segura
secret_key = secrets.token_hex(32)

# Contenido del archivo .env
env_content = f"""# ============================================================================
# BASE DE DATOS
# ============================================================================
DATABASE_URL=postgresql://postgres:sql123@localhost:5433/sistema_inventario

# ============================================================================
# SEGURIDAD - JWT
# ============================================================================
SECRET_KEY={secret_key}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
REFRESH_TOKEN_EXPIRE_DAYS=7

# ============================================================================
# API
# ============================================================================
PROJECT_NAME=Sistema Inventario
API_VERSION=1.0.0
API_V1_PREFIX=/api/v1
API_DESCRIPTION=API REST para sistema de control de inventario híbrido

# ============================================================================
# SERVIDOR
# ============================================================================
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=true

# ============================================================================
# CORS
# ============================================================================
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000","http://127.0.0.1:5173"]
CORS_ALLOW_CREDENTIALS=true

# ============================================================================
# APLICACIÓN
# ============================================================================
LOG_LEVEL=INFO
TIMEZONE=America/Lima
DEFAULT_LANGUAGE=es

# ============================================================================
# ARCHIVOS
# ============================================================================
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=10

# ============================================================================
# PAGINACIÓN
# ============================================================================
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100

# ============================================================================
# USUARIO ADMINISTRADOR INICIAL
# ============================================================================
ADMIN_EMAIL=admin@inventario.com
ADMIN_PASSWORD=admin123
ADMIN_USERNAME=admin
"""

# Crear el archivo .env
try:
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("=" * 70)
    print("✅ ARCHIVO .env CREADO EXITOSAMENTE")
    print("=" * 70)
    print()
    print(f"📁 Ubicación: {env_file}")
    print()
    print("📋 Configuración:")
    print(f"   Base de datos: sistema_inventario")
    print(f"   Usuario:       postgres")
    print(f"   Puerto:        5433")
    print(f"   Host:          localhost")
    print()
    print(f"🔐 SECRET_KEY generada:")
    print(f"   {secret_key}")
    print()
    print("=" * 70)
    print("🎉 ¡Listo! Ya puedes ejecutar el backend")
    print("=" * 70)
    print()
    print("Siguiente paso:")
    print("  python scripts/test_connection.py")
    print()
    
except Exception as e:
    print(f"❌ Error al crear el archivo .env: {e}")
    print()
    print("Solución manual:")
    print(f"1. Crear un archivo llamado '.env' en: {backend_dir}")
    print("2. Copiar el contenido de .env.template")
