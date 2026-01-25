# 🚀 Guía Rápida - Configuración de tu Base de Datos

## 📊 Tu Configuración Actual

```
Base de datos: sistema_inventario
Usuario:       postgres
Contraseña:    sql123
Puerto:        5433
Host:          localhost
```

**URL de Conexión:**
```
postgresql://postgres:sql123@localhost:5433/sistema_inventario
```

---

## ⚠️ Notas Importantes sobre tu Configuración

### 1. Puerto No Estándar (5433)
Tu PostgreSQL está en el puerto **5433** en lugar del puerto estándar **5432**.

**Motivos comunes:**
- Tienes dos instancias de PostgreSQL instaladas
- El puerto 5432 está ocupado por otra aplicación
- Configuración personalizada durante la instalación

**No hay problema** - el backend ya está configurado para usar el puerto 5433.

### 2. Usuario `postgres` (Superusuario)
Estás usando el usuario **postgres** que es el superusuario por defecto.

**Para desarrollo:** ✅ Está bien
**Para producción:** ⚠️ Se recomienda crear un usuario específico con menos privilegios

**Opcional - Crear usuario específico para producción:**

En pgAdmin, ejecuta:
```sql
-- Crear usuario
CREATE USER inventario_app WITH PASSWORD 'tu_password_segura';

-- Dar permisos en la base de datos
GRANT CONNECT ON DATABASE sistema_inventario TO inventario_app;
GRANT USAGE ON SCHEMA public TO inventario_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO inventario_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO inventario_app;

-- Dar permisos futuros
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO inventario_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO inventario_app;
```

Luego actualizar `.env`:
```env
DATABASE_URL=postgresql://inventario_app:tu_password_segura@localhost:5433/sistema_inventario
```

---

## 🔧 Configuración del Backend

### Paso 1: Instalar Dependencias

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Paso 2: Generar SECRET_KEY

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copia el resultado (algo como: `a1b2c3d4e5f6...`)

### Paso 3: Editar archivo .env

⚠️ **IMPORTANTE**: El archivo `.env` está protegido por `.gitignore` por seguridad.

Necesitas editarlo **manualmente** con un editor de texto:

**Ubicación:** `backend\.env`

**Contenido mínimo necesario:**

```env
# Database (YA ESTÁ CONFIGURADO CON TUS DATOS)
DATABASE_URL=postgresql://postgres:sql123@localhost:5433/sistema_inventario

# Security (REEMPLAZA CON TU SECRET_KEY GENERADA)
SECRET_KEY=pega-aqui-el-resultado-del-paso-2
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API
API_V1_PREFIX=/api/v1
PROJECT_NAME=Sistema Inventario

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

---

## 🧪 Probar la Conexión

```bash
cd backend
python scripts/test_connection.py
```

**Resultado esperado:**
```
======================================================================
🔍 PROBANDO CONEXIÓN A POSTGRESQL
======================================================================

📊 Base de datos: postgresql://postgres:****@localhost:5433/sistema_inventario

⏳ Conectando a PostgreSQL...
✅ ¡CONEXIÓN EXITOSA!

📌 Versión de PostgreSQL:
   PostgreSQL 16.x...

🗄️  Base de datos actual: sistema_inventario
👤 Usuario conectado: postgres
📋 Número de tablas en schema public: X

======================================================================
✨ La base de datos está lista para usar!
======================================================================
```

---

## 📦 Ejecutar el Schema SQL

Necesitas crear las tablas en tu base de datos.

### Opción 1: Desde pgAdmin (Recomendado)

1. **Abrir pgAdmin 6.11**
2. **Conectar a tu servidor:**
   - Host: localhost
   - Puerto: 5433
   - Base de datos: sistema_inventario
   - Usuario: postgres
   - Contraseña: sql123

3. **Abrir Query Tool:**
   - Click derecho en `sistema_inventario`
   - Seleccionar "Query Tool"

4. **Cargar el archivo SQL:**
   - Click en el icono de carpeta 📁 (Open File)
   - Navegar a: `C:\Users\Usuario\Documents\B_Control_de_Inventario\database\modelo_hibrido_completo.sql`
   - Click "Abrir"

5. **Ejecutar:**
   - Presiona `F5` o click en el botón ▶️ (Execute)
   - Espera a que termine (puede tomar unos segundos)

6. **Verificar:**
   - Refrescar el árbol de objetos (F5)
   - Expandir: `sistema_inventario` → `Schemas` → `public` → `Tables`
   - Deberías ver las tablas creadas

### Opción 2: Desde línea de comandos

```bash
psql -U postgres -p 5433 -d sistema_inventario -f "C:\Users\Usuario\Documents\B_Control_de_Inventario\database\modelo_hibrido_completo.sql"
```

Ingresa la contraseña cuando te la pida: `sql123`

---

## 🚀 Ejecutar el Backend

```bash
cd backend
uvicorn app.main:app --reload
```

O alternativamente:

```bash
cd backend
python -m app.main
```

**Resultado esperado:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     🚀 Iniciando aplicación...
INFO:     📦 Proyecto: Sistema Inventario
INFO:     🔧 Versión: 1.0.0
INFO:     🌐 Entorno: Desarrollo
INFO:     Application startup complete.
```

---

## 🌐 Probar la API

Abre tu navegador en:

### Documentación Interactiva (Swagger UI)
```
http://localhost:8000/docs
```

### Documentación Alternativa (ReDoc)
```
http://localhost:8000/redoc
```

### Endpoints de Prueba

**Raíz:**
```
GET http://localhost:8000/
```

**Health Check:**
```
GET http://localhost:8000/health
```

**Status API:**
```
GET http://localhost:8000/api/v1/status
```

---

## 🐛 Solución de Problemas

### Error: "could not connect to server"

**Verificar que PostgreSQL esté corriendo:**

1. Abrir servicios de Windows: `Win + R` → `services.msc`
2. Buscar: `postgresql-x64-XX`
3. Estado debe ser: "En ejecución"
4. Si no está corriendo: Click derecho → Iniciar

### Error: "password authentication failed"

**Causas posibles:**
- Contraseña incorrecta en `.env`
- Usuario incorrecto

**Verificar en `.env`:**
```env
DATABASE_URL=postgresql://postgres:sql123@localhost:5433/sistema_inventario
```

### Error: "database does not exist"

**Verificar nombre de base de datos:**
- Debe ser exactamente: `sistema_inventario`
- Es case-sensitive en algunos sistemas

**En pgAdmin:**
- Expandir Servers → PostgreSQL → Databases
- Verificar que `sistema_inventario` existe

### Error: "port 5433 already in use"

**Otro proceso está usando el puerto 8000 del backend:**

```bash
# Usar otro puerto
uvicorn app.main:app --reload --port 8001
```

O cambiar `SERVER_PORT` en `.env`:
```env
SERVER_PORT=8001
```

---

## ✅ Checklist de Configuración

- [ ] PostgreSQL instalado y corriendo
- [ ] Base de datos `sistema_inventario` creada
- [ ] Puerto 5433 accesible
- [ ] Backend: dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Backend: archivo `.env` configurado con tus datos
- [ ] Backend: SECRET_KEY generada y configurada
- [ ] Script de prueba ejecutado exitosamente
- [ ] Schema SQL ejecutado en la base de datos
- [ ] Tablas creadas verificadas en pgAdmin
- [ ] Backend ejecutándose correctamente
- [ ] Swagger UI accesible en http://localhost:8000/docs

---

## 📋 Resumen de Conexión

```yaml
Host:          localhost
Puerto:        5433
Base de datos: sistema_inventario
Usuario:       postgres
Contraseña:    sql123
URL Completa:  postgresql://postgres:sql123@localhost:5433/sistema_inventario
```

---

## 🎯 Próximos Pasos

Una vez que todo esté funcionando:

1. **Implementar modelos de SQLAlchemy** basados en tu schema
2. **Crear sistema de autenticación** con JWT
3. **Implementar endpoints** de la API (productos, ventas, etc.)
4. **Crear seeders** con datos de prueba
5. **Configurar Alembic** para migraciones

---

¿Todo funcionando? ¡Empieza a desarrollar! 🎉
