"""
Script para probar la conexión a PostgreSQL.

Este script verifica que la conexión a la base de datos esté configurada
correctamente antes de ejecutar la aplicación principal.
"""

import sys
from pathlib import Path

# Agregar el directorio padre al path para importar app
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config.database import engine
from app.config.settings import settings
from sqlalchemy import text


def test_database_connection():
    """
    Probar la conexión a la base de datos.
    
    Returns:
        bool: True si la conexión es exitosa, False en caso contrario.
    """
    print("=" * 70)
    print("🔍 PROBANDO CONEXIÓN A POSTGRESQL")
    print("=" * 70)
    print()
    
    # Mostrar configuración (sin mostrar contraseña completa)
    db_url = settings.DATABASE_URL
    # Ocultar contraseña en el display
    if '@' in db_url:
        parts = db_url.split('@')
        user_pass = parts[0].split('://')[-1]
        if ':' in user_pass:
            user = user_pass.split(':')[0]
            display_url = f"postgresql://{user}:****@{parts[1]}"
        else:
            display_url = db_url
    else:
        display_url = db_url
    
    print(f"📊 Base de datos: {display_url}")
    print()
    
    try:
        # Intentar conectar
        print("⏳ Conectando a PostgreSQL...")
        with engine.connect() as connection:
            # Ejecutar query simple
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            
            print("✅ ¡CONEXIÓN EXITOSA!")
            print()
            print(f"📌 Versión de PostgreSQL:")
            print(f"   {version}")
            print()
            
            # Verificar base de datos actual
            result = connection.execute(text("SELECT current_database()"))
            current_db = result.fetchone()[0]
            print(f"🗄️  Base de datos actual: {current_db}")
            
            # Verificar usuario actual
            result = connection.execute(text("SELECT current_user"))
            current_user = result.fetchone()[0]
            print(f"👤 Usuario conectado: {current_user}")
            
            # Verificar tablas (si existen)
            result = connection.execute(text("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            table_count = result.fetchone()[0]
            print(f"📋 Número de tablas en schema public: {table_count}")
            
            print()
            print("=" * 70)
            print("✨ La base de datos está lista para usar!")
            print("=" * 70)
            
            return True
            
    except Exception as e:
        print("❌ ERROR DE CONEXIÓN")
        print()
        print(f"Tipo de error: {type(e).__name__}")
        print(f"Mensaje: {str(e)}")
        print()
        print("🔧 POSIBLES SOLUCIONES:")
        print()
        print("1. Verifica que PostgreSQL esté corriendo:")
        print("   - Windows: services.msc → postgresql-x64-XX")
        print()
        print("2. Verifica las credenciales en el archivo .env:")
        print("   - Usuario y contraseña correctos")
        print("   - Nombre de base de datos correcto")
        print()
        print("3. Verifica que la base de datos exista:")
        print("   - Abre pgAdmin")
        print("   - Verifica que 'inventario_db' esté creada")
        print()
        print("4. Verifica permisos del usuario:")
        print("   - El usuario debe tener permiso CONNECT")
        print("   - El usuario debe tener permiso en el schema public")
        print()
        print("=" * 70)
        
        return False


def show_sample_env():
    """Mostrar ejemplo de configuración .env"""
    print()
    print("📝 EJEMPLO DE ARCHIVO .env:")
    print()
    print("DATABASE_URL=postgresql://inventario_user:inventario_pass@localhost:5432/inventario_db")
    print("SECRET_KEY=tu-secret-key-aqui")
    print("API_V1_PREFIX=/api/v1")
    print("PROJECT_NAME=Sistema Inventario")
    print("ACCESS_TOKEN_EXPIRE_MINUTES=30")
    print('BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]')
    print()


if __name__ == "__main__":
    success = test_database_connection()
    
    if not success:
        show_sample_env()
        sys.exit(1)
    
    sys.exit(0)
