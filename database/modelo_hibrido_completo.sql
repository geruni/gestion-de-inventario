-- ============================================================================
-- MODELO HÍBRIDO MEJORADO - SISTEMA DE GESTIÓN DE INVENTARIO
-- Versión: 3.0 (Combina lo mejor de ambos modelos)
-- Fecha: 2025-01-04
-- Base de Datos: PostgreSQL 15+
-- 
-- NOVEDADES:
-- - VARIANTE_PRODUCTO: Separación producto/SKU
-- - LOTE: Entidad dedicada para control de vencimientos
-- - UBICACION: Multi-ubicación dentro de sucursales
-- - PRODUCTO_PROVEEDOR: Relación N:M con proveedores
-- - COMBO: Soporte para paquetes/promociones
-- - FORMA_PAGO: Catálogo de métodos de pago
-- - Cliente mejorado: Puntos, fecha nacimiento
-- - Precios múltiples: compra, venta, mayoreo
-- - JSONB flexible en producto y variante
-- ============================================================================

-- ============================================================================
-- LIMPIEZA (Opcional - solo para recrear desde cero)
-- ============================================================================
/*
DROP TABLE IF EXISTS detalle_combo CASCADE;
DROP TABLE IF EXISTS combo CASCADE;
DROP TABLE IF EXISTS detalle_compra CASCADE;
DROP TABLE IF EXISTS compra CASCADE;
DROP TABLE IF EXISTS detalle_venta CASCADE;
DROP TABLE IF EXISTS venta CASCADE;
DROP TABLE IF EXISTS forma_pago CASCADE;
DROP TABLE IF EXISTS movimiento_inventario CASCADE;
DROP TABLE IF EXISTS lote CASCADE;
DROP TABLE IF EXISTS inventario CASCADE;
DROP TABLE IF EXISTS precio_producto CASCADE;
DROP TABLE IF EXISTS producto_proveedor CASCADE;
DROP TABLE IF EXISTS variante_producto CASCADE;
DROP TABLE IF EXISTS producto CASCADE;
DROP TABLE IF EXISTS ubicacion CASCADE;
DROP TABLE IF EXISTS proveedor CASCADE;
DROP TABLE IF EXISTS cliente CASCADE;
DROP TABLE IF EXISTS usuario CASCADE;
DROP TABLE IF EXISTS marca CASCADE;
DROP TABLE IF EXISTS clase CASCADE;
DROP TABLE IF EXISTS familia CASCADE;
DROP TABLE IF EXISTS segmento CASCADE;
DROP TABLE IF EXISTS sucursal CASCADE;
DROP TABLE IF EXISTS rol CASCADE;

DROP FUNCTION IF EXISTS actualizar_fecha_modificacion() CASCADE;
DROP FUNCTION IF EXISTS actualizar_inventario_desde_movimiento() CASCADE;
DROP FUNCTION IF EXISTS crear_movimiento_desde_detalle_venta() CASCADE;
DROP FUNCTION IF EXISTS crear_movimiento_desde_detalle_compra() CASCADE;
DROP FUNCTION IF EXISTS obtener_precio_vigente(INTEGER, DATE) CASCADE;
DROP FUNCTION IF EXISTS actualizar_cantidad_lote() CASCADE;
*/

-- ============================================================================
-- GRUPO 1: CATÁLOGOS
-- Datos de referencia semi-estáticos que definen la estructura del negocio
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1.1 SEGMENTO (Clasificación Nivel 1)
-- ----------------------------------------------------------------------------
CREATE TABLE segmento (
    -- Identificación
    id_segmento         SERIAL          PRIMARY KEY,
    codigo              VARCHAR(20)     NOT NULL UNIQUE,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL,
    descripcion         TEXT,
    
    -- Parámetros de gestión
    margen_objetivo     DECIMAL(5,2),
    
    -- Control y orden
    activo              BOOLEAN         NOT NULL DEFAULT true,
    orden_visualizacion INTEGER         NOT NULL DEFAULT 0,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER         NOT NULL,
    
    -- Constraints
    CONSTRAINT chk_segmento_margen CHECK (margen_objetivo >= 0 OR margen_objetivo IS NULL),
    CONSTRAINT chk_segmento_orden CHECK (orden_visualizacion >= 0)
);

COMMENT ON TABLE segmento IS 'CATÁLOGO: Nivel 1 de clasificación (ej: Cuidado Capilar, Cuidado de Piel)';

CREATE INDEX idx_segmento_activo ON segmento(activo);
CREATE INDEX idx_segmento_orden ON segmento(orden_visualizacion);

-- ----------------------------------------------------------------------------
-- 1.2 FAMILIA (Clasificación Nivel 2)
-- ----------------------------------------------------------------------------
CREATE TABLE familia (
    -- Identificación
    id_familia          SERIAL          PRIMARY KEY,
    id_segmento         INTEGER         NOT NULL,
    codigo              VARCHAR(20)     NOT NULL UNIQUE,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL,
    descripcion         TEXT,
    
    -- Parámetros de gestión
    margen_objetivo     DECIMAL(5,2),
    
    -- Control y orden
    activo              BOOLEAN         NOT NULL DEFAULT true,
    orden_visualizacion INTEGER         NOT NULL DEFAULT 0,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER         NOT NULL,
    
    -- Relaciones
    CONSTRAINT fk_familia_segmento FOREIGN KEY (id_segmento) 
        REFERENCES segmento(id_segmento) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_familia_margen CHECK (margen_objetivo >= 0 OR margen_objetivo IS NULL),
    CONSTRAINT chk_familia_orden CHECK (orden_visualizacion >= 0)
);

COMMENT ON TABLE familia IS 'CATÁLOGO: Nivel 2 de clasificación (ej: Coloración, Tratamientos)';

CREATE INDEX idx_familia_segmento ON familia(id_segmento);
CREATE INDEX idx_familia_activo ON familia(activo);

-- ----------------------------------------------------------------------------
-- 1.3 CLASE (Clasificación Nivel 3)
-- ----------------------------------------------------------------------------
CREATE TABLE clase (
    -- Identificación
    id_clase            SERIAL          PRIMARY KEY,
    id_familia          INTEGER         NOT NULL,
    codigo              VARCHAR(20)     NOT NULL UNIQUE,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL,
    descripcion         TEXT,
    
    -- Configuración de control
    requiere_lote               BOOLEAN NOT NULL DEFAULT false,
    requiere_vencimiento        BOOLEAN NOT NULL DEFAULT false,
    dias_alerta_vencimiento     INTEGER,
    
    -- Control y orden
    activo              BOOLEAN         NOT NULL DEFAULT true,
    orden_visualizacion INTEGER         NOT NULL DEFAULT 0,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER         NOT NULL,
    
    -- Relaciones
    CONSTRAINT fk_clase_familia FOREIGN KEY (id_familia) 
        REFERENCES familia(id_familia) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_clase_dias_alerta CHECK (dias_alerta_vencimiento > 0 OR dias_alerta_vencimiento IS NULL),
    CONSTRAINT chk_clase_orden CHECK (orden_visualizacion >= 0),
    CONSTRAINT chk_clase_venc_lote CHECK (
        requiere_vencimiento = false OR requiere_lote = true
    )
);

COMMENT ON TABLE clase IS 'CATÁLOGO: Nivel 3 de clasificación (ej: Tintes Permanentes)';

CREATE INDEX idx_clase_familia ON clase(id_familia);
CREATE INDEX idx_clase_activo ON clase(activo);
CREATE INDEX idx_clase_requiere_vencimiento ON clase(requiere_vencimiento) WHERE requiere_vencimiento = true;

-- ----------------------------------------------------------------------------
-- 1.4 MARCA
-- ----------------------------------------------------------------------------
CREATE TABLE marca (
    -- Identificación
    id_marca            SERIAL          PRIMARY KEY,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL UNIQUE,
    descripcion         TEXT,
    pais_origen         VARCHAR(100),
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER         NOT NULL
);

COMMENT ON TABLE marca IS 'CATÁLOGO: Marcas de productos';

CREATE INDEX idx_marca_activo ON marca(activo);
CREATE INDEX idx_marca_nombre ON marca(nombre);

-- ----------------------------------------------------------------------------
-- 1.5 SUCURSAL
-- ----------------------------------------------------------------------------
CREATE TABLE sucursal (
    -- Identificación
    id_sucursal         SERIAL          PRIMARY KEY,
    codigo_sucursal     VARCHAR(20)     NOT NULL UNIQUE,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL,
    direccion           TEXT            NOT NULL,
    telefono            VARCHAR(20),
    nombre_encargado    VARCHAR(100),
    
    -- Control
    activa              BOOLEAN         NOT NULL DEFAULT true,
    fecha_apertura      DATE            NOT NULL,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER         NOT NULL
);

COMMENT ON TABLE sucursal IS 'CATÁLOGO: Sucursales/ubicaciones de la empresa';

CREATE INDEX idx_sucursal_activa ON sucursal(activa);
CREATE INDEX idx_sucursal_codigo ON sucursal(codigo_sucursal);

-- ----------------------------------------------------------------------------
-- 1.6 UBICACION ⭐ NUEVO (Ubicaciones dentro de sucursales)
-- ----------------------------------------------------------------------------
CREATE TABLE ubicacion (
    -- Identificación
    id_ubicacion        SERIAL          PRIMARY KEY,
    id_sucursal         INTEGER         NOT NULL,
    codigo              VARCHAR(20)     NOT NULL,
    
    -- Información descriptiva
    nombre              VARCHAR(100)    NOT NULL,
    tipo                VARCHAR(50),    -- ALMACEN, MOSTRADOR, VITRINA, AREA_TESTERS
    descripcion         TEXT,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_ubicacion_sucursal FOREIGN KEY (id_sucursal) 
        REFERENCES sucursal(id_sucursal) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_ubicacion_codigo UNIQUE (id_sucursal, codigo)
);

COMMENT ON TABLE ubicacion IS 'CATÁLOGO: Ubicaciones físicas dentro de cada sucursal';
COMMENT ON COLUMN ubicacion.tipo IS 'ALMACEN, MOSTRADOR, VITRINA, AREA_TESTERS, REFRIGERADOR';

CREATE INDEX idx_ubicacion_sucursal ON ubicacion(id_sucursal);
CREATE INDEX idx_ubicacion_activo ON ubicacion(activo);
CREATE INDEX idx_ubicacion_tipo ON ubicacion(tipo);

-- ----------------------------------------------------------------------------
-- 1.7 ROL
-- ----------------------------------------------------------------------------
CREATE TABLE rol (
    -- Identificación
    id_rol              SERIAL          PRIMARY KEY,
    
    -- Información descriptiva
    nombre              VARCHAR(50)     NOT NULL UNIQUE,
    descripcion         TEXT,
    
    -- Permisos (JSON)
    permisos            JSONB           NOT NULL DEFAULT '{}',
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE rol IS 'CATÁLOGO: Roles y permisos del sistema';
COMMENT ON COLUMN rol.permisos IS 'Estructura JSON con permisos por módulo';

CREATE INDEX idx_rol_activo ON rol(activo);
CREATE INDEX idx_rol_permisos ON rol USING gin(permisos);

-- ----------------------------------------------------------------------------
-- 1.8 CLIENTE (Mejorado)
-- ----------------------------------------------------------------------------
CREATE TABLE cliente (
    -- Identificación
    id_cliente          SERIAL          PRIMARY KEY,
    tipo_documento      VARCHAR(20)     NOT NULL,
    numero_documento    VARCHAR(20)     NOT NULL,
    
    -- Información personal
    nombre_completo     VARCHAR(200)    NOT NULL,
    telefono            VARCHAR(20),
    email               VARCHAR(100),
    fecha_nacimiento    DATE,          -- ⭐ NUEVO
    direccion           TEXT,
    
    -- Programa de lealtad ⭐ NUEVO
    puntos_acumulados   INTEGER         NOT NULL DEFAULT 0,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_registro      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_registro INTEGER         NOT NULL,
    
    -- Constraints
    CONSTRAINT uk_cliente_documento UNIQUE (tipo_documento, numero_documento),
    CONSTRAINT chk_cliente_puntos CHECK (puntos_acumulados >= 0)
);

COMMENT ON TABLE cliente IS 'CATÁLOGO: Clientes con programa de puntos';

CREATE INDEX idx_cliente_activo ON cliente(activo);
CREATE INDEX idx_cliente_nombre ON cliente(nombre_completo);
CREATE INDEX idx_cliente_documento ON cliente(tipo_documento, numero_documento);
CREATE INDEX idx_cliente_puntos ON cliente(puntos_acumulados);

-- ----------------------------------------------------------------------------
-- 1.9 PROVEEDOR
-- ----------------------------------------------------------------------------
CREATE TABLE proveedor (
    -- Identificación
    id_proveedor        SERIAL          PRIMARY KEY,
    tipo_documento      VARCHAR(20)     NOT NULL,
    numero_documento    VARCHAR(20)     NOT NULL,
    
    -- Información empresarial
    razon_social        VARCHAR(200)    NOT NULL,
    nombre_comercial    VARCHAR(200),
    direccion           TEXT,
    telefono            VARCHAR(20),
    email               VARCHAR(100),
    
    -- Contacto
    contacto_nombre     VARCHAR(100),
    contacto_telefono   VARCHAR(20),
    contacto_email      VARCHAR(100),
    
    -- Condiciones comerciales
    dias_credito        INTEGER         DEFAULT 0,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_registro      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_registro INTEGER         NOT NULL,
    
    -- Constraints
    CONSTRAINT uk_proveedor_documento UNIQUE (tipo_documento, numero_documento),
    CONSTRAINT chk_proveedor_dias_credito CHECK (dias_credito >= 0)
);

COMMENT ON TABLE proveedor IS 'CATÁLOGO: Proveedores de la empresa';

CREATE INDEX idx_proveedor_activo ON proveedor(activo);
CREATE INDEX idx_proveedor_razon_social ON proveedor(razon_social);
CREATE INDEX idx_proveedor_documento ON proveedor(tipo_documento, numero_documento);

-- ----------------------------------------------------------------------------
-- 1.10 FORMA_PAGO ⭐ NUEVO
-- ----------------------------------------------------------------------------
CREATE TABLE forma_pago (
    -- Identificación
    id_forma_pago       SERIAL          PRIMARY KEY,
    
    -- Información descriptiva
    nombre              VARCHAR(50)     NOT NULL UNIQUE,
    descripcion         TEXT,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE forma_pago IS 'CATÁLOGO: Métodos de pago disponibles';

CREATE INDEX idx_forma_pago_activo ON forma_pago(activo);

-- ============================================================================
-- GRUPO 2: MAESTROS
-- Configuración operacional que puede cambiar y requiere historial
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 2.1 USUARIO
-- ----------------------------------------------------------------------------
CREATE TABLE usuario (
    -- Identificación
    id_usuario          SERIAL          PRIMARY KEY,
    username            VARCHAR(50)     NOT NULL UNIQUE,
    
    -- Autenticación
    password_hash       VARCHAR(255)    NOT NULL,
    
    -- Información personal
    nombre_completo     VARCHAR(200)    NOT NULL,
    email               VARCHAR(100),
    telefono            VARCHAR(20),
    
    -- Autorización
    id_rol              INTEGER         NOT NULL,
    id_sucursal_asignada INTEGER,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    ultimo_acceso       TIMESTAMP,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion INTEGER,
    
    -- Relaciones
    CONSTRAINT fk_usuario_rol FOREIGN KEY (id_rol) 
        REFERENCES rol(id_rol) ON DELETE RESTRICT,
    CONSTRAINT fk_usuario_sucursal FOREIGN KEY (id_sucursal_asignada) 
        REFERENCES sucursal(id_sucursal) ON DELETE SET NULL
);

COMMENT ON TABLE usuario IS 'MAESTRO: Usuarios del sistema';

CREATE INDEX idx_usuario_activo ON usuario(activo);
CREATE INDEX idx_usuario_rol ON usuario(id_rol);
CREATE INDEX idx_usuario_sucursal ON usuario(id_sucursal_asignada);

-- ----------------------------------------------------------------------------
-- 2.2 PRODUCTO (Concepto General)
-- ----------------------------------------------------------------------------
CREATE TABLE producto (
    -- Identificación
    id_producto         SERIAL          PRIMARY KEY,
    codigo_producto     VARCHAR(50)     NOT NULL UNIQUE,
    
    -- Clasificación
    id_clase            INTEGER         NOT NULL,
    id_marca            INTEGER,
    
    -- Información descriptiva
    nombre              VARCHAR(200)    NOT NULL,
    descripcion         TEXT,
    
    -- Información regulatoria
    registro_sanitario  VARCHAR(100),
    ingredientes        TEXT,
    modo_uso            TEXT,
    
    -- Flags de control
    requiere_refrigeracion BOOLEAN      NOT NULL DEFAULT false,
    es_tester           BOOLEAN         NOT NULL DEFAULT false,
    
    -- Multimedia
    foto_url            VARCHAR(500),
    
    -- ⭐ ATRIBUTOS FLEXIBLES (JSONB)
    atributos           JSONB           DEFAULT '{}',
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion              TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_ultima_modificacion   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_creacion         INTEGER   NOT NULL,
    id_usuario_modificacion     INTEGER   NOT NULL,
    
    -- Relaciones
    CONSTRAINT fk_producto_clase FOREIGN KEY (id_clase) 
        REFERENCES clase(id_clase) ON DELETE RESTRICT,
    CONSTRAINT fk_producto_marca FOREIGN KEY (id_marca) 
        REFERENCES marca(id_marca) ON DELETE RESTRICT
);

COMMENT ON TABLE producto IS 'MAESTRO: Productos (concepto general, no SKU específico)';
COMMENT ON COLUMN producto.atributos IS 'Atributos en JSON: schema_atributos, atributos_base, info_adicional';

CREATE INDEX idx_producto_clase ON producto(id_clase);
CREATE INDEX idx_producto_marca ON producto(id_marca);
CREATE INDEX idx_producto_activo ON producto(activo);
CREATE INDEX idx_producto_codigo ON producto(codigo_producto);
CREATE INDEX idx_producto_nombre ON producto(nombre);
CREATE INDEX idx_producto_atributos ON producto USING gin(atributos);

-- Trigger para actualizar fecha_ultima_modificacion
CREATE OR REPLACE FUNCTION actualizar_fecha_modificacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_ultima_modificacion = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_producto_modificacion
    BEFORE UPDATE ON producto
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_modificacion();

-- ----------------------------------------------------------------------------
-- 2.3 VARIANTE_PRODUCTO ⭐ NUEVO (SKU específico)
-- ----------------------------------------------------------------------------
CREATE TABLE variante_producto (
    -- Identificación
    id_variante         SERIAL          PRIMARY KEY,
    id_producto         INTEGER         NOT NULL,
    sku                 VARCHAR(50)     NOT NULL UNIQUE,
    codigo_barras       VARCHAR(50)     UNIQUE,
    
    -- Información descriptiva
    nombre_variante     VARCHAR(200)    NOT NULL,
    
    -- ⭐ ATRIBUTOS ESPECÍFICOS DE LA VARIANTE (JSONB)
    atributos_variante  JSONB           DEFAULT '{}',
    
    -- Gestión de stock
    stock_minimo        INTEGER         NOT NULL DEFAULT 0,
    stock_maximo        INTEGER         NOT NULL DEFAULT 1000,
    punto_reorden       INTEGER,
    cantidad_reorden    INTEGER,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_variante_producto FOREIGN KEY (id_producto) 
        REFERENCES producto(id_producto) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_variante_stock_minimo CHECK (stock_minimo >= 0),
    CONSTRAINT chk_variante_stock_maximo CHECK (stock_maximo >= stock_minimo),
    CONSTRAINT chk_variante_punto_reorden CHECK (punto_reorden >= stock_minimo OR punto_reorden IS NULL)
);

COMMENT ON TABLE variante_producto IS 'MAESTRO: Variantes/SKU específicos de productos';
COMMENT ON COLUMN variante_producto.atributos_variante IS 'Atributos específicos: tono, tamaño, presentación, etc.';

CREATE INDEX idx_variante_producto ON variante_producto(id_producto);
CREATE INDEX idx_variante_activo ON variante_producto(activo);
CREATE INDEX idx_variante_sku ON variante_producto(sku);
CREATE INDEX idx_variante_codigo_barras ON variante_producto(codigo_barras);
CREATE INDEX idx_variante_atributos ON variante_producto USING gin(atributos_variante);

-- ----------------------------------------------------------------------------
-- 2.4 PRECIO_PRODUCTO (SCD Tipo 2 - por VARIANTE)
-- ----------------------------------------------------------------------------
CREATE TABLE precio_producto (
    -- Identificación
    id_precio           SERIAL          PRIMARY KEY,
    id_variante         INTEGER         NOT NULL,
    
    -- ⭐ MÚLTIPLES PRECIOS
    precio_compra       DECIMAL(12,2),
    precio_venta        DECIMAL(12,2)   NOT NULL,
    precio_mayoreo      DECIMAL(12,2),
    cantidad_minima_mayoreo INTEGER,
    
    -- Vigencia temporal (SCD Tipo 2)
    vigente_desde       DATE            NOT NULL,
    vigente_hasta       DATE,
    
    -- Auditoría
    fecha_registro      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario_registro INTEGER         NOT NULL,
    motivo_cambio       TEXT,
    
    -- Relaciones
    CONSTRAINT fk_precio_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE CASCADE,
    
    -- Constraints
    CONSTRAINT chk_precio_compra CHECK (precio_compra > 0 OR precio_compra IS NULL),
    CONSTRAINT chk_precio_venta CHECK (precio_venta > 0),
    CONSTRAINT chk_precio_mayoreo CHECK (precio_mayoreo > 0 OR precio_mayoreo IS NULL),
    CONSTRAINT chk_precio_cantidad_mayoreo CHECK (
        (precio_mayoreo IS NULL AND cantidad_minima_mayoreo IS NULL) OR
        (precio_mayoreo IS NOT NULL AND cantidad_minima_mayoreo > 0)
    ),
    CONSTRAINT chk_precio_vigencia CHECK (vigente_hasta IS NULL OR vigente_hasta >= vigente_desde),
    
    -- Solo un precio vigente actual por variante
    CONSTRAINT uk_precio_vigente_actual UNIQUE (id_variante) 
        WHERE (vigente_hasta IS NULL)
);

COMMENT ON TABLE precio_producto IS 'MAESTRO: Historial de precios por variante (SCD Tipo 2)';

CREATE INDEX idx_precio_variante ON precio_producto(id_variante);
CREATE INDEX idx_precio_vigente ON precio_producto(id_variante, vigente_desde, vigente_hasta);
CREATE INDEX idx_precio_actual ON precio_producto(id_variante) WHERE vigente_hasta IS NULL;

-- Función helper: Obtener precio vigente
CREATE OR REPLACE FUNCTION obtener_precio_vigente(
    p_id_variante INTEGER,
    p_fecha DATE DEFAULT CURRENT_DATE
)
RETURNS DECIMAL(12,2) AS $$
DECLARE
    v_precio DECIMAL(12,2);
BEGIN
    SELECT precio_venta INTO v_precio
    FROM precio_producto
    WHERE id_variante = p_id_variante
      AND p_fecha >= vigente_desde
      AND (p_fecha < vigente_hasta OR vigente_hasta IS NULL)
    LIMIT 1;
    
    RETURN v_precio;
END;
$$ LANGUAGE plpgsql;

-- ----------------------------------------------------------------------------
-- 2.5 PRODUCTO_PROVEEDOR ⭐ NUEVO (Relación N:M)
-- ----------------------------------------------------------------------------
CREATE TABLE producto_proveedor (
    -- Identificación
    id                  SERIAL          PRIMARY KEY,
    id_producto         INTEGER         NOT NULL,
    id_proveedor        INTEGER         NOT NULL,
    
    -- Condiciones comerciales
    precio_compra       DECIMAL(12,2)   NOT NULL,
    cantidad_minima     INTEGER         DEFAULT 1,
    dias_entrega        INTEGER         DEFAULT 7,
    es_exclusivo        BOOLEAN         DEFAULT false,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_prod_prov_producto FOREIGN KEY (id_producto) 
        REFERENCES producto(id_producto) ON DELETE RESTRICT,
    CONSTRAINT fk_prod_prov_proveedor FOREIGN KEY (id_proveedor) 
        REFERENCES proveedor(id_proveedor) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_producto_proveedor UNIQUE (id_producto, id_proveedor),
    CONSTRAINT chk_prod_prov_precio CHECK (precio_compra > 0),
    CONSTRAINT chk_prod_prov_cantidad CHECK (cantidad_minima > 0),
    CONSTRAINT chk_prod_prov_dias CHECK (dias_entrega > 0)
);

COMMENT ON TABLE producto_proveedor IS 'MAESTRO: Relación productos-proveedores con condiciones';

CREATE INDEX idx_prod_prov_producto ON producto_proveedor(id_producto);
CREATE INDEX idx_prod_prov_proveedor ON producto_proveedor(id_proveedor);
CREATE INDEX idx_prod_prov_activo ON producto_proveedor(activo);

-- ============================================================================
-- GRUPO 3: PARQUE
-- Estado dinámico y operacional del inventario
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 3.1 LOTE ⭐ NUEVO (Entidad dedicada)
-- ----------------------------------------------------------------------------
CREATE TABLE lote (
    -- Identificación
    id_lote             SERIAL          PRIMARY KEY,
    id_variante         INTEGER         NOT NULL,
    numero_lote         VARCHAR(50)     NOT NULL,
    
    -- Información del lote
    fecha_fabricacion   DATE,
    fecha_vencimiento   DATE,
    fecha_ingreso       TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Control de cantidades
    cantidad_inicial    INTEGER         NOT NULL,
    cantidad_actual     INTEGER         NOT NULL,
    
    -- Relaciones
    CONSTRAINT fk_lote_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_lote_numero UNIQUE (id_variante, numero_lote),
    CONSTRAINT chk_lote_cantidad_inicial CHECK (cantidad_inicial > 0),
    CONSTRAINT chk_lote_cantidad_actual CHECK (cantidad_actual >= 0),
    CONSTRAINT chk_lote_cantidad_logica CHECK (cantidad_actual <= cantidad_inicial),
    CONSTRAINT chk_lote_fechas CHECK (
        fecha_vencimiento IS NULL OR 
        fecha_fabricacion IS NULL OR 
        fecha_vencimiento > fecha_fabricacion
    )
);

COMMENT ON TABLE lote IS 'PARQUE: Control de lotes por variante';

CREATE INDEX idx_lote_variante ON lote(id_variante);
CREATE INDEX idx_lote_numero ON lote(numero_lote);
CREATE INDEX idx_lote_vencimiento ON lote(fecha_vencimiento) WHERE fecha_vencimiento IS NOT NULL;
CREATE INDEX idx_lote_activo ON lote(cantidad_actual) WHERE cantidad_actual > 0;

-- ----------------------------------------------------------------------------
-- 3.2 INVENTARIO ⭐ MEJORADO (por variante + ubicación)
-- ----------------------------------------------------------------------------
CREATE TABLE inventario (
    -- Clave compuesta
    id_variante         INTEGER         NOT NULL,
    id_ubicacion        INTEGER         NOT NULL,
    
    -- Estado del inventario
    cantidad_disponible INTEGER         NOT NULL DEFAULT 0,
    cantidad_reservada  INTEGER         NOT NULL DEFAULT 0,
    cantidad_tester     INTEGER         NOT NULL DEFAULT 0,  -- ⭐ NUEVO
    
    -- Control de calidad
    fecha_ultimo_conteo DATE,
    requiere_reconteo   BOOLEAN         NOT NULL DEFAULT false,
    
    -- Auditoría
    ultima_actualizacion TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Clave primaria compuesta
    PRIMARY KEY (id_variante, id_ubicacion),
    
    -- Relaciones
    CONSTRAINT fk_inventario_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE CASCADE,
    CONSTRAINT fk_inventario_ubicacion FOREIGN KEY (id_ubicacion) 
        REFERENCES ubicacion(id_ubicacion) ON DELETE CASCADE,
    
    -- Constraints
    CONSTRAINT chk_inventario_disponible CHECK (cantidad_disponible >= -100),
    CONSTRAINT chk_inventario_reservada CHECK (cantidad_reservada >= 0),
    CONSTRAINT chk_inventario_tester CHECK (cantidad_tester >= 0)
);

COMMENT ON TABLE inventario IS 'PARQUE: Estado del inventario por variante y ubicación';
COMMENT ON COLUMN inventario.cantidad_tester IS 'Productos destinados a pruebas/muestras';

CREATE INDEX idx_inventario_variante ON inventario(id_variante);
CREATE INDEX idx_inventario_ubicacion ON inventario(id_ubicacion);
CREATE INDEX idx_inventario_disponible ON inventario(cantidad_disponible);
CREATE INDEX idx_inventario_reconteo ON inventario(requiere_reconteo) WHERE requiere_reconteo = true;

-- ============================================================================
-- GRUPO 4: BITÁCORAS (EVENTOS)
-- Registro inmutable de todas las transacciones del sistema
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 4.1 MOVIMIENTO_INVENTARIO (Event Source)
-- ----------------------------------------------------------------------------
CREATE TABLE movimiento_inventario (
    -- Identificación
    id_movimiento       SERIAL          PRIMARY KEY,
    
    -- ¿QUÉ se movió?
    id_variante         INTEGER         NOT NULL,
    id_lote             INTEGER,
    
    -- ¿CÓMO se movió?
    tipo_movimiento     VARCHAR(20)     NOT NULL,  -- ENTRADA, SALIDA
    concepto_movimiento VARCHAR(50)     NOT NULL,
    
    -- ¿CUÁNTO?
    cantidad            INTEGER         NOT NULL,
    
    -- ¿A QUÉ PRECIO/COSTO?
    precio_unitario     DECIMAL(12,2),
    costo_unitario      DECIMAL(12,2),
    
    -- ¿DÓNDE? (Ubicaciones origen/destino)
    id_ubicacion_origen  INTEGER,
    id_ubicacion_destino INTEGER,
    
    -- ¿QUIÉN y CUÁNDO?
    id_usuario          INTEGER         NOT NULL,
    fecha_movimiento    TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Trazabilidad
    id_documento_referencia INTEGER,
    tipo_documento      VARCHAR(50),
    
    -- Observaciones
    motivo              TEXT,
    observaciones       TEXT,
    
    -- Anulación
    anulado             BOOLEAN         NOT NULL DEFAULT false,
    id_movimiento_anulacion INTEGER,
    motivo_anulacion    TEXT,
    fecha_anulacion     TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_movimiento_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_lote FOREIGN KEY (id_lote) 
        REFERENCES lote(id_lote) ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_ubicacion_origen FOREIGN KEY (id_ubicacion_origen) 
        REFERENCES ubicacion(id_ubicacion) ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_ubicacion_destino FOREIGN KEY (id_ubicacion_destino) 
        REFERENCES ubicacion(id_ubicacion) ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_usuario FOREIGN KEY (id_usuario) 
        REFERENCES usuario(id_usuario) ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_anulacion FOREIGN KEY (id_movimiento_anulacion) 
        REFERENCES movimiento_inventario(id_movimiento) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_mov_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_mov_tipo CHECK (tipo_movimiento IN ('ENTRADA', 'SALIDA', 'TRASLADO')),
    CONSTRAINT chk_mov_concepto_entrada CHECK (
        tipo_movimiento != 'ENTRADA' OR 
        concepto_movimiento IN ('COMPRA', 'DEVOLUCION_CLIENTE', 'AJUSTE_POSITIVO', 'PRODUCCION')
    ),
    CONSTRAINT chk_mov_concepto_salida CHECK (
        tipo_movimiento != 'SALIDA' OR 
        concepto_movimiento IN ('VENTA', 'DEVOLUCION_PROVEEDOR', 'AJUSTE_NEGATIVO', 'MERMA', 'MUESTRA', 'CONSUMO_INTERNO')
    ),
    CONSTRAINT chk_mov_concepto_traslado CHECK (
        tipo_movimiento != 'TRASLADO' OR 
        concepto_movimiento = 'TRASLADO'
    ),
    CONSTRAINT chk_mov_traslado_ubicaciones CHECK (
        tipo_movimiento != 'TRASLADO' OR 
        (id_ubicacion_origen IS NOT NULL AND id_ubicacion_destino IS NOT NULL AND id_ubicacion_origen != id_ubicacion_destino)
    ),
    CONSTRAINT chk_mov_anulacion CHECK (
        (anulado = false) OR 
        (anulado = true AND id_movimiento_anulacion IS NOT NULL AND motivo_anulacion IS NOT NULL)
    )
);

COMMENT ON TABLE movimiento_inventario IS 'BITÁCORA: Todos los movimientos de inventario (Event Source)';
COMMENT ON COLUMN movimiento_inventario.tipo_movimiento IS 'ENTRADA, SALIDA o TRASLADO';

CREATE INDEX idx_mov_variante ON movimiento_inventario(id_variante);
CREATE INDEX idx_mov_lote ON movimiento_inventario(id_lote);
CREATE INDEX idx_mov_fecha ON movimiento_inventario(fecha_movimiento DESC);
CREATE INDEX idx_mov_tipo_concepto ON movimiento_inventario(tipo_movimiento, concepto_movimiento);
CREATE INDEX idx_mov_variante_fecha ON movimiento_inventario(id_variante, fecha_movimiento DESC);
CREATE INDEX idx_mov_no_anulado ON movimiento_inventario(id_variante) WHERE anulado = false;
CREATE INDEX idx_mov_documento ON movimiento_inventario(tipo_documento, id_documento_referencia);

-- Trigger: Actualizar inventario desde movimiento
CREATE OR REPLACE FUNCTION actualizar_inventario_desde_movimiento()
RETURNS TRIGGER AS $$
DECLARE
    v_factor INTEGER;
    v_ubicacion INTEGER;
BEGIN
    -- Determinar ubicación según tipo de movimiento
    IF NEW.tipo_movimiento = 'ENTRADA' THEN
        v_factor := 1;
        v_ubicacion := NEW.id_ubicacion_destino;
    ELSIF NEW.tipo_movimiento = 'SALIDA' THEN
        v_factor := -1;
        v_ubicacion := NEW.id_ubicacion_origen;
    ELSIF NEW.tipo_movimiento = 'TRASLADO' THEN
        -- Restar de origen
        INSERT INTO inventario (id_variante, id_ubicacion, cantidad_disponible, ultima_actualizacion)
        VALUES (NEW.id_variante, NEW.id_ubicacion_origen, -NEW.cantidad, CURRENT_TIMESTAMP)
        ON CONFLICT (id_variante, id_ubicacion) 
        DO UPDATE SET 
            cantidad_disponible = inventario.cantidad_disponible - NEW.cantidad,
            ultima_actualizacion = CURRENT_TIMESTAMP;
        
        -- Sumar a destino
        INSERT INTO inventario (id_variante, id_ubicacion, cantidad_disponible, ultima_actualizacion)
        VALUES (NEW.id_variante, NEW.id_ubicacion_destino, NEW.cantidad, CURRENT_TIMESTAMP)
        ON CONFLICT (id_variante, id_ubicacion) 
        DO UPDATE SET 
            cantidad_disponible = inventario.cantidad_disponible + NEW.cantidad,
            ultima_actualizacion = CURRENT_TIMESTAMP;
        
        RETURN NEW;
    END IF;
    
    -- Actualizar inventario para ENTRADA/SALIDA
    IF v_ubicacion IS NOT NULL THEN
        INSERT INTO inventario (id_variante, id_ubicacion, cantidad_disponible, ultima_actualizacion)
        VALUES (NEW.id_variante, v_ubicacion, v_factor * NEW.cantidad, CURRENT_TIMESTAMP)
        ON CONFLICT (id_variante, id_ubicacion) 
        DO UPDATE SET 
            cantidad_disponible = inventario.cantidad_disponible + (v_factor * NEW.cantidad),
            ultima_actualizacion = CURRENT_TIMESTAMP;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_movimiento_actualizar_inventario
    AFTER INSERT ON movimiento_inventario
    FOR EACH ROW
    WHEN (NEW.anulado = false)
    EXECUTE FUNCTION actualizar_inventario_desde_movimiento();

-- Trigger: Actualizar cantidad en lote
CREATE OR REPLACE FUNCTION actualizar_cantidad_lote()
RETURNS TRIGGER AS $$
DECLARE
    v_factor INTEGER;
BEGIN
    IF NEW.id_lote IS NULL THEN
        RETURN NEW;
    END IF;
    
    v_factor := CASE 
        WHEN NEW.tipo_movimiento = 'ENTRADA' THEN 1
        WHEN NEW.tipo_movimiento = 'SALIDA' THEN -1
        ELSE 0
    END;
    
    IF v_factor != 0 THEN
        UPDATE lote
        SET cantidad_actual = cantidad_actual + (v_factor * NEW.cantidad)
        WHERE id_lote = NEW.id_lote;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_movimiento_actualizar_lote
    AFTER INSERT ON movimiento_inventario
    FOR EACH ROW
    WHEN (NEW.anulado = false AND NEW.id_lote IS NOT NULL)
    EXECUTE FUNCTION actualizar_cantidad_lote();

-- ----------------------------------------------------------------------------
-- 4.2 VENTA
-- ----------------------------------------------------------------------------
CREATE TABLE venta (
    -- Identificación
    id_venta            SERIAL          PRIMARY KEY,
    folio               VARCHAR(50)     NOT NULL UNIQUE,
    tipo_comprobante    VARCHAR(20)     NOT NULL,
    
    -- Partes involucradas
    id_cliente          INTEGER,
    id_usuario          INTEGER         NOT NULL,
    
    -- Temporalidad
    fecha_venta         TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Montos
    subtotal            DECIMAL(12,2)   NOT NULL,
    descuento           DECIMAL(12,2)   NOT NULL DEFAULT 0,
    impuestos           DECIMAL(12,2)   NOT NULL DEFAULT 0,
    total               DECIMAL(12,2)   NOT NULL,
    
    -- Pago
    id_forma_pago       INTEGER         NOT NULL,
    estado              VARCHAR(20)     NOT NULL DEFAULT 'PENDIENTE',
    
    -- Observaciones
    observaciones       TEXT,
    
    -- Auditoría
    fecha_registro      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_venta_cliente FOREIGN KEY (id_cliente) 
        REFERENCES cliente(id_cliente) ON DELETE RESTRICT,
    CONSTRAINT fk_venta_usuario FOREIGN KEY (id_usuario) 
        REFERENCES usuario(id_usuario) ON DELETE RESTRICT,
    CONSTRAINT fk_venta_forma_pago FOREIGN KEY (id_forma_pago) 
        REFERENCES forma_pago(id_forma_pago) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_venta_estado CHECK (estado IN ('PENDIENTE', 'PAGADO', 'ANULADO')),
    CONSTRAINT chk_venta_subtotal CHECK (subtotal >= 0),
    CONSTRAINT chk_venta_descuento CHECK (descuento >= 0),
    CONSTRAINT chk_venta_impuestos CHECK (impuestos >= 0),
    CONSTRAINT chk_venta_total CHECK (total = subtotal + impuestos - descuento)
);

COMMENT ON TABLE venta IS 'BITÁCORA: Ventas realizadas';

CREATE INDEX idx_venta_fecha ON venta(fecha_venta DESC);
CREATE INDEX idx_venta_cliente ON venta(id_cliente);
CREATE INDEX idx_venta_usuario ON venta(id_usuario);
CREATE INDEX idx_venta_estado ON venta(estado);
CREATE INDEX idx_venta_folio ON venta(folio);

-- ----------------------------------------------------------------------------
-- 4.3 DETALLE_VENTA
-- ----------------------------------------------------------------------------
CREATE TABLE detalle_venta (
    -- Identificación
    id_detalle          SERIAL          PRIMARY KEY,
    id_venta            INTEGER         NOT NULL,
    numero_linea        INTEGER         NOT NULL,
    
    -- ¿QUÉ se vendió?
    id_variante         INTEGER         NOT NULL,
    
    -- ¿CUÁNTO?
    cantidad            INTEGER         NOT NULL,
    precio_unitario     DECIMAL(12,2)   NOT NULL,
    descuento           DECIMAL(12,2)   NOT NULL DEFAULT 0,
    subtotal            DECIMAL(12,2)   NOT NULL,
    
    -- Combos ⭐ NUEVO
    es_combo            BOOLEAN         NOT NULL DEFAULT false,
    id_combo            INTEGER,
    
    -- Trazabilidad
    id_movimiento       INTEGER,
    
    -- Relaciones
    CONSTRAINT fk_detalle_venta FOREIGN KEY (id_venta) 
        REFERENCES venta(id_venta) ON DELETE CASCADE,
    CONSTRAINT fk_detalle_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE RESTRICT,
    CONSTRAINT fk_detalle_movimiento FOREIGN KEY (id_movimiento) 
        REFERENCES movimiento_inventario(id_movimiento) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_detalle_venta_linea UNIQUE (id_venta, numero_linea),
    CONSTRAINT chk_detalle_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_detalle_precio CHECK (precio_unitario > 0),
    CONSTRAINT chk_detalle_descuento CHECK (descuento >= 0),
    CONSTRAINT chk_detalle_subtotal CHECK (subtotal = (cantidad * precio_unitario) - descuento)
);

COMMENT ON TABLE detalle_venta IS 'BITÁCORA: Líneas de detalle de ventas';

CREATE INDEX idx_detalle_venta ON detalle_venta(id_venta);
CREATE INDEX idx_detalle_variante ON detalle_venta(id_variante);
CREATE INDEX idx_detalle_combo ON detalle_venta(id_combo) WHERE id_combo IS NOT NULL;

-- Trigger: Crear movimiento desde detalle venta
CREATE OR REPLACE FUNCTION crear_movimiento_desde_detalle_venta()
RETURNS TRIGGER AS $$
DECLARE
    v_id_ubicacion INTEGER;
    v_id_usuario INTEGER;
    v_id_movimiento INTEGER;
BEGIN
    -- Obtener usuario de la venta
    SELECT id_usuario INTO v_id_usuario
    FROM venta 
    WHERE id_venta = NEW.id_venta;
    
    -- Obtener ubicación por defecto (primera activa) - mejorar según lógica de negocio
    SELECT id_ubicacion INTO v_id_ubicacion
    FROM ubicacion
    WHERE activo = true
    LIMIT 1;
    
    -- Crear movimiento de salida
    INSERT INTO movimiento_inventario (
        id_variante,
        tipo_movimiento,
        concepto_movimiento,
        cantidad,
        precio_unitario,
        id_ubicacion_origen,
        id_usuario,
        id_documento_referencia,
        tipo_documento
    ) VALUES (
        NEW.id_variante,
        'SALIDA',
        'VENTA',
        NEW.cantidad,
        NEW.precio_unitario,
        v_id_ubicacion,
        v_id_usuario,
        NEW.id_venta,
        'VENTA'
    )
    RETURNING id_movimiento INTO v_id_movimiento;
    
    NEW.id_movimiento := v_id_movimiento;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_detalle_venta_crear_movimiento
    BEFORE INSERT ON detalle_venta
    FOR EACH ROW
    EXECUTE FUNCTION crear_movimiento_desde_detalle_venta();

-- ----------------------------------------------------------------------------
-- 4.4 COMPRA
-- ----------------------------------------------------------------------------
CREATE TABLE compra (
    -- Identificación
    id_compra           SERIAL          PRIMARY KEY,
    folio               VARCHAR(50)     NOT NULL UNIQUE,
    
    -- Partes involucradas
    id_proveedor        INTEGER         NOT NULL,
    id_usuario          INTEGER         NOT NULL,
    
    -- Temporalidad
    fecha_compra        DATE            NOT NULL,
    fecha_entrega       DATE,
    
    -- Estado
    estado              VARCHAR(20)     NOT NULL DEFAULT 'PENDIENTE',
    
    -- Montos
    subtotal            DECIMAL(12,2)   NOT NULL,
    impuestos           DECIMAL(12,2)   NOT NULL DEFAULT 0,
    total               DECIMAL(12,2)   NOT NULL,
    
    -- Observaciones
    observaciones       TEXT,
    
    -- Auditoría
    fecha_registro      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Relaciones
    CONSTRAINT fk_compra_proveedor FOREIGN KEY (id_proveedor) 
        REFERENCES proveedor(id_proveedor) ON DELETE RESTRICT,
    CONSTRAINT fk_compra_usuario FOREIGN KEY (id_usuario) 
        REFERENCES usuario(id_usuario) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT chk_compra_estado CHECK (estado IN ('PENDIENTE', 'EN_TRANSITO', 'RECIBIDO', 'CANCELADO')),
    CONSTRAINT chk_compra_subtotal CHECK (subtotal >= 0),
    CONSTRAINT chk_compra_impuestos CHECK (impuestos >= 0),
    CONSTRAINT chk_compra_total CHECK (total = subtotal + impuestos)
);

COMMENT ON TABLE compra IS 'BITÁCORA: Compras realizadas a proveedores';

CREATE INDEX idx_compra_proveedor ON compra(id_proveedor);
CREATE INDEX idx_compra_fecha ON compra(fecha_compra);
CREATE INDEX idx_compra_estado ON compra(estado);

-- ----------------------------------------------------------------------------
-- 4.5 DETALLE_COMPRA
-- ----------------------------------------------------------------------------
CREATE TABLE detalle_compra (
    -- Identificación
    id_detalle          SERIAL          PRIMARY KEY,
    id_compra           INTEGER         NOT NULL,
    numero_linea        INTEGER         NOT NULL,
    
    -- ¿QUÉ se compró?
    id_variante         INTEGER         NOT NULL,
    
    -- ¿CUÁNTO?
    cantidad            INTEGER         NOT NULL,
    precio_unitario     DECIMAL(12,2)   NOT NULL,
    subtotal            DECIMAL(12,2)   NOT NULL,
    
    -- Lote
    id_lote             INTEGER,
    numero_lote         VARCHAR(50),
    fecha_vencimiento   DATE,
    
    -- Trazabilidad
    id_movimiento       INTEGER,
    
    -- Relaciones
    CONSTRAINT fk_detcompra_compra FOREIGN KEY (id_compra) 
        REFERENCES compra(id_compra) ON DELETE CASCADE,
    CONSTRAINT fk_detcompra_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE RESTRICT,
    CONSTRAINT fk_detcompra_lote FOREIGN KEY (id_lote) 
        REFERENCES lote(id_lote) ON DELETE RESTRICT,
    CONSTRAINT fk_detcompra_movimiento FOREIGN KEY (id_movimiento) 
        REFERENCES movimiento_inventario(id_movimiento) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_detcompra_linea UNIQUE (id_compra, numero_linea),
    CONSTRAINT chk_detcompra_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_detcompra_precio CHECK (precio_unitario > 0),
    CONSTRAINT chk_detcompra_subtotal CHECK (subtotal = cantidad * precio_unitario)
);

COMMENT ON TABLE detalle_compra IS 'BITÁCORA: Líneas de detalle de compras';

CREATE INDEX idx_detcompra_compra ON detalle_compra(id_compra);
CREATE INDEX idx_detcompra_variante ON detalle_compra(id_variante);
CREATE INDEX idx_detcompra_lote ON detalle_compra(id_lote);

-- Trigger: Crear lote y movimiento desde detalle compra
CREATE OR REPLACE FUNCTION crear_movimiento_desde_detalle_compra()
RETURNS TRIGGER AS $$
DECLARE
    v_id_ubicacion INTEGER;
    v_id_usuario INTEGER;
    v_id_movimiento INTEGER;
    v_id_lote INTEGER;
BEGIN
    -- Obtener usuario de la compra
    SELECT id_usuario INTO v_id_usuario
    FROM compra 
    WHERE id_compra = NEW.id_compra;
    
    -- Obtener ubicación por defecto (almacén)
    SELECT id_ubicacion INTO v_id_ubicacion
    FROM ubicacion
    WHERE tipo = 'ALMACEN' AND activo = true
    LIMIT 1;
    
    -- Crear lote si se proporcionó número de lote
    IF NEW.numero_lote IS NOT NULL THEN
        INSERT INTO lote (
            id_variante,
            numero_lote,
            fecha_vencimiento,
            cantidad_inicial,
            cantidad_actual
        ) VALUES (
            NEW.id_variante,
            NEW.numero_lote,
            NEW.fecha_vencimiento,
            NEW.cantidad,
            NEW.cantidad
        )
        RETURNING id_lote INTO v_id_lote;
        
        NEW.id_lote := v_id_lote;
    END IF;
    
    -- Crear movimiento de entrada
    INSERT INTO movimiento_inventario (
        id_variante,
        id_lote,
        tipo_movimiento,
        concepto_movimiento,
        cantidad,
        costo_unitario,
        id_ubicacion_destino,
        id_usuario,
        id_documento_referencia,
        tipo_documento
    ) VALUES (
        NEW.id_variante,
        NEW.id_lote,
        'ENTRADA',
        'COMPRA',
        NEW.cantidad,
        NEW.precio_unitario,
        v_id_ubicacion,
        v_id_usuario,
        NEW.id_compra,
        'COMPRA'
    )
    RETURNING id_movimiento INTO v_id_movimiento;
    
    NEW.id_movimiento := v_id_movimiento;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_detalle_compra_crear_movimiento
    BEFORE INSERT ON detalle_compra
    FOR EACH ROW
    EXECUTE FUNCTION crear_movimiento_desde_detalle_compra();

-- ----------------------------------------------------------------------------
-- 4.6 COMBO ⭐ NUEVO
-- ----------------------------------------------------------------------------
CREATE TABLE combo (
    -- Identificación
    id_combo            SERIAL          PRIMARY KEY,
    codigo_combo        VARCHAR(50)     NOT NULL UNIQUE,
    
    -- Información descriptiva
    nombre              VARCHAR(200)    NOT NULL,
    descripcion         TEXT,
    
    -- Precio
    precio_combo        DECIMAL(12,2)   NOT NULL,
    descuento_porcentaje DECIMAL(5,2),
    
    -- Vigencia
    fecha_inicio        DATE            NOT NULL,
    fecha_fin           DATE,
    
    -- Control
    activo              BOOLEAN         NOT NULL DEFAULT true,
    
    -- Auditoría
    fecha_creacion      TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT chk_combo_precio CHECK (precio_combo > 0),
    CONSTRAINT chk_combo_descuento CHECK (descuento_porcentaje >= 0 AND descuento_porcentaje <= 100),
    CONSTRAINT chk_combo_vigencia CHECK (fecha_fin IS NULL OR fecha_fin >= fecha_inicio)
);

COMMENT ON TABLE combo IS 'MAESTRO: Combos/paquetes promocionales';

CREATE INDEX idx_combo_activo ON combo(activo);
CREATE INDEX idx_combo_vigencia ON combo(fecha_inicio, fecha_fin);

-- ----------------------------------------------------------------------------
-- 4.7 DETALLE_COMBO ⭐ NUEVO
-- ----------------------------------------------------------------------------
CREATE TABLE detalle_combo (
    -- Identificación
    id_detalle_combo    SERIAL          PRIMARY KEY,
    id_combo            INTEGER         NOT NULL,
    
    -- Variante incluida
    id_variante         INTEGER         NOT NULL,
    cantidad            INTEGER         NOT NULL DEFAULT 1,
    
    -- Relaciones
    CONSTRAINT fk_detcombo_combo FOREIGN KEY (id_combo) 
        REFERENCES combo(id_combo) ON DELETE CASCADE,
    CONSTRAINT fk_detcombo_variante FOREIGN KEY (id_variante) 
        REFERENCES variante_producto(id_variante) ON DELETE RESTRICT,
    
    -- Constraints
    CONSTRAINT uk_detcombo_variante UNIQUE (id_combo, id_variante),
    CONSTRAINT chk_detcombo_cantidad CHECK (cantidad > 0)
);

COMMENT ON TABLE detalle_combo IS 'MAESTRO: Productos que componen cada combo';

CREATE INDEX idx_detcombo_combo ON detalle_combo(id_combo);
CREATE INDEX idx_detcombo_variante ON detalle_combo(id_variante);

-- ============================================================================
-- VISTAS ÚTILES
-- ============================================================================

-- Vista: Productos con stock bajo
CREATE OR REPLACE VIEW v_productos_stock_bajo AS
SELECT 
    v.id_variante,
    p.nombre as producto,
    v.nombre_variante,
    v.sku,
    v.stock_minimo,
    v.punto_reorden,
    SUM(i.cantidad_disponible) as stock_total,
    u.nombre as ubicacion_principal,
    CASE 
        WHEN SUM(i.cantidad_disponible) <= 0 THEN 'AGOTADO'
        WHEN SUM(i.cantidad_disponible) <= v.stock_minimo THEN 'CRITICO'
        WHEN SUM(i.cantidad_disponible) <= v.punto_reorden THEN 'BAJO'
        ELSE 'NORMAL'
    END as estado_stock
FROM variante_producto v
JOIN producto p ON v.id_producto = p.id_producto
LEFT JOIN inventario i ON v.id_variante = i.id_variante
LEFT JOIN ubicacion u ON i.id_ubicacion = u.id_ubicacion
WHERE v.activo = true
GROUP BY v.id_variante, p.nombre, v.nombre_variante, v.sku, v.stock_minimo, v.punto_reorden, u.nombre
HAVING SUM(i.cantidad_disponible) <= v.punto_reorden OR SUM(i.cantidad_disponible) <= v.stock_minimo
ORDER BY 
    CASE 
        WHEN SUM(i.cantidad_disponible) <= 0 THEN 1
        WHEN SUM(i.cantidad_disponible) <= v.stock_minimo THEN 2
        WHEN SUM(i.cantidad_disponible) <= v.punto_reorden THEN 3
        ELSE 4
    END,
    SUM(i.cantidad_disponible);

-- Vista: Lotes próximos a vencer
CREATE OR REPLACE VIEW v_lotes_por_vencer AS
SELECT 
    l.id_lote,
    v.nombre_variante,
    p.nombre as producto,
    l.numero_lote,
    l.fecha_vencimiento,
    l.cantidad_actual,
    CURRENT_DATE - l.fecha_vencimiento as dias_para_vencer,
    CASE 
        WHEN l.fecha_vencimiento < CURRENT_DATE THEN 'VENCIDO'
        WHEN l.fecha_vencimiento <= CURRENT_DATE + INTERVAL '7 days' THEN 'CRITICO'
        WHEN l.fecha_vencimiento <= CURRENT_DATE + INTERVAL '30 days' THEN 'PROXIMO'
        ELSE 'NORMAL'
    END as estado_vencimiento
FROM lote l
JOIN variante_producto v ON l.id_variante = v.id_variante
JOIN producto p ON v.id_producto = p.id_producto
WHERE l.fecha_vencimiento IS NOT NULL
  AND l.cantidad_actual > 0
  AND l.fecha_vencimiento <= CURRENT_DATE + INTERVAL '30 days'
ORDER BY l.fecha_vencimiento;

-- Vista: Ventas del día
CREATE OR REPLACE VIEW v_ventas_diarias AS
SELECT 
    DATE(v.fecha_venta) as fecha,
    COUNT(DISTINCT v.id_venta) as num_ventas,
    COUNT(DISTINCT v.id_cliente) as num_clientes,
    SUM(v.total) as total_vendido,
    SUM(v.subtotal) as subtotal,
    SUM(v.impuestos) as impuestos
FROM venta v
WHERE v.estado != 'ANULADO'
GROUP BY DATE(v.fecha_venta)
ORDER BY fecha DESC;

-- Vista: Top productos más vendidos
CREATE OR REPLACE VIEW v_top_productos_vendidos AS
SELECT 
    v.id_variante,
    p.nombre as producto,
    v.nombre_variante,
    m.nombre as marca,
    SUM(dv.cantidad) as unidades_vendidas,
    SUM(dv.subtotal) as monto_total,
    COUNT(DISTINCT dv.id_venta) as num_transacciones
FROM detalle_venta dv
JOIN variante_producto v ON dv.id_variante = v.id_variante
JOIN producto p ON v.id_producto = p.id_producto
LEFT JOIN marca m ON p.id_marca = m.id_marca
JOIN venta ve ON dv.id_venta = ve.id_venta
WHERE ve.estado != 'ANULADO'
  AND ve.fecha_venta >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY v.id_variante, p.nombre, v.nombre_variante, m.nombre
ORDER BY unidades_vendidas DESC
LIMIT 50;

-- ============================================================================
-- DATOS INICIALES
-- ============================================================================

-- Roles
INSERT INTO rol (nombre, descripcion, permisos) VALUES
('ADMINISTRADOR', 'Acceso total al sistema', 
 '{"ventas":{"crear":true,"modificar":true,"anular":true},"compras":{"crear":true},"inventario":{"ajustar":true},"reportes":{"todos":true}}'::jsonb),
('VENDEDOR', 'Realiza ventas y consulta stock',
 '{"ventas":{"crear":true},"inventario":{"consultar":true}}'::jsonb),
('ALMACENERO', 'Gestiona inventario y recepción',
 '{"compras":{"recibir":true},"inventario":{"ajustar":true,"conteo":true}}'::jsonb);

-- Segmentos
INSERT INTO segmento (codigo, nombre, margen_objetivo, id_usuario_creacion, orden_visualizacion) VALUES
('SEG_001', 'Cuidado Capilar', 35.00, 1, 1),
('SEG_002', 'Cuidado de Piel', 40.00, 1, 2),
('SEG_003', 'Maquillaje', 45.00, 1, 3);

-- Formas de pago
INSERT INTO forma_pago (nombre, descripcion) VALUES
('EFECTIVO', 'Pago en efectivo'),
('TARJETA_DEBITO', 'Tarjeta de débito'),
('TARJETA_CREDITO', 'Tarjeta de crédito'),
('TRANSFERENCIA', 'Transferencia bancaria'),
('YAPE', 'Yape'),
('PLIN', 'Plin');

-- ============================================================================
-- FIN DEL SCRIPT
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE '============================================================';
    RAISE NOTICE 'MODELO HÍBRIDO MEJORADO CREADO EXITOSAMENTE';
    RAISE NOTICE '============================================================';
    RAISE NOTICE 'Total de tablas: 24';
    RAISE NOTICE '  - Catálogos: 10';
    RAISE NOTICE '  - Maestros: 5';
    RAISE NOTICE '  - Parque: 2';
    RAISE NOTICE '  - Bitácoras: 7';
    RAISE NOTICE '';
    RAISE NOTICE 'Funciones: 6';
    RAISE NOTICE 'Triggers: 5';
    RAISE NOTICE 'Vistas: 4';
    RAISE NOTICE '';
    RAISE NOTICE 'NOVEDADES:';
    RAISE NOTICE '  ⭐ VARIANTE_PRODUCTO (productos con múltiples SKUs)';
    RAISE NOTICE '  ⭐ LOTE (control de vencimientos)';
    RAISE NOTICE '  ⭐ UBICACION (multi-ubicación)';
    RAISE NOTICE '  ⭐ PRODUCTO_PROVEEDOR (relación N:M)';
    RAISE NOTICE '  ⭐ COMBO (paquetes promocionales)';
    RAISE NOTICE '  ⭐ FORMA_PAGO (métodos de pago)';
    RAISE NOTICE '  ⭐ Cliente con puntos';
    RAISE NOTICE '  ⭐ Precios múltiples (compra, venta, mayoreo)';
    RAISE NOTICE '  ⭐ JSONB en producto y variante';
    RAISE NOTICE '============================================================';
END $$;
