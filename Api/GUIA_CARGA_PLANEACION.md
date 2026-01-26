# Guía para Cargar Planeación - Sistema TMS

## 📋 Estructura de Datos Requerida

El sistema espera un archivo **JSON** con la siguiente estructura:

```json
{
  "planeaciones": [...],
  "rutas": [...],
  "paradas": [...]
}
```

## 📊 Hojas del Excel / Estructura de Datos

### 1. PLANEACIONES

| Campo | Tipo | Requerido | Descripción | Valores Permitidos |
|-------|------|-----------|-------------|-------------------|
| fecha | string | Sí | Fecha de la planeación | Formato: YYYY-MM-DD |
| ruta_id | integer | Sí | ID de la ruta asociada | Número entero |
| estado | string | No | Estado de la planeación | pendiente, en_proceso, finalizado |

**Ejemplo:**
```json
{
  "fecha": "2026-01-26",
  "ruta_id": 1,
  "estado": "pendiente"
}
```

### 2. RUTAS

| Campo | Tipo | Requerido | Descripción | Valores Permitidos |
|-------|------|-----------|-------------|-------------------|
| chofer_id | integer | Sí | ID del chofer asignado | Número entero (debe existir en usuarios) |
| vehiculo | string | Sí | Identificación del vehículo | Texto libre |
| lista_de_paradas | array | No | Lista de IDs de paradas | Array de enteros: [1,2,3] |

**Ejemplo:**
```json
{
  "chofer_id": 2,
  "vehiculo": "Camion-003",
  "lista_de_paradas": [1, 2, 3, 4]
}
```

### 3. PARADAS

| Campo | Tipo | Requerido | Descripción | Valores Permitidos |
|-------|------|-----------|-------------|-------------------|
| ruta_id | integer | Sí | ID de la ruta a la que pertenece | Número entero |
| cliente | string | Sí | Nombre del cliente | Texto libre |
| direccion | string | Sí | Dirección completa | Texto libre |
| coordenadas | string | No | Coordenadas GPS | Formato: "lat,lon" |
| orden_entrega | integer | Sí | Orden de entrega (1, 2, 3...) | Número entero |
| estado | string | No | Estado de la parada | en_espera, entregado, incidente, en_proceso |

**Ejemplo:**
```json
{
  "ruta_id": 1,
  "cliente": "Supermercado Central",
  "direccion": "Av. Reforma 500, Col. Centro",
  "coordenadas": "19.4326,-99.1332",
  "orden_entrega": 1,
  "estado": "en_espera"
}
```

## 🔄 Proceso de Carga

1. **Preparar los datos** en Excel usando la plantilla `PLANTILLA_CARGA_PLANEACION.xlsx`
2. **Completar las hojas** PLANEACIONES, RUTAS y PARADAS con tus datos
3. **Subir el archivo Excel** directamente en la pantalla "Carga de Planeación"
4. **El sistema procesará automáticamente** el Excel y cargará los datos
5. **Revisar los resultados** mostrados después de la carga

## ⚠️ Validaciones Importantes

- Los `chofer_id` deben existir en la tabla de usuarios
- Los `ruta_id` en paradas deben coincidir con los `ruta_id` en rutas
- El `orden_entrega` determina el orden de las entregas
- Las coordenadas deben estar en formato: `"latitud,longitud"` (sin espacios)

## 📝 Archivos de Ejemplo

- **PLANTILLA_CARGA_PLANEACION.xlsx**: Archivo Excel listo para usar con la estructura correcta
- **ejemplo_layout.json**: Ejemplo en formato JSON (para referencia)

## 🔗 Relaciones entre Tablas

```
PLANEACIONES
  └── ruta_id → RUTAS.id

RUTAS
  ├── chofer_id → USUARIOS.id
  └── lista_de_paradas → [PARADAS.id, ...]

PARADAS
  └── ruta_id → RUTAS.id
```

## 💡 Consejos

1. **Orden de carga**: Primero crea las rutas, luego las paradas que las referencian
2. **IDs**: No incluyas el campo `id` en el JSON, se generan automáticamente
3. **Fechas**: Usa formato ISO: YYYY-MM-DD
4. **Coordenadas**: Puedes obtenerlas de Google Maps (clic derecho → coordenadas)
