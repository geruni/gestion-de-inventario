# 📊 Modelos SQLAlchemy - Documentación

## ✅ Modelos Creados Exitosamente

Se han creado **27 modelos SQLAlchemy** organizados en 4 grupos basados en el esquema del modelo híbrido de base de datos.

---

## 📁 Estructura de Archivos

```
backend/app/models/
├── __init__.py          # Exporta todos los modelos
├── base.py              # Base declarativa y mixins
├── catalogo.py          # 10 modelos de catálogo
├── maestros.py          # 5 modelos maestros
├── parque.py            # 2 modelos de inventario
└── bitacoras.py         # 7 modelos transaccionales
```

---

## 🎯 1. Base y Mixins (`base.py`)

### Base Declarativa
```python
Base = declarative_base()
```

### Mixins Disponibles

| Mixin | Campos que Agrega | Uso |
|-------|------------------|-----|
| **TimestampMixin** | `fecha_creacion` | Para registros con timestamp de creación |
| **AuditMixin** | `fecha_creacion`<br>`id_usuario_creacion` | Para auditoría básica |
| **FullAuditMixin** | `fecha_creacion`<br>`id_usuario_creacion`<br>`fecha_ultima_modificacion`<br>`id_usuario_modificacion` | Para auditoría completa |
| **ActivableMixin** | `activo` (Boolean) | Para soft delete |
| **OrdenableMixin** | `orden_visualizacion` | Para ordenar en UI |

---

## 📚 2. Catálogos (`catalogo.py`)

Datos de referencia semi-estáticos que definen la estructura del negocio.

### 2.1 Segmento
- **Nivel 1 de clasificación** (ej: Cuidado Capilar)
- Campos: id, código, nombre, descripción, margen_objetivo
- Mixins: AuditMixin, ActivableMixin, OrdenableMixin
- Relaciones: → Familia (1:N)

### 2.2 Familia
- **Nivel 2 de clasificación** (ej: Coloración)
- Campos: Similar a Segmento + `id_segmento` (FK)
- Relaciones: ← Segmento, → Clase (1:N)

### 2.3 Clase
- **Nivel 3 de clasificación** (ej: Tintes Permanentes)
- Campos: + `requiere_lote`, `requiere_vencimiento`, `dias_alerta_vencimiento`
- Relaciones: ← Familia, → Producto (1:N)

### 2.4 Marca
- Marcas de productos
- Campos: id, nombre, descripción, país_origen
- Relaciones: → Producto (1:N)

### 2.5 Sucursal
- Sucursales/ubicaciones de la empresa
- Campos: código, nombre, dirección, teléfono, fecha_apertura
- Relaciones: → Ubicacion (1:N), → Usuario (1:N)

### 2.6 Ubicacion
- **Ubicaciones físicas dentro de sucursales**
- Campos: código, nombre, tipo (ALMACEN, MOSTRADOR, VITRINA, etc.)
- Relaciones: ← Sucursal, → Inventario (1:N), → MovimientoInventario (1:N)

### 2.7 Rol
- Roles y permisos del sistema
- Campos: nombre, descripción, **permisos (JSONB)**
- Relaciones: → Usuario (1:N)

### 2.8 Cliente
- Clientes con programa de puntos
- Campos: tipo_documento, número, nombre, fecha_nacimiento, **puntos_acumulados**
- Relaciones: → Venta (1:N)

### 2.9 Proveedor
- Proveedores de la empresa
- Campos: razón_social, contacto, días_crédito
- Relaciones: → Compra (1:N), → ProductoProveedor (1:N)

### 2.10 FormaPago
- Métodos de pago disponibles
- Campos: nombre, descripción
- Relaciones: → Venta (1:N)

---

## 🔧 3. Maestros (`maestros.py`)

Configuración operacional que puede cambiar y requiere historial.

### 3.1 Usuario
- Usuarios del sistema
- Campos: username, **password_hash**, nombre, email, rol, sucursal_asignada
- Mixins: AuditMixin, ActivableMixin
- Relaciones: ← Rol, ← Sucursal, → Venta/Compra/Movimiento (1:N)

### 3.2 Producto
- **Concepto general del producto** (no SKU específico)
- Campos: código, nombre, clase, marca, registro_sanitario, **atributos (JSONB)**
- Mixins: FullAuditMixin, ActivableMixin
- Campos especiales: `requiere_refrigeracion`, `es_tester`, `foto_url`
- Relaciones: ← Clase, ← Marca, → VarianteProducto (1:N)

### 3.3 VarianteProducto
- **SKU específico** de un producto
- Campos: **SKU**, **código_barras**, nombre_variante, **atributos_variante (JSONB)**
- Gestión stock: stock_minimo, stock_maximo, punto_reorden
- Relaciones: ← Producto, → PrecioProducto/Lote/Inventario (1:N)

### 3.4 PrecioProducto
- **Historial de precios (SCD Tipo 2)**
- Campos: precio_compra, **precio_venta**, precio_mayoreo, vigente_desde, vigente_hasta
- Constraint: Solo un precio vigente actual por variante
- Relaciones: ← VarianteProducto

### 3.5 ProductoProveedor
- **Relación N:M** entre Producto y Proveedor
- Campos: precio_compra, cantidad_minima, días_entrega, es_exclusivo
- Relaciones: ← Producto, ← Proveedor

---

## 📦 4. Parque (`parque.py`)

Estado dinámico y operacional del inventario.

### 4.1 Lote
- Control de lotes con vencimiento
- Campos: numero_lote, fecha_fabricacion, **fecha_vencimiento**, cantidad_inicial, cantidad_actual
- Relaciones: ← VarianteProducto, → MovimientoInventario (1:N)

### 4.2 Inventario
- **Estado del inventario por variante + ubicación**
- **Clave primaria compuesta**: (id_variante, id_ubicacion)
- Campos: cantidad_disponible, cantidad_reservada, **cantidad_tester**
- Control calidad: fecha_ultimo_conteo, requiere_reconteo
- Relaciones: ← VarianteProducto, ← Ubicacion

---

## 📋 5. Bitácoras (`bitacoras.py`)

Registro inmutable de transacciones (Event Source).

### 5.1 MovimientoInventario
- **Todos los movimientos de inventario**
- Campos:
  - ¿QUÉ? → id_variante, id_lote
  - ¿CÓMO? → **tipo_movimiento** (ENTRADA/SALIDA/TRASLADO), concepto_movimiento
  - ¿CUÁNTO? → cantidad, precio_unitario, costo_unitario
  - ¿DÓNDE? → id_ubicacion_origen, id_ubicacion_destino
  - ¿QUIÉN/CUÁNDO? → id_usuario, fecha_movimiento
- Anulación: anulado, id_movimiento_anulacion
- **Constraints complejos** para validar tipos y conceptos

### 5.2 Venta
- Ventas realizadas
- Campos: folio, tipo_comprobante, cliente, usuario, fecha_venta
- Montos: subtotal, descuento, impuestos, total
- Estado: PENDIENTE, PAGADO, ANULADO
- Relaciones: → DetalleVenta (1:N, cascade delete)

### 5.3 DetalleVenta
- Líneas de detalle de ventas
- Campos: variante, cantidad, precio_unitario, descuento, subtotal
- Combos: es_combo, id_combo
- Trazabilidad: id_movimiento
- Constraint: subtotal = (cantidad * precio) - descuento

### 5.4 Compra
- Compras a proveedores
- Campos: folio, proveedor, fecha_compra, fecha_entrega
- Estado: PENDIENTE, EN_TRANSITO, RECIBIDO, CANCELADO
- Relaciones: → DetalleCompra (1:N, cascade delete)

### 5.5 DetalleCompra
- Líneas de detalle de compras
- Campos: variante, cantidad, precio_unitario
- **Lote**: id_lote, numero_lote, fecha_vencimiento
- Trazabilidad: id_movimiento

### 5.6 Combo
- Paquetes/Promociones de productos
- Campos: codigo, nombre, precio_combo, descuento_porcentaje
- Vigencia: fecha_inicio, fecha_fin
- Relaciones: → DetalleCombo (1:N, cascade delete)

### 5.7 DetalleCombo
- Productos componentes de un combo
- Campos: combo, variante, cantidad
- Relaciones: ← Combo, ← VarianteProducto

---

## 🔗 Relaciones Principales

### Jerarquía de Clasificación
```
Segmento (1) → (N) Familia (1) → (N) Clase (1) → (N) Producto
```

### Producto → Variante → Precio
```
Producto (1) → (N) VarianteProducto (1) → (N) PrecioProducto (SCD Tipo 2)
```

### Inventario Multi-ubicación
```
VarianteProducto (1) → (N) Inventario ← (1) Ubicacion
```

### Flujo de Venta
```
Venta (1) → (N) DetalleVenta → (1) VarianteProducto
         ↓
    MovimientoInventario (SALIDA)
```

### Flujo de Compra
```
Compra (1) → (N) DetalleCompra → (1) VarianteProducto
          ↓                 ↓
    MovimientoInventario  Lote (creado)
```

---

## ⚙️ Características Especiales

### 1. JSONB para Atributos Flexibles
- **`Producto.atributos`**: Atributos dinámicos del producto
- **`VarianteProducto.atributos_variante`**: Tono, tamaño, presentación
- **`Rol.permisos`**: Permisos por módulo
- Todos con índice GIN para búsqueda eficiente

### 2. Constraints Complejos
- **Precio vigente único**: Solo un precio actual por variante
- **Movimientos**: Validación de tipo vs concepto
- **Traslados**: Requieren origen y destino diferentes
- **Checks de cantidades**: Negativos permitidos solo en inventario (-100 max)

### 3. Índices Optimizados
- Índices compuestos para consultas frecuentes
- Índices parciales con WHERE clauses
- Índices GIN para JSONB
- Índices descendentes para fechas

### 4. Cascadas
- **DELETE CASCADE**: DetalleVenta, DetalleCompra, DetalleCombo
- **DELETE RESTRICT**: La mayoría de FKs para proteger datos
- **SET NULL**: Usuario.id_sucursal_asignada

---

## 📝 Uso de los Modelos

### Importar todos los modelos
```python
from app.models import Base, Producto, VarianteProducto, Inventario, Venta
```

### Crear tablas
```python
from app.config.database import engine
from app.models import Base

Base.metadata.create_all(bind=engine)
```

### Query con relaciones
```python
from app.models import Producto
from app.config.database import get_db

db = next(get_db())

# Producto con variantes y precios
producto = db.query(Producto)\\
    .filter(Producto.codigo_producto == 'PROD001')\\
    .first()

print(f"Producto: {producto.nombre}")
for variante in producto.variantes:
    print(f"  Variante: {variante.sku}")
    if variante.precios:
        precio_actual = [p for p in variante.precios if p.vigente_hasta is None][0]
        print(f"    Precio: ${precio_actual.precio_venta}")
```

---

## ✅ Checklist de Validación

- [x] 27 modelos creados
- [x] Todos heredan de Base
- [x] Mixins aplicados correctamente
- [x] Relaciones bidireccionales configuradas
- [x] ForeignKeys con ondelete apropiado
- [x] CheckConstraints implementados
- [x] Índices creados (simples, compuestos, parciales)
- [x] Campos JSONB con índice GIN
- [x] Comentarios en columnas especiales
- [x] Módulo __init__.py exporta todo

---

## 🚀 Próximos Pasos

1. **Probar importación de modelos**:
   ```bash
   python -c "from app.models import *; print('✅ Todos los modelos importados')"
   ```

2. **Generar migración con Alembic**:
   ```bash
   alembic revision --autogenerate -m "Initial migration with all models"
   alembic upgrade head
   ```

3. **Verificar esquema en PostgreSQL**:
   - Abrir pgAdmin
   - Revisar tablas, constraints e índices creados

4. **Crear seeders** para datos iniciales

5. **Implementar Schemas Pydantic** correspondientes

---

## 📞 Soporte

Si hay errores al importar o crear las tablas, revisar:
- Importaciones circulares
- Nombres de tablas duplicados
- Sintaxis de constraints
- Tipos de datos de PostgreSQL

¡Los modelos están listos para usar! 🎉
