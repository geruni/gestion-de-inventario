"""
Script para crear el usuario administrador inicial y datos básicos.

Ejecutar una sola vez para inicializar la base de datos con datos necesarios.
"""

import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.config.database import SessionLocal, engine
from app.models import Base, Rol, FormaPago, Usuario
from app.services.auth_service import get_password_hash
from app.config.settings import settings


def create_roles(db: Session):
    """Crear roles básicos del sistema"""
    print("📋 Creando roles...")
    
    roles_data = [
        {
            "nombre": "admin",
            "descripcion": "Administrador del sistema con acceso completo",
            "permisos": {
                "productos": {"crear": True, "editar": True, "eliminar": True, "ver": True},
                "variantes": {"crear": True, "editar": True, "eliminar": True, "ver": True},
                "inventario": {"ajustar": True, "transferir": True, "ver": True},
                "ventas": {"crear": True, "anular": True, "ver": True},
                "compras": {"crear": True, "recibir": True, "anular": True, "ver": True},
                "usuarios": {"crear": True, "editar": True, "eliminar": True, "ver": True},
                "reportes": {"generar": True, "exportar": True}
            },
            "activo": True
        },
        {
            "nombre": "vendedor",
            "descripcion": "Vendedor con acceso a POS y consultas básicas",
            "permisos": {
                "productos": {"crear": False, "editar": False, "eliminar": False, "ver": True},
                "variantes": {"crear": False, "editar": False, "eliminar": False, "ver": True},
                "inventario": {"ajustar": False, "transferir": False, "ver": True},
                "ventas": {"crear": True, "anular": False, "ver": True},
                "compras": {"crear": False, "recibir": False, "anular": False, "ver": False},
                "usuarios": {"crear": False, "editar": False, "eliminar": False, "ver": False},
                "reportes": {"generar": False, "exportar": False}
            },
            "activo": True
        },
        {
            "nombre": "almacenero",
            "descripcion": "Encargado de almacén con gestión de inventario",
            "permisos": {
                "productos": {"crear": False, "editar": False, "eliminar": False, "ver": True},
                "variantes": {"crear": False, "editar": False, "eliminar": False, "ver": True},
                "inventario": {"ajustar": True, "transferir": True, "ver": True},
                "ventas": {"crear": False, "anular": False, "ver": False},
                "compras": {"crear": True, "recibir": True, "anular": False, "ver": True},
                "usuarios": {"crear": False, "editar": False, "eliminar": False, "ver": False},
                "reportes": {"generar": True, "exportar": False}
            },
            "activo": True
        }
    ]
    
    for rol_data in roles_data:
        existing = db.query(Rol).filter(Rol.nombre == rol_data["nombre"]).first()
        if not existing:
            rol = Rol(**rol_data)
            db.add(rol)
            print(f"  ✅ Rol '{rol_data['nombre']}' creado")
        else:
            print(f"  ℹ️  Rol '{rol_data['nombre']}' ya existe")
    
    db.commit()


def create_formas_pago(db: Session):
    """Crear formas de pago básicas"""
    print("\n💳 Creando formas de pago...")
    
    formas_pago_data = [
        {"nombre": "Efectivo", "descripcion": "Pago en efectivo"},
        {"nombre": "Tarjeta de Débito", "descripcion": "Pago con tarjeta de débito"},
        {"nombre": "Tarjeta de Crédito", "descripcion": "Pago con tarjeta de crédito"},
        {"nombre": "Transferencia Bancaria", "descripcion": "Pago por transferencia"},
        {"nombre": "Yape/Plin", "descripcion": "Pago con billetera digital"},
    ]
    
    for forma in formas_pago_data:
        existing = db.query(FormaPago).filter(FormaPago.nombre == forma["nombre"]).first()
        if not existing:
            forma_pago = FormaPago(**forma, activo=True)
            db.add(forma_pago)
            print(f"  ✅ Forma de pago '{forma['nombre']}' creada")
        else:
            print(f"  ℹ️  Forma de pago '{forma['nombre']}' ya existe")
    
    db.commit()


def create_admin_user(db: Session):
    """Crear usuario administrador inicial"""
    print("\n👤 Creando usuario administrador...")
    
    # Obtener ID del rol admin
    rol_admin = db.query(Rol).filter(Rol.nombre == "admin").first()
    
    if not rol_admin:
        print("  ❌ Error: Rol 'admin' no encontrado. Crea los roles primero.")
        return
    
    # Verificar si ya existe un admin
    existing_admin = db.query(Usuario).filter(Usuario.username == settings.ADMIN_USERNAME).first()
    
    if existing_admin:
        print(f"  ℹ️  Usuario '{settings.ADMIN_USERNAME}' ya existe")
        return
    
    # Crear usuario administrador
    admin_user = Usuario(
        username=settings.ADMIN_USERNAME,
        password_hash=get_password_hash(settings.ADMIN_PASSWORD),
        nombre_completo="Administrador del Sistema",
        email=settings.ADMIN_EMAIL,
        id_rol=rol_admin.id_rol,
        activo=True,
        id_usuario_creacion=1  # Auto-referencia
    )
    
    db.add(admin_user)
    db.commit()
    
    print(f"  ✅ Usuario administrador creado:")
    print(f"     Username: {settings.ADMIN_USERNAME}")
    print(f"     Password: {settings.ADMIN_PASSWORD}")
    print(f"     Email: {settings.ADMIN_EMAIL}")
    print(f"\n  ⚠️  ¡IMPORTANTE! Cambia la contraseña después del primer login")


def init_database():
    """Inicializar base de datos con datos básicos"""
    print("=" * 70)
    print("🚀 INICIALIZANDO BASE DE DATOS")
    print("=" * 70)
    
    # Crear tablas
    print("\n📊 Creando tablas...")
    Base.metadata.create_all(bind=engine)
    print("  ✅ Tablas creadas")
    
    # Crear sesión
    db = SessionLocal()
    
    try:
        # Crear datos iniciales
        create_roles(db)
        create_formas_pago(db)
        create_admin_user(db)
        
        print("\n" + "=" * 70)
        print("✅ INICIALIZACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 70)
        print("\n📝 Próximos pasos:")
        print("  1. Inicia el servidor: uvicorn app.main:app --reload")
        print("  2. Accede a: http://localhost:8000/docs")
        print(f"  3. Login con: {settings.ADMIN_USERNAME} / {settings.ADMIN_PASSWORD}")
        print("  4. Cambia la contraseña del admin\n")
        
    except Exception as e:
        print(f"\n❌ Error durante la inicialización: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
