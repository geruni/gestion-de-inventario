# Backend - Sistema de Inventario

API REST desarrollada con FastAPI para el sistema de control de inventario híbrido.

## 🚀 Tecnologías

- **FastAPI 0.109.0** - Framework web moderno y rápido
- **SQLAlchemy 2.0.25** - ORM para Python
- **PostgreSQL** - Base de datos relacional
- **Alembic 1.13.1** - Migraciones de base de datos
- **Pydantic 2.5.3** - Validación de datos
- **JWT** - Autenticación con tokens

## 📋 Requisitos Previos

- Python 3.10 o superior
- PostgreSQL 15 o superior
- pip (gestor de paquetes de Python)

## 🔧 Instalación

### 1. Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copiar el archivo `.env.example` a `.env` y configurar las variables:

```bash
cp .env.example .env
```

Editar `.env` con tus configuraciones:

```env
# Base de datos
DATABASE_URL=postgresql://usuario:password@localhost:5432/inventario_db

# JWT Secret (generar uno nuevo)
SECRET_KEY=tu-clave-secreta-aqui
```

Para generar una clave secreta segura:

```bash
# Con OpenSSL
openssl rand -hex 32

# Con Python
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Configurar PostgreSQL

Crear la base de datos:

```sql
CREATE DATABASE inventario_db;
CREATE USER inventario_user WITH PASSWORD 'inventario_pass';
GRANT ALL PRIVILEGES ON DATABASE inventario_db TO inventario_user;
```

### 5. Ejecutar migraciones

```bash
# Inicializar Alembic (si es primera vez)
alembic init alembic

# Crear migración inicial
alembic revision --autogenerate -m "Initial migration"

# Aplicar migraciones
alembic upgrade head
```

## 🏃 Ejecutar en Desarrollo

```bash
# Opción 1: Con uvicorn directamente
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Opción 2: Modo de desarrollo
python -m uvicorn app.main:app --reload
```

La API estará disponible en:
- **API**: http://localhost:8000
- **Documentación interactiva (Swagger)**: http://localhost:8000/docs
- **Documentación alternativa (ReDoc)**: http://localhost:8000/redoc

## 📁 Estructura del Proyecto

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Punto de entrada de FastAPI
│   ├── config/                 # Configuraciones
│   │   ├── settings.py         # Variables de entorno
│   │   └── database.py         # Conexión a BD
│   ├── models/                 # Modelos SQLAlchemy
│   │   ├── catalogo.py
│   │   ├── maestros.py
│   │   ├── parque.py
│   │   └── bitacoras.py
│   ├── schemas/                # Schemas Pydantic
│   │   ├── producto.py
│   │   ├── venta.py
│   │   └── ...
│   ├── api/                    # Endpoints
│   │   └── v1/
│   │       ├── productos.py
│   │       ├── ventas.py
│   │       └── ...
│   ├── services/               # Lógica de negocio
│   │   ├── producto_service.py
│   │   └── ...
│   └── core/                   # Utilidades core
│       ├── security.py         # JWT, hashing
│       └── exceptions.py
├── alembic/                    # Migraciones
├── tests/                      # Tests
├── requirements.txt
└── .env
```

## 🔐 Autenticación

La API usa JWT (JSON Web Tokens) para autenticación.

### Obtener token

```bash
POST /api/v1/auth/login
{
  "username": "admin",
  "password": "admin123"
}
```

### Usar token

Incluir el token en el header `Authorization`:

```
Authorization: Bearer <tu-token-aqui>
```

## 📚 Endpoints Principales

### Autenticación
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/register` - Registro

### Productos
- `GET /api/v1/productos` - Listar productos
- `GET /api/v1/productos/{id}` - Obtener producto
- `POST /api/v1/productos` - Crear producto
- `PUT /api/v1/productos/{id}` - Actualizar producto
- `DELETE /api/v1/productos/{id}` - Eliminar producto

### Inventario
- `GET /api/v1/inventario` - Consultar stock
- `GET /api/v1/inventario/alertas` - Alertas de stock bajo

### Ventas (POS)
- `POST /api/v1/ventas` - Crear venta
- `GET /api/v1/ventas` - Listar ventas

### Reportes
- `GET /api/v1/reportes/dashboard` - Dashboard principal
- `GET /api/v1/reportes/ventas` - Reporte de ventas

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app tests/

# Generar reporte HTML de cobertura
pytest --cov=app --cov-report=html tests/
```

## 🐳 Docker

### Usando Docker Compose

```bash
# Desde la raíz del proyecto
cd docker
docker-compose up -d
```

### Solo base de datos con Docker

```bash
docker run --name inventario-postgres \
  -e POSTGRES_USER=inventario_user \
  -e POSTGRES_PASSWORD=inventario_pass \
  -e POSTGRES_DB=inventario_db \
  -p 5432:5432 \
  -d postgres:15
```

## 📝 Scripts Útiles

### Inicializar base de datos

```bash
python scripts/init_db.py
```

### Poblar datos de prueba

```bash
python scripts/seed_data.py
```

### Backup de base de datos

```bash
python scripts/backup_db.py
```

## 🔧 Comandos de Desarrollo

```bash
# Formatear código con black
black app/

# Linting con flake8
flake8 app/

# Type checking con mypy
mypy app/

# Ordenar imports
isort app/
```

## 📦 Dependencias Principales

| Paquete | Versión | Descripción |
|---------|---------|-------------|
| fastapi | 0.109.0 | Framework web |
| uvicorn | 0.27.0 | Servidor ASGI |
| sqlalchemy | 2.0.25 | ORM |
| psycopg2-binary | 2.9.9 | Driver PostgreSQL |
| alembic | 1.13.1 | Migraciones |
| pydantic | 2.5.3 | Validación |
| python-jose | 3.3.0 | JWT |
| passlib | 1.7.4 | Hashing passwords |

## 🚨 Troubleshooting

### Error de conexión a PostgreSQL

Verificar que PostgreSQL esté corriendo:
```bash
# Windows
sc query postgresql-x64-15

# Linux
sudo systemctl status postgresql
```

### Error "ModuleNotFoundError"

Asegurarse de que el entorno virtual esté activado y las dependencias instaladas:
```bash
pip install -r requirements.txt
```

### Error de migraciones

Resetear migraciones (⚠️ solo en desarrollo):
```bash
alembic downgrade base
alembic upgrade head
```

## 📄 Licencia

MIT

## 👥 Contribuir

Por favor leer `CONTRIBUTING.md` para detalles sobre el código de conducta y el proceso para enviar pull requests.

## 📧 Soporte

Para soporte, email a: soporte@inventario.com
