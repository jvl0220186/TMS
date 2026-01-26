# TMS API v2 - Nueva Estructura

## Flujo: Planeación Nocturna → Carga → Ejecución

### Estructura de Entidades

1. **Usuarios y Seguridad**
   - `users`: Administradores y Choferes
   - `sessions`: Tokens de sesión

2. **Catálogos Base**
   - `vehicles`: Vehículos con capacidad
   - `customers`: Clientes con direcciones por defecto

3. **Gestión de Pedidos (WMS)**
   - `orders`: Pedidos del WMS con geocodificación
   - `order_items`: Items de cada pedido

4. **Órdenes de Carga**
   - `load_orders`: Agrupación de pedidos asignada a vehículo/chofer

5. **Ejecución y Trazabilidad**
   - `route_stops`: Secuencia optimizada de paradas
   - `checkpoints`: Eventos GPS (Llegada, Entrega, Inicio_Viaje)
   - `delivery_evidence`: Evidencias de entrega (fotos, firma)

## Endpoints Principales

### Autenticación
- `POST /api/v2/auth/login` - Login
- `POST /api/v2/auth/logout` - Logout

### Carga de Pedidos
- `POST /api/v2/orders/upload-excel` - Cargar pedidos desde Excel
- `GET /api/v2/orders` - Listar pedidos

### Agrupación
- `POST /api/v2/load-orders` - Crear orden de carga
- `GET /api/v2/load-orders/{id}/detail` - Detalle para App

### Proceso de Carga
- `POST /api/v2/load-orders/{id}/confirm-load` - Confirmar carga

### Optimización
- `POST /api/v2/load-orders/{id}/start-route` - Iniciar ruta (genera secuencia)

### Checkpoints
- `POST /api/v2/checkpoints` - Registrar checkpoint
- `POST /api/v2/delivery-evidence` - Registrar evidencia

### Cierre
- `POST /api/v2/load-orders/{id}/finish-route` - Finalizar ruta

## Cómo Usar

1. **Generar datos de ejemplo:**
   ```bash
   python generate_sample_data.py
   ```

2. **Iniciar API:**
   ```bash
   python main_v2.py
   # O
   python -m uvicorn main_v2:app --reload
   ```

3. **Login:**
   - Admin: `admin` / `admin123`
   - Chofer: `chofer01` / `chofer123`

## Flujo Completo

1. **Planeación Nocturna (Admin):**
   - Cargar pedidos desde Excel → `POST /api/v2/orders/upload-excel`
   - Agrupar pedidos en load_orders → `POST /api/v2/load-orders`

2. **Carga (Almacén):**
   - Chofer consulta detalle → `GET /api/v2/load-orders/{id}/detail`
   - Confirma carga → `POST /api/v2/load-orders/{id}/confirm-load`

3. **Ejecución (App Móvil):**
   - Iniciar ruta → `POST /api/v2/load-orders/{id}/start-route`
   - Registrar checkpoints → `POST /api/v2/checkpoints`
   - Registrar entregas → `POST /api/v2/delivery-evidence`
   - Finalizar ruta → `POST /api/v2/load-orders/{id}/finish-route`
