# Migración a Nueva Estructura de Datos

## Cambios Realizados

### 1. Nueva Carpeta de Base de Datos
- **Antes**: `Api/data/` con archivos: usuarios.json, planeaciones.json, rutas.json, paradas.json, historial.json
- **Ahora**: `Api/db/` con archivos:
  - `usuarios.json` - Usuarios con campo "usuario" y "permisos"
  - `pedidos.json` - Pedidos con estructura completa
  - `planeacion.json` - Planeaciones con ruta_optimizada
  - `entregas_evidencias.json` - Entregas con evidencias completas
  - `config_logistica.json` - Configuración del sistema

### 2. Nuevas Funciones de Storage
- `load_from_json(entity)` - Carga datos desde JSON
- `save_to_json(entity, data)` - Guarda datos en JSON
- Actualización automática cada vez que se modifica un registro

### 3. Nuevos Modelos Pydantic
- **Usuario**: Ahora usa campo "usuario" en lugar de "nombre" para login
- **Pedido**: Nueva entidad con coordenadas, detalles de SKUs, peso, volumen
- **Planeacion**: Con planeacion_id, ruta_optimizada (array de paradas)
- **EntregaEvidencia**: Con evidencias completas (fotos, firma, geolocalización)
- **ConfigLogistica**: Configuración del sistema

### 4. Nuevos Endpoints

#### Pedidos
- `GET /api/pedidos` - Listar pedidos
- `GET /api/pedidos/{pedido_id}` - Obtener pedido
- `POST /api/pedidos` - Crear pedido

#### Entregas y Evidencias
- `POST /api/entregas` - Registrar entrega (desde App Móvil)
- `GET /api/entregas` - Listar entregas con filtros
- `GET /api/entregas/{entrega_id}` - Obtener entrega
- `PATCH /api/entregas/{entrega_id}` - Actualizar entrega

#### Configuración
- `GET /api/config` - Obtener configuración logística
- `PUT /api/config` - Actualizar configuración

### 5. Actualización de Login
- **Campo cambiado**: De "nombre" a "usuario"
- **Usuarios de ejemplo**:
  - admin_logistica / admin123
  - chofer_01 / chofer123

### 6. Procesador de Excel Actualizado
- Ahora procesa hojas: **PLANEACION** y **PEDIDOS**
- Genera datos en el nuevo formato
- Plantilla Excel actualizada: `PLANTILLA_CARGA_PLANEACION.xlsx`

## Estructura de Datos

### Usuarios
```json
{
  "id": 1,
  "usuario": "admin_logistica",
  "password": "admin123",
  "nombre": "Carlos Perez",
  "rol": "admin",
  "permisos": ["cargar_layout", "ver_historico", "gestionar_usuarios"]
}
```

### Pedidos
```json
{
  "pedido_id": "ORD-5520",
  "cliente": "Farmacias del Ahorro",
  "direccion_texto": "Av. Juarez 150, Centro, Monterrey, CP 64000",
  "coordenadas": { "lat": 25.6714, "lng": -100.3095 },
  "estado_geocodificacion": "exitoso",
  "detalles": [
    { "sku": "ACE-001", "descripcion": "Aceite Vegetal 1L", "cantidad_pedida": 10, "unidad": "Cajas" }
  ],
  "peso_total_kg": 45.0,
  "volumen_total_m3": 0.8
}
```

### Planeación
```json
{
  "planeacion_id": "PLAN-2024-001",
  "fecha_creacion": "2024-05-20T08:00:00",
  "chofer_id": 2,
  "vehiculo_placas": "XYZ-1234",
  "estado_viaje": "en_ruta",
  "ruta_optimizada": [
    {
      "orden_visita": 1,
      "pedido_id": "ORD-5520",
      "estado_parada": "pendiente",
      "hora_estimada_llegada": "09:30:00",
      "validacion_carga_almacen": true
    }
  ]
}
```

### Entregas y Evidencias
```json
{
  "entrega_id": "EV-9901",
  "pedido_id": "ORD-5520",
  "planeacion_id": "PLAN-2024-001",
  "estatus_final": "entregado_parcial",
  "fecha_hora_entrega": "2024-05-20T09:45:12",
  "detalles_recibidos": [
    { "sku": "ACE-001", "cantidad_recibida": 10, "novedad": "ok" }
  ],
  "evidencias": {
    "foto_fachada_url": "https://storage.com/foto1.jpg",
    "foto_mercancia_url": "https://storage.com/foto2.jpg",
    "firma_base64": "data:image/png;base64,...",
    "geolocalizacion_real": { "lat": 25.6715, "lng": -100.3096 }
  },
  "incidente_reportado": "El cliente rechazo un garrafon por daño en empaque",
  "pago_transportista_autorizado": false
}
```

## Notas Importantes

1. **Los archivos se actualizan automáticamente** cada vez que se crea, actualiza o elimina un registro
2. **Los IDs se generan automáticamente** si no se proporcionan
3. **La estructura es compatible** con la App Móvil para registrar entregas
4. **El Excel ahora usa hojas PLANEACION y PEDIDOS** en lugar de PLANEACIONES, RUTAS, PARADAS

## Próximos Pasos

1. Reiniciar la API para que use la nueva estructura
2. Actualizar la App Móvil para usar los nuevos endpoints de entregas
3. Probar la carga de Excel con la nueva plantilla
