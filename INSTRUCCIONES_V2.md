# Instrucciones para Usar TMS v2

## Pasos para Ejecutar

### 1. Generar Datos de Ejemplo
```bash
cd Api
python generate_sample_data.py
```

Esto creará:
- 3 usuarios (admin, chofer01, chofer02)
- 5 vehículos
- 3 clientes
- 5 pedidos de ejemplo
- 4 items de pedidos

### 2. Iniciar API v2
```bash
cd Api
python main_v2.py
# O
python -m uvicorn main_v2:app --reload --port 8001
```

La API estará disponible en: `http://localhost:8001`

### 3. Iniciar Frontend
```bash
cd WebSite
npm start
```

El frontend estará en: `http://localhost:3000`

## Credenciales

- **Admin**: `admin` / `admin123`
- **Chofer 1**: `chofer01` / `chofer123`
- **Chofer 2**: `chofer02` / `chofer123`

## Flujo Completo

### 1. Planeación Nocturna (Admin)

#### a) Cargar Pedidos desde Excel
1. Ir a "Carga de Pedidos"
2. Seleccionar archivo Excel con hoja "PEDIDOS"
3. Columnas requeridas:
   - `pedido_id` (ej: ORD-001)
   - `cliente` (ej: Farmacias del Ahorro)
   - `direccion_texto` (ej: Av. Juarez 150, Centro, Monterrey)
4. Clic en "Cargar Pedidos"

#### b) Agrupar Pedidos en Órdenes de Carga
1. Ir a "Agrupación"
2. Seleccionar pedidos pendientes (checkboxes)
3. Seleccionar vehículo
4. Seleccionar chofer
5. Clic en "Crear Orden de Carga"

### 2. Carga en Almacén (Chofer)

1. Chofer inicia sesión
2. Ve lista de órdenes de carga asignadas
3. Consulta detalle de carga (items a subir)
4. Confirma carga → Estado cambia a "En_Ruta"

### 3. Ejecución (App Móvil)

1. Chofer inicia ruta → Sistema genera secuencia optimizada
2. Chofer sigue la ruta:
   - Registra checkpoint "Llegada"
   - Registra evidencia de entrega (fotos, firma)
   - Registra checkpoint "Confirmación_Entrega"
3. Al finalizar última parada:
   - Sistema detecta rechazos
   - Sugiere retorno al almacén si hay rechazos

## Endpoints API v2

### Autenticación
- `POST /api/v2/auth/login` - Login
- `POST /api/v2/auth/logout` - Logout

### Pedidos
- `POST /api/v2/orders/upload-excel` - Cargar pedidos
- `GET /api/v2/orders?status=...` - Listar pedidos

### Órdenes de Carga
- `POST /api/v2/load-orders` - Crear orden de carga
- `GET /api/v2/load-orders` - Listar órdenes
- `GET /api/v2/load-orders/{id}/detail` - Detalle para App
- `POST /api/v2/load-orders/{id}/confirm-load` - Confirmar carga
- `POST /api/v2/load-orders/{id}/start-route` - Iniciar ruta
- `POST /api/v2/load-orders/{id}/finish-route` - Finalizar ruta

### Checkpoints y Evidencias
- `POST /api/v2/checkpoints` - Registrar checkpoint
- `POST /api/v2/delivery-evidence` - Registrar evidencia

### Dashboard
- `GET /api/v2/dashboard` - Estadísticas

## Archivos de Datos

Los datos se guardan en `Api/data/`:
- `users.json` - Usuarios
- `vehicles.json` - Vehículos
- `customers.json` - Clientes
- `orders.json` - Pedidos
- `order_items.json` - Items de pedidos
- `load_orders.json` - Órdenes de carga
- `route_stops.json` - Paradas de ruta
- `checkpoints.json` - Checkpoints GPS
- `delivery_evidence.json` - Evidencias de entrega
