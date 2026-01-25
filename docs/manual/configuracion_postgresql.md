# 📘 Guía de Configuración PostgreSQL para Sistema de Inventario

## 🎯 Requisitos

Si estás usando **pgAdmin 6.11**, significa que tienes la herramienta de administración instalada. Ahora necesitas asegurarte de tener el **servidor PostgreSQL** instalado.

---

## 🔍 Verificar Instalación de PostgreSQL

### En Windows:

1. **Verificar servicios de Windows:**
   - Presiona `Win + R`
   - Escribe `services.msc` y presiona Enter
   - Busca un servicio llamado `postgresql-x64-XX` (donde XX es la versión)
   - Si lo encuentras, PostgreSQL está instalado

2. **Verificar versión desde CMD:**
   ```cmd
   psql --version
   ```

Si no está instalado, continúa con la instalación.

---

## 📥 Instalación de PostgreSQL (Si no está instalado)

### Opción 1: Instalador Oficial (Recomendado)

1. **Descargar PostgreSQL:**
   - Visita: https://www.postgresql.org/download/windows/
   - Descarga PostgreSQL 15 o la versión más reciente
   - Ejecuta el instalador

2. **Durante la Instalación:**
   - ✅ Instalar PostgreSQL Server
   - ✅ Instalar pgAdmin 4 (aunque ya tienes 6.11)
   - ✅ Instalar Command Line Tools
   - ✅ Instalar Stack Builder (opcional)
   
3. **Configuración Importante:**
   - **Puerto**: Usar **5432** (puerto por defecto)
   - **Superusuario**: `postgres`
   - **Contraseña**: Elige una contraseña y **recuérdala** (por ejemplo: `postgres`)
   - **Locale**: Spanish, Colombia o dejar por defecto

---

## 🔧 Configurar Base de Datos con pgAdmin 6.11

### Paso 1: Abrir pgAdmin

1. Abre **pgAdmin 6.11**
2. Te pedirá una **Master Password** (crea una si es primera vez)

### Paso 2: Conectar al Servidor

1. En el panel izquierdo, expande **Servers**
2. Haz clic en **PostgreSQL XX** (tu servidor local)
3. Ingresa la contraseña del usuario `postgres` que configuraste en la instalación

### Paso 3: Crear Base de Datos

1. **Clic derecho en "Databases"** → **Create** → **Database...**

2. **En la pestaña "General":**
   - **Database**: `inventario_db`
   - **Owner**: `postgres` (o el usuario que prefieras)
   - **Comment**: `Base de datos del sistema de inventario`

3. **Clic en "Save"**

### Paso 4: Crear Usuario (Opcional pero Recomendado)

1. **Expandir el servidor** → **Clic derecho en "Login/Group Roles"** → **Create** → **Login/Group Role...**

2. **En pestaña "General":**
   - **Name**: `inventario_user`

3. **En pestaña "Definition":**
   - **Password**: `inventario_pass`

4. **En pestaña "Privileges":**
   - ✅ **Can login?** → Yes
   - ✅ **Create databases?** → No (opcional: Yes)
   - ✅ **Create roles?** → No

5. **Clic en "Save"**

### Paso 5: Dar Permisos al Usuario

1. **Clic derecho en la base de datos `inventario_db`** → **Properties**

2. **Ir a pestaña "Security"** → **Click en "+"**

3. **Agregar:**
   - **Grantee**: `inventario_user`
   - **Privileges**: 
     - ✅ Connect
     - ✅ Create
     - ✅ Temporary

4. **Clic en "Save"**

### Paso 6: Dar Permisos en el Schema Public

1. **Expandir `inventario_db`** → **Schemas** → **Clic derecho en `public`** → **Properties**

2. **Ir a pestaña "Security"** → **Click en "+"**

3. **Agregar:**
   - **Grantee**: `inventario_user`
   - **Privileges**: 
     - ✅ Usage
     - ✅ Create

4. **Clic en "Save"**

---

## 🔌 Obtener la URL de Conexión

Una vez configurado, tu **DATABASE_URL** será:

```
postgresql://inventario_user:inventario_pass@localhost:5432/inventario_db
```

### Explicación de la URL:

```
postgresql://[usuario]:[contraseña]@[host]:[puerto]/[nombre_base_datos]
```

- **usuario**: `inventario_user` (o `postgres` si usas el superusuario)
- **contraseña**: `inventario_pass` (la que configuraste)
- **host**: `localhost` (porque está en tu máquina)
- **puerto**: `5432` (puerto por defecto de PostgreSQL)
- **nombre_base_datos**: `inventario_db`

---

## ⚙️ Configurar el Backend

### 1. Editar archivo `.env` del backend

Abre: `backend/.env` y actualiza:

```env
# Database
DATABASE_URL=postgresql://inventario_user:inventario_pass@localhost:5432/inventario_db

# API
API_V1_PREFIX=/api/v1
PROJECT_NAME=Sistema Inventario

# Security
SECRET_KEY=tu-secret-key-super-segura-cambiar-en-produccion
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

### 2. Generar una SECRET_KEY segura (Importante)

Abre una terminal de Python:

```bash
python
```

Ejecuta:

```python
import secrets
print(secrets.token_hex(32))
```

Copia el resultado y pégalo en `SECRET_KEY` del archivo `.env`

---

## 🧪 Probar la Conexión

### Método 1: Usar Query Tool de pgAdmin

1. **Clic derecho en `inventario_db`** → **Query Tool**
2. Ejecuta:
   ```sql
   SELECT version();
   ```
3. Deberías ver la versión de PostgreSQL

### Método 2: Desde Python (con el backend)

1. **Instalar dependencias:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Crear un script de prueba** `test_connection.py`:
   ```python
   from app.config.database import engine
   from sqlalchemy import text
   
   try:
       with engine.connect() as connection:
           result = connection.execute(text("SELECT version()"))
           print("✅ Conexión exitosa!")
           print(f"PostgreSQL version: {result.fetchone()[0]}")
   except Exception as e:
       print(f"❌ Error de conexión: {e}")
   ```

3. **Ejecutar:**
   ```bash
   cd backend
   python test_connection.py
   ```

---

## 🚀 Ejecutar el Schema SQL

Tienes un archivo `database/modelo_hibrido_completo.sql` con toda la estructura.

### Opción 1: Desde pgAdmin

1. **Clic derecho en `inventario_db`** → **Query Tool**
2. **Abrir archivo:** Click en el icono de carpeta 📁
3. **Seleccionar:** `database/modelo_hibrido_completo.sql`
4. **Ejecutar:** Presiona F5 o click en ▶️

### Opción 2: Desde línea de comandos

```bash
psql -U inventario_user -d inventario_db -f "C:\Users\Usuario\Documents\B_Control_de_Inventario\database\modelo_hibrido_completo.sql"
```

---

## 📊 Verificar que las Tablas se Crearon

1. **En pgAdmin**, expandir:
   ```
   inventario_db → Schemas → public → Tables
   ```

2. Deberías ver tablas como:
   - segmento
   - familia
   - clase
   - producto
   - variante
   - inventario
   - venta
   - compra
   - etc.

---

## 🐛 Solución de Problemas Comunes

### Error: "could not connect to server"

**Causa:** PostgreSQL no está corriendo

**Solución:**
1. Abrir servicios de Windows (`services.msc`)
2. Buscar `postgresql-x64-XX`
3. Clic derecho → **Iniciar**

### Error: "authentication failed"

**Causa:** Contraseña incorrecta

**Solución:**
- Verifica que la contraseña en `.env` coincida con la contraseña del usuario en PostgreSQL

### Error: "database does not exist"

**Causa:** La base de datos no se creó

**Solución:**
- Crear la base de datos `inventario_db` desde pgAdmin (ver pasos arriba)

### Error: "permission denied"

**Causa:** El usuario no tiene permisos

**Solución:**
- Dar permisos al usuario (ver Paso 5 y 6 arriba)

---

## ✅ Resumen de Configuración

| Parámetro | Valor |
|-----------|-------|
| **Host** | localhost |
| **Puerto** | 5432 |
| **Base de datos** | inventario_db |
| **Usuario** | inventario_user |
| **Contraseña** | inventario_pass |
| **URL Completa** | postgresql://inventario_user:inventario_pass@localhost:5432/inventario_db |

---

## 🎓 Recursos Adicionales

- **Documentación PostgreSQL**: https://www.postgresql.org/docs/
- **Tutorial pgAdmin**: https://www.pgadmin.org/docs/
- **FastAPI + SQLAlchemy**: https://fastapi.tiangolo.com/tutorial/sql-databases/

---

¡Ya estás listo para usar PostgreSQL con tu Sistema de Inventario! 🎉
