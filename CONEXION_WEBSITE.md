# Conexión del Website con la Nueva Estructura

## ✅ Endpoints Conectados

### 1. **Autenticación**
- ✅ `POST /api/auth/login` - Usa campo "usuario" en lugar de "nombre"
- ✅ `GET /api/auth/validate` - Validación de token

### 2. **Dashboard**
- ✅ `GET /api/reportes/dashboard` - Estadísticas actualizadas:
  - `total_planeaciones` (antes: total_rutas)
  - `planeaciones_activas` (antes: rutas_activas)
  - `entregas_completadas` (de entregas_evidencias)
  - `entregas_parciales` (nuevo)
  - `entregas_pendientes`
  - `incidencias`
  - `total_pedidos` (nuevo)
  - `planeaciones_pendientes`

### 3. **Planeación**
- ✅ `GET /api/planeacion` - Lista planeaciones con filtros (chofer_id, estado_viaje)
- ✅ `GET /api/planeacion/{planeacion_id}` - Obtener planeación específica
- ✅ `POST /api/planeacion/cargar-excel` - Cargar Excel con nueva estructura

### 4. **Monitor de Repartos**
- ✅ Actualizado para usar `GET /api/planeacion` con `estado_viaje=en_ruta`
- ✅ Muestra planeaciones activas en lugar de rutas
- ✅ Progreso calculado desde `ruta_optimizada` y entregas

### 5. **Carga en Almacén**
- ✅ Usa `GET /api/planeacion` con `estado_viaje=pendiente`
- ✅ Muestra información de planeación (planeacion_id, vehiculo_placas, fecha_creacion)

### 6. **Historial y Evidencias**
- ✅ `GET /api/entregas` - Lista entregas con filtros:
  - `pedido_id`
  - `planeacion_id`
  - `estatus_final` (pendiente, entregado_completo, entregado_parcial, rechazado, incidente)
- ✅ `GET /api/entregas/{entrega_id}` - Detalles de entrega
- ✅ Modal muestra:
  - Evidencias (fotos, firma, geolocalización)
  - Detalles recibidos (SKUs, cantidades)
  - Incidentes reportados

### 7. **Nuevos Endpoints Disponibles**
- ✅ `GET /api/pedidos` - Listar pedidos
- ✅ `GET /api/pedidos/{pedido_id}` - Obtener pedido
- ✅ `POST /api/pedidos` - Crear pedido (admin)
- ✅ `POST /api/entregas` - Registrar entrega (desde App Móvil)
- ✅ `PATCH /api/entregas/{entrega_id}` - Actualizar entrega
- ✅ `GET /api/config` - Obtener configuración logística
- ✅ `PUT /api/config` - Actualizar configuración

## 📋 Archivos Actualizados

### Backend (Api/)
- ✅ `main.py` - Todos los endpoints actualizados
- ✅ `models.py` - Nuevos modelos Pydantic
- ✅ `storage.py` - Funciones save_to_json() y load_from_json()
- ✅ `excel_processor.py` - Procesa nuevo formato Excel

### Frontend (WebSite/src/)
- ✅ `services/apiService.js` - Métodos actualizados para nuevos endpoints
- ✅ `screens/Dashboard.jsx` - Usa nuevas estadísticas
- ✅ `screens/MonitorRepartosScreen.jsx` - Usa planeaciones en lugar de rutas
- ✅ `screens/CargaAlmacenScreen.jsx` - Usa nueva estructura de planeación
- ✅ `screens/HistorialScreen.jsx` - Usa entregas_evidencias
- ✅ `screens/LoginScreen.jsx` - Usa campo "usuario"
- ✅ `contexts/AuthContext.jsx` - Usa campo "usuario"

## 🔄 Cambios de Estructura

### Antes → Ahora

**Dashboard:**
- `total_rutas` → `total_planeaciones`
- `rutas_activas` → `planeaciones_activas`

**Monitor:**
- `GET /api/rutas` → `GET /api/planeacion?estado_viaje=en_ruta`
- `ruta.id` → `planeacion.planeacion_id`
- `ruta.vehiculo` → `planeacion.vehiculo_placas`

**Historial:**
- `GET /api/reportes/entregas` → `GET /api/entregas`
- `entrega.id` → `entrega.entrega_id`
- `entrega.estado` → `entrega.estatus_final`
- `entrega.fecha_entrega` → `entrega.fecha_hora_entrega`
- `entrega.evidencia_url` → `entrega.evidencias.foto_fachada_url`
- `entrega.firma_base64` → `entrega.evidencias.firma_base64`

## 🚀 Cómo Probar

1. **Iniciar API:**
   ```bash
   cd Api
   python -m uvicorn main:app --reload
   ```

2. **Iniciar Website:**
   ```bash
   cd WebSite
   npm start
   ```

3. **Login:**
   - Usuario: `admin_logistica`
   - Password: `admin123`

4. **Probar Funcionalidades:**
   - ✅ Dashboard muestra estadísticas correctas
   - ✅ Monitor muestra planeaciones activas
   - ✅ Carga de Excel funciona con nueva estructura
   - ✅ Historial muestra entregas con evidencias

## 📝 Notas

- Los endpoints antiguos de `/api/rutas` y `/api/entregas/{parada_id}` todavía existen para compatibilidad, pero se recomienda usar los nuevos endpoints
- El historial ahora se deriva de las entregas, no hay archivo `historial.json` separado
- Todos los archivos JSON se actualizan automáticamente cuando se crean/modifican registros
