# 🔐 Sistema de Autenticación JWT - Documentación Completa

## ✅ Implementación Completada

Se ha implementado un sistema completo de autenticación basado en JWT (JSON Web Tokens) con las siguientes características:

---

## 📁 Archivos Creados

| Archivo | Descripción | Líneas |
|---------|-------------|--------|
| **`services/auth_service.py`** | Servicio de hashing y JWT | ~145 |
| **`services/usuario_service.py`** | Servicio de gestión de usuarios | ~220 |
| **`api/v1/auth.py`** | Endpoints de autenticación | ~240 |
| **`scripts/init_db.py`** | Inicialización de BD | ~220 |
| **Total** | | **~825 líneas** |

---

## 🔑 Características Principales

### 1. **Hashing de Contraseñas**
- Algoritmo: **Bcrypt**
- Rounds: Configurables (predeterminado: 12)
- Verificación segura de contraseñas

### 2. **Tokens JWT**
- **Access Token**: Válido por 1440 minutos (24 horas)
- **Refresh Token**: Válido por 7 días
- Algoritmo: **HS256**
- Payload incluye: `username`, `user_id`, `rol_id`

### 3. **Sistema de Roles y Permisos**
- Roles predefinidos: `admin`, `vendedor`, `almacenero`
- Permisos JSONB por módulo
- Verificación granular de permisos

---

## 🚀 Endpoints de Autenticación

### Base URL
```
http://localhost:8000/api/v1/auth
```

### 1. **POST `/login`** - Iniciar Sesión

**Request:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "usuario": {
    "id_usuario": 1,
    "username": "admin",
    "nombre_completo": "Administrador del Sistema",
    "email": "admin@inventario.com",
    "id_rol": 1,
    "activo": true,
    "rol": {
      "nombre": "admin",
      "permisos": {...}
    }
  }
}
```

**Códigos de Estado:**
- `200 OK`: Login exitoso
- `401 Unauthorized`: Credenciales inválidas

---

### 2. **POST `/register`** - Registrar Usuario

**Request:**
```json
{
  "username": "juan_perez",
  "password": "MiPassword123",
  "nombre_completo": "Juan Pérez",
  "email": "juan@example.com",
  "telefono": "+51987654321"
}
```

**Response:**
```json
{
  "id_usuario": 2,
  "username": "juan_perez",
  "nombre_completo": "Juan Pérez",
  "email": "juan@example.com",
  "id_rol": 2,
  "activo": true,
  "fecha_creacion": "2024-01-06T17:00:00"
}
```

**Códigos de Estado:**
- `201 Created`: Usuario creado exitosamente
- `400 Bad Request`: Username/email ya existe o validación fallida

---

### 3. **GET `/me`** - Usuario Actual

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "id_usuario": 1,
  "username": "admin",
  "nombre_completo": "Administrador del Sistema",
  "email": "admin@inventario.com",
  "id_rol": 1,
  "rol": {
    "nombre": "admin",
    "descripcion": "Administrador del sistema"
  },
  "sucursal_asignada": null,
  "permisos": {
    "productos": {"crear": true, "editar": true, ...},
    "ventas": {"crear": true, ...}
  }
}
```

**Códigos de Estado:**
- `200 OK`: Usuario autenticado
- `401 Unauthorized`: Token inválido o expirado

---

### 4. **POST `/change-password`** - Cambiar Contraseña

**Headers:**
```
Authorization: Bearer {access_token}
```

**Request:**
```json
{
  "password_actual": "admin123",
  "password_nueva": "NewSecurePass123",
  "password_confirmacion": "NewSecurePass123"
}
```

**Response:**
```json
{
  "message": "Contraseña actualizada exitosamente"
}
```

**Códigos de Estado:**
- `200 OK`: Contraseña cambiada
- `400 Bad Request`: Contraseña actual incorrecta o no coinciden

---

### 5. **POST `/refresh`** - Refrescar Token

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### 6. **POST `/logout`** - Cerrar Sesión

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "message": "Sesión cerrada exitosamente",
  "detail": "Elimina el token del cliente para completar el logout"
}
```

**Nota:** Con JWT, el logout real se maneja en el cliente eliminando el token.

---

## 🛠️ Uso del Sistema

### **1. Inicializar la Base de Datos**

```bash
cd backend
python scripts/init_db.py
```

Esto creará:
- ✅ Todas las tablas
- ✅ Roles: admin, vendedor, almacenero
- ✅ Formas de pago básicas
- ✅ Usuario administrador inicial

**Credenciales por defecto:**
- Username: `admin`
- Password: `admin123`
- Email: `admin@inventario.com`

⚠️ **¡IMPORTANTE!** Cambiar estas credenciales después del primer login.

---

### **2. Iniciar el Servidor**

```bash
uvicorn app.main:app --reload
```

---

### **3. Probar el Login**

#### **Opción A: Swagger UI**
1. Ir a: http://localhost:8000/docs
2. Expandir `POST /api/v1/auth/login`
3. Click en "Try it out"
4. Ingresar credenciales y ejecutar

#### **Opción B: cURL**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

#### **Opción C: Python**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/auth/login",
    json={"username": "admin", "password": "admin123"}
)

data = response.json()
token = data["access_token"]
print(f"Token: {token}")
```

---

### **4. Usar el Token en Otros Endpoints**

Una vez que tengas el token, inclúyelo en el header `Authorization`:

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**En Swagger UI:**
1. Click en el botón "Authorize" (candado) en la parte superior
2. Ingresar: `Bearer YOUR_TOKEN_HERE`
3. Ahora todos los endpoints protegidos están accesibles

---

## 🔒 Sistema de Permisos

### **Roles Predefinidos**

#### **1. Admin**
```json
{
  "productos": {"crear": true, "editar": true, "eliminar": true, "ver": true},
  "variantes": {"crear": true, "editar": true, "eliminar": true, "ver": true},
  "inventario": {"ajustar": true, "transferir": true, "ver": true},
  "ventas": {"crear": true, "anular": true, "ver": true},
  "compras": {"crear": true, "recibir": true, "anular": true, "ver": true},
  "usuarios": {"crear": true, "editar": true, "eliminar": true, "ver": true},
  "reportes": {"generar": true, "exportar": true}
}
```

#### **2. Vendedor**
- ✅ Crear ventas
- ✅ Ver productos e inventario
- ❌ No puede ajustar inventario
- ❌ No puede gestionar compras

#### **3. Almacenero**
- ✅ Ajustar y transferir inventario
- ✅ Crear y recibir compras
- ❌ No puede crear ventas
- ❌ No puede gestionar usuarios

---

### **Verificar Permisos en Código**

```python
from app.api.deps import check_permission

@router.post("/productos")
async def crear_producto(
    producto: ProductoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(check_permission("productos.crear"))
):
    # Solo usuarios con permiso "productos.crear" pueden acceder
    pass
```

---

## 🧪 Ejemplos de Flujos Completos

### **Flujo 1: Registro e Inicio de Sesión**

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Registrar nuevo usuario
registro = requests.post(
    f"{BASE_URL}/auth/register",
    json={
        "username": "maria",
        "password": "SecurePass123",
        "nombre_completo": "María González",
        "email": "maria@example.com"
    }
)
print(f"Usuario creado: {registro.json()}")

# 2. Login
login = requests.post(
    f"{BASE_URL}/auth/login",
    json={"username": "maria", "password": "SecurePass123"}
)
token = login.json()["access_token"]
print(f"Token obtenido: {token[:50]}...")

# 3. Obtener info del usuario
headers = {"Authorization": f"Bearer {token}"}
me = requests.get(f"{BASE_URL}/auth/me", headers=headers)
print(f"Usuario actual: {me.json()['nombre_completo']}")
```

---

### **Flujo 2: Crear Producto con Autenticación**

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Login
login = requests.post(
    f"{BASE_URL}/auth/login",
    json={"username": "admin", "password": "admin123"}
)
token = login.json()["access_token"]

# 2. Crear producto
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

producto = requests.post(
    f"{BASE_URL}/productos",
    headers=headers,
    json={
        "codigo_producto": "SHAMP-001",
        "nombre": "Shampoo Rizos Definidos 500ml",
        "id_clase": 1,
        "id_marca": 1,
        "activo": true
    }
)
print(f"Producto creado: {producto.json()}")
```

---

## 🔧 Configuración

### **Variables de Entorno (`.env`)**

```env
# JWT Configuration
SECRET_KEY=your-secret-key-here-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24 horas
REFRESH_TOKEN_EXPIRE_DAYS=7

# Admin User
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
ADMIN_EMAIL=admin@inventario.com
```

**Generar SECRET_KEY segura:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 📊 Estructura del Token JWT

### **Payload Decodificado**
```json
{
  "sub": "admin",           // Username
  "user_id": 1,             // ID del usuario
  "rol_id": 1,              // ID del rol
  "exp": 1704657600,        // Tiempo de expiración (Unix timestamp)
  "iat": 1704571200         // Emitido en (Unix timestamp)
}
```

---

## ⚠️ Seguridad y Buenas Prácticas

### **✅ Implementado**
- ✅ Contraseñas hasheadas con Bcrypt
- ✅ Tokens JWT firmados
- ✅ Validación de contraseñas (8+ caracteres, mayúsculas, números)
- ✅ Soft delete de usuarios
- ✅ Actualización de último acceso
- ✅ Sistema de permisos granular

### **🔒 Recomendaciones**
1. **Cambiar SECRET_KEY en producción**
2. **Usar HTTPS en producción**
3. **Configurar CORS apropiadamente**
4. **Implementar rate limiting**
5. **Logging de intentos de login fallidos**
6. **Expiración de tokens apropiada**

---

## 📝 Próximos Pasos

1. ✅ **Sistema de autenticación implementado**
2. ⬜ Agregar endpoints de usuarios (CRUD)
3. ⬜ Implementar sistema de logs de auditoría
4. ⬜ Agregar verificación de email (2FA)
5. ⬜ Implementar blacklist de tokens
6. ⬜ Sistema de recuperación de contraseña

---

## 🐛 Troubleshooting

### **Error: "Could not validate credentials"**
- Verificar que el token esté en el formato: `Bearer {token}`
- Verificar que el token no haya expirado
- Verificar que SECRET_KEY sea correcta

### **Error: "Username ya está en uso"**
- El username debe ser único
- Usar otro username o verificar en la BD

### **Error: "Contraseña actual incorrecta"**
- Verificar la contraseña actual antes de cambiarla

---

¡Sistema de autenticación JWT completo y listo para usar! 🎉
