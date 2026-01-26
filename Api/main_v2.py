"""
FastAPI - Sistema TMS v2
Flujo: Planeación Nocturna → Carga → Ejecución
"""
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import os
import hashlib
import secrets
from datetime import datetime
import uvicorn

from models_v2 import *
from storage_v2 import JSONStorageV2
from excel_processor import procesar_excel
from route_optimizer import optimizar_rutas

app = FastAPI(title="TMS API v2", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Storage
storage = JSONStorageV2()

# Security
security = HTTPBearer()

def hash_password(password: str) -> str:
    """Hash simple de contraseña (en producción usar bcrypt)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    """Verificar contraseña"""
    return hash_password(password) == password_hash

def create_token() -> str:
    """Crear token de sesión"""
    return secrets.token_urlsafe(32)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Obtener usuario actual desde token"""
    token = credentials.credentials
    
    sessions = storage.get_all("sessions")
    session = next((s for s in sessions if s.get("token") == token), None)
    
    if not session:
        raise HTTPException(status_code=401, detail="Token inválido")
    
    user = storage.get_by_id("users", session["user_id"])
    if not user or not user.get("active_status"):
        raise HTTPException(status_code=401, detail="Usuario no encontrado o inactivo")
    
    return user

# ==================== AUTENTICACIÓN ====================

@app.post("/api/v2/auth/login")
async def login(credentials: UserLogin):
    """Login de usuario"""
    users = storage.get_all("users")
    user = next((u for u in users if u["username"] == credentials.username), None)
    
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    # Crear sesión
    token = create_token()
    session = {
        "id": storage.get_next_id("sessions"),
        "user_id": user["id"],
        "token": token,
        "last_login": datetime.now().isoformat()
    }
    storage.create("sessions", session)
    
    return {
        "token": token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "role": user["role"]
        }
    }

@app.post("/api/v2/auth/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout - eliminar sesión"""
    sessions = storage.get_all("sessions")
    sessions = [s for s in sessions if s.get("user_id") != current_user["id"]]
    storage.save_to_json("sessions", sessions)
    return {"message": "Sesión cerrada"}

# ==================== CARGA DE PEDIDOS (WMS) ====================

@app.post("/api/v2/orders/upload-excel")
async def upload_orders_excel(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Cargar pedidos desde Excel y geocodificarlos"""
    if current_user["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    # Guardar archivo temporal
    tmp_path = f"temp_{file.filename}"
    with open(tmp_path, "wb+") as f:
        f.write(await file.read())
    
    try:
        # Procesar Excel
        layout = procesar_excel(tmp_path)
        
        resultados = {
            "orders_created": 0,
            "items_created": 0
        }
        
        # Crear pedidos
        if "pedidos" in layout and layout["pedidos"]:
            for pedido_data in layout["pedidos"]:
                # Buscar o crear cliente
                customers = storage.get_all("customers")
                customer = next(
                    (c for c in customers if c.get("name", "").upper() == pedido_data.get("cliente", "").upper()),
                    None
                )
                
                if not customer:
                    customer = {
                        "id": storage.get_next_id("customers"),
                        "name": pedido_data.get("cliente", ""),
                        "tax_id": None,
                        "default_address": pedido_data.get("direccion_texto", ""),
                        "default_lat": None,
                        "default_lng": None
                    }
                    storage.create("customers", customer)
                
                # Crear orden
                order = {
                    "id": pedido_data.get("pedido_id", f"WMS-{datetime.now().strftime('%Y%m%d%H%M%S')}"),
                    "customer_id": customer["id"],
                    "date_created": datetime.now().isoformat(),
                    "total_weight": pedido_data.get("peso_total_kg", 0.0),
                    "total_volume": pedido_data.get("volumen_total_m3", 0.0),
                    "full_address": pedido_data.get("direccion_texto", ""),
                    "lat": None,  # Se geocodificará después
                    "lng": None,
                    "status": "Pendiente_Agrupación"
                }
                
                storage.create("orders", order, "id")
                resultados["orders_created"] += 1
                
                # Crear items si existen
                detalles = pedido_data.get("detalles", [])
                
                # Si no hay detalles, crear un item genérico para que la app pueda mostrar algo
                if not detalles or len(detalles) == 0:
                    order_item = {
                        "id": storage.get_next_id("order_items"),
                        "order_id": order["id"],
                        "sku": "GEN-001",
                        "description": "Mercancía General",
                        "quantity": 1,
                        "unit": "Pedido"
                    }
                    storage.create("order_items", order_item)
                    resultados["items_created"] += 1
                else:
                    for item_data in detalles:
                        order_item = {
                            "id": storage.get_next_id("order_items"),
                            "order_id": order["id"],
                            "sku": item_data.get("sku", f"SKU-{storage.get_next_id('order_items')}"),
                            "description": item_data.get("descripcion", "Item sin descripción"),
                            "quantity": item_data.get("cantidad_pedida", 1),
                            "unit": item_data.get("unidad", "Unidad")
                        }
                        storage.create("order_items", order_item)
                        resultados["items_created"] += 1
        
        return {
            "message": "Pedidos cargados exitosamente",
            "resultados": resultados
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al procesar Excel: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.get("/api/v2/orders")
async def list_orders(
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Listar pedidos"""
    orders = storage.get_all("orders")
    
    if status:
        orders = [o for o in orders if o.get("status") == status]
    
    return orders

@app.get("/api/v2/vehicles")
async def list_vehicles(current_user: dict = Depends(get_current_user)):
    """Listar vehículos"""
    return storage.get_all("vehicles")

@app.get("/api/v2/users")
async def list_users(
    role: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Listar usuarios"""
    users = storage.get_all("users")
    # Filtrar solo usuarios activos
    users = [u for u in users if u.get("active_status", True)]
    if role:
        users = [u for u in users if u.get("role") == role]
    # No retornar password_hash
    for user in users:
        user.pop("password_hash", None)
    return users

@app.get("/api/v2/load-orders")
async def list_load_orders(
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Listar órdenes de carga"""
    load_orders = storage.get_all("load_orders")
    
    if current_user["role"] == "Chofer":
        load_orders = [lo for lo in load_orders if lo.get("driver_id") == current_user["id"]]
    
    if status:
        load_orders = [lo for lo in load_orders if lo.get("status") == status]
    
    return load_orders

@app.get("/api/v2/dashboard")
async def get_dashboard(current_user: dict = Depends(get_current_user)):
    """Dashboard con estadísticas"""
    if current_user["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    orders = storage.get_all("orders")
    load_orders = storage.get_all("load_orders")
    
    stats = {
        "total_orders": len(orders),
        "orders_pendientes": len([o for o in orders if o.get("status") == "Pendiente_Agrupación"]),
        "orders_asignados": len([o for o in orders if o.get("status") == "Asignado"]),
        "orders_cargados": len([o for o in orders if o.get("status") == "Cargado"]),
        "orders_entregados": len([o for o in orders if o.get("status") == "Entregado"]),
        "total_load_orders": len(load_orders),
        "load_orders_pendientes": len([lo for lo in load_orders if lo.get("status") == "Pendiente_Carga"]),
        "load_orders_en_ruta": len([lo for lo in load_orders if lo.get("status") == "En_Ruta"]),
        "load_orders_finalizadas": len([lo for lo in load_orders if lo.get("status") == "Finalizada"]),
    }
    
    return stats

# ==================== AGRUPACIÓN (CREAR LOAD ORDER) ====================

@app.post("/api/v2/load-orders")
async def create_load_order(
    load_order_data: LoadOrderCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crear una orden de carga agrupando pedidos"""
    if current_user["role"] != "Admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    # Validar vehículo y chofer
    vehicle = storage.get_by_id("vehicles", load_order_data.vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado")
    
    driver = storage.get_by_id("users", load_order_data.driver_id)
    if not driver or driver.get("role") != "Chofer":
        raise HTTPException(status_code=404, detail="Chofer no encontrado")
    
    # Validar pedidos
    orders = storage.get_all("orders")
    selected_orders = [o for o in orders if o.get("id") in load_order_data.order_ids]
    
    if len(selected_orders) != len(load_order_data.order_ids):
        raise HTTPException(status_code=400, detail="Algunos pedidos no fueron encontrados")
    
    # Calcular peso y volumen total
    total_weight = sum(o.get("total_weight", 0) for o in selected_orders)
    total_volume = sum(o.get("total_volume", 0) for o in selected_orders)
    
    if total_weight > vehicle.get("max_weight_kg", 0):
        raise HTTPException(status_code=400, detail=f"Peso excede capacidad: {total_weight} > {vehicle.get('max_weight_kg')}")
    
    if total_volume > vehicle.get("max_volume_m3", 0):
        raise HTTPException(status_code=400, detail=f"Volumen excede capacidad: {total_volume} > {vehicle.get('max_volume_m3')}")
    
    # Generar ID único para load order
    # Formato: LC-YYYYMMDD-NNN (donde NNN es secuencial por día)
    today_str = datetime.now().strftime('%Y%m%d')
    existing_load_orders = storage.get_all("load_orders")
    
    # Contar cuántos load orders existen hoy
    today_load_orders = [
        lo for lo in existing_load_orders 
        if lo.get("id", "").startswith(f"LC-{today_str}-")
    ]
    
    # Obtener el siguiente número secuencial
    if today_load_orders:
        # Extraer números de los IDs existentes de hoy
        numbers = []
        for lo in today_load_orders:
            id_str = lo.get("id", "")
            if id_str.startswith(f"LC-{today_str}-"):
                try:
                    num = int(id_str.split("-")[-1])
                    numbers.append(num)
                except (ValueError, IndexError):
                    pass
        next_number = max(numbers) + 1 if numbers else 1
    else:
        next_number = 1
    
    load_order_id = f"LC-{today_str}-{next_number}"
    
    # Crear load order
    load_order = {
        "id": load_order_id,
        "user_id": current_user["id"],
        "vehicle_id": load_order_data.vehicle_id,
        "driver_id": load_order_data.driver_id,
        "date_planned": load_order_data.date_planned or datetime.now().isoformat(),
        "status": "Pendiente_Carga",
        "return_to_base": False,
        "order_ids": load_order_data.order_ids  # Guardar relación
    }
    storage.create("load_orders", load_order, "id")
    
    # Actualizar estado de pedidos
    for order in selected_orders:
        storage.update("orders", order["id"], {"status": "Asignado"}, "id")
    
    return {"message": "Orden de carga creada", "load_order": load_order}

@app.get("/api/v2/load-orders/{load_order_id}/detail")
async def get_load_order_detail(
    load_order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtener detalle de carga para la App"""
    load_order = storage.get_by_id("load_orders", load_order_id, "id")
    if not load_order:
        raise HTTPException(status_code=404, detail="Orden de carga no encontrada")
    
    # Verificar permisos
    if current_user["role"] == "Chofer" and load_order.get("driver_id") != current_user["id"]:
        raise HTTPException(status_code=403, detail="No tienes acceso a esta orden")
    
    # Obtener vehículo y chofer
    vehicle = storage.get_by_id("vehicles", load_order["vehicle_id"])
    driver = storage.get_by_id("users", load_order["driver_id"])
    
    # Obtener pedidos de esta load_order
    order_ids = load_order.get("order_ids", [])
    orders = [storage.get_by_id("orders", oid, "id") for oid in order_ids if storage.get_by_id("orders", oid, "id")]
    
    # Obtener items de cada pedido
    items_to_load = []
    for order in orders:
        order_items = storage.filter_by("order_items", "order_id", order["id"])
        items_to_load.append({
            "order_id": order["id"],
            "items": [
                {
                    "sku": item.get("sku"),
                    "qty": item.get("quantity"),
                    "desc": item.get("description")
                }
                for item in order_items
            ]
        })
    
    return {
        "id": load_order_id,  # Agregar 'id' para compatibilidad con la app
        "load_order_id": load_order_id,
        "vehicle": f"{vehicle.get('model', '')} - {vehicle.get('plates', '')}",
        "driver": driver.get("full_name", ""),
        "status": load_order.get("status"),
        "order_ids": load_order.get("order_ids", []),  # Agregar order_ids para la app
        "items_to_load": items_to_load
    }

# ==================== PROCESO DE CARGA ====================

@app.post("/api/v2/load-orders/{load_order_id}/confirm-load")
async def confirm_load(
    load_order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Confirmar que los items han sido cargados al camión"""
    load_order = storage.get_by_id("load_orders", load_order_id, "id")
    if not load_order:
        raise HTTPException(status_code=404, detail="Orden de carga no encontrada")
    
    if current_user["role"] == "Chofer" and load_order.get("driver_id") != current_user["id"]:
        raise HTTPException(status_code=403, detail="No tienes acceso")
    
    # Actualizar estado
    storage.update("load_orders", load_order_id, {"status": "En_Ruta"}, "id")
    
    # Actualizar estado de pedidos de esta load_order
    order_ids = load_order.get("order_ids", [])
    for order_id in order_ids:
        storage.update("orders", order_id, {"status": "Cargado"}, "id")
    
    return {"message": "Carga confirmada", "load_order_id": load_order_id}

# ==================== OPTIMIZACIÓN DE RUTA ====================

@app.post("/api/v2/load-orders/{load_order_id}/start-route")
async def start_route(
    load_order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Iniciar ruta - Genera secuencia optimizada"""
    load_order = storage.get_by_id("load_orders", load_order_id, "id")
    if not load_order:
        raise HTTPException(status_code=404, detail="Orden de carga no encontrada")
    
    if current_user["role"] == "Chofer" and load_order.get("driver_id") != current_user["id"]:
        raise HTTPException(status_code=403, detail="No tienes acceso")
    
    # Obtener pedidos de esta carga
    order_ids = load_order.get("order_ids", [])
    orders = [storage.get_by_id("orders", oid, "id") for oid in order_ids if storage.get_by_id("orders", oid, "id")]
    
    # Si no hay coordenadas, usar coordenadas por defecto basadas en la dirección
    # (En producción, aquí se haría geocodificación real)
    orders_to_process = []
    for order in orders:
        if not order:
            continue
            
        if order.get("lat") and order.get("lng"):
            orders_to_process.append(order)
        else:
            # Asignar coordenadas por defecto (simuladas) basadas en la dirección
            # En producción, usar un servicio de geocodificación real
            address = order.get("full_address", "").upper()
            default_lat = 19.4326  # CDMX por defecto
            default_lng = -99.1332
            
            # Intentar detectar ciudad por palabras clave
            if "MONTERREY" in address or "NUEVO LEON" in address or "NUEVO LEÓN" in address:
                default_lat = 25.6714
                default_lng = -100.3095
            elif "GUADALAJARA" in address or "JALISCO" in address:
                default_lat = 20.6597
                default_lng = -103.3496
            
            # Actualizar orden con coordenadas por defecto
            storage.update("orders", order["id"], {
                "lat": default_lat,
                "lng": default_lng
            }, "id")
            order["lat"] = default_lat
            order["lng"] = default_lng
            orders_to_process.append(order)
    
    if not orders_to_process:
        raise HTTPException(status_code=400, detail="No se pudieron procesar los pedidos")
    
    # Optimizar ruta (usar función existente adaptada)
    # Por ahora, ordenar por lat/lng simple
    orders_sorted = sorted(orders_to_process, key=lambda x: (x.get("lat", 0), x.get("lng", 0)))
    
    # Actualizar estado de load_order a En_Ruta
    storage.update("load_orders", load_order_id, {"status": "En_Ruta"}, "id")
    
    # Crear route_stops
    optimized_sequence = []
    for idx, order in enumerate(orders_sorted, 1):
        route_stop = {
            "id": storage.get_next_id("route_stops"),
            "load_order_id": load_order_id,
            "order_id": order["id"],
            "sequence_number": idx,
            "arrival_time": None,
            "departure_time": None
        }
        storage.create("route_stops", route_stop)
        
        # Crear link de Google Maps
        lat = order.get("lat", 0)
        lng = order.get("lng", 0)
        maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
        
        optimized_sequence.append({
            "step": idx,
            "order_id": order["id"],
            "address": order.get("full_address", ""),
            "google_maps_link": maps_link,
            "status": "next" if idx == 1 else "waiting"
        })
    
    return {
        "load_order_id": load_order_id,
        "optimized_sequence": optimized_sequence
    }

@app.get("/api/v2/load-orders/{load_order_id}/route-stops")
async def get_route_stops(
    load_order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtener route stops de una load order con detalles completos"""
    load_order = storage.get_by_id("load_orders", load_order_id, "id")
    if not load_order:
        # Intentar buscar sin el prefijo "LC-" si viene con él
        if load_order_id.startswith("LC-"):
            load_order = storage.get_by_id("load_orders", load_order_id, "id")
        if not load_order:
            raise HTTPException(status_code=404, detail=f"Orden de carga no encontrada: {load_order_id}")
    
    if current_user["role"] == "Chofer" and load_order.get("driver_id") != current_user["id"]:
        raise HTTPException(status_code=403, detail="No tienes acceso")
    
    # Obtener route stops
    route_stops = storage.filter_by("route_stops", "load_order_id", load_order_id)
    
    # Si no hay route stops, retornar lista vacía (no es un error)
    if not route_stops:
        return []
    
    # Enriquecer con información de pedidos y checkpoints
    result = []
    for rs in route_stops:
        order = storage.get_by_id("orders", rs.get("order_id"), "id")
        # route_stop_id puede ser int, buscar checkpoints comparando como string
        route_stop_id = rs.get("id")
        all_checkpoints = storage.get_all("checkpoints")
        checkpoints = [
            cp for cp in all_checkpoints 
            if str(cp.get("route_stop_id", "")) == str(route_stop_id)
        ]
        
        result.append({
            "id": rs.get("id"),
            "load_order_id": rs.get("load_order_id"),
            "order_id": rs.get("order_id"),
            "sequence_number": rs.get("sequence_number"),
            "arrival_time": rs.get("arrival_time"),
            "departure_time": rs.get("departure_time"),
            "order": order if order else None,
            "checkpoints": checkpoints
        })
    
    # Ordenar por sequence_number
    result.sort(key=lambda x: x.get("sequence_number", 0))
    
    return result

# ==================== CHECKPOINTS ====================

@app.post("/api/v2/checkpoints")
async def create_checkpoint(
    checkpoint_data: CheckpointCreate,
    current_user: dict = Depends(get_current_user)
):
    """Registrar checkpoint (Llegada, Confirmación_Entrega, Inicio_Viaje)"""
    checkpoint = {
        "id": storage.get_next_id("checkpoints"),
        "route_stop_id": checkpoint_data.route_stop_id,
        "event_type": checkpoint_data.event_type,
        "timestamp": datetime.now().isoformat(),
        "gps_lat": checkpoint_data.gps_lat,
        "gps_lng": checkpoint_data.gps_lng
    }
    storage.create("checkpoints", checkpoint)
    
    # Si es llegada, actualizar route_stop
    if checkpoint_data.event_type == "Llegada":
        storage.update("route_stops", checkpoint_data.route_stop_id, {
            "arrival_time": checkpoint["timestamp"]
        })
    elif checkpoint_data.event_type == "Confirmación_Entrega":
        storage.update("route_stops", checkpoint_data.route_stop_id, {
            "departure_time": checkpoint["timestamp"]
        })
    
    return {"message": "Checkpoint registrado", "checkpoint": checkpoint}

@app.post("/api/v2/delivery-evidence")
async def create_delivery_evidence(
    evidence_data: DeliveryEvidenceCreate,
    current_user: dict = Depends(get_current_user)
):
    """Registrar evidencia de entrega (fotos, firma, notas)"""
    evidence = {
        "id": storage.get_next_id("delivery_evidence"),
        "order_id": evidence_data.order_id,
        "is_success": evidence_data.is_success,
        "reason_code": evidence_data.reason_code,
        "signature_path": evidence_data.signature_path,
        "photo_1_path": evidence_data.photo_1_path,
        "photo_2_path": evidence_data.photo_2_path,
        "notes": evidence_data.notes
    }
    storage.create("delivery_evidence", evidence)
    
    # Actualizar estado del pedido
    order_status = "Entregado" if evidence_data.is_success else "Rechazado"
    storage.update("orders", evidence_data.order_id, {"status": order_status}, "id")
    
    # Crear checkpoint de "Confirmación_Entrega" para actualizar el estado en la app
    # Buscar el route_stop asociado a este order_id
    route_stops = storage.get_all("route_stops")
    route_stop = next(
        (rs for rs in route_stops if rs.get("order_id") == evidence_data.order_id),
        None
    )
    
    if route_stop:
        # Crear checkpoint de confirmación de entrega
        checkpoint = {
            "id": storage.get_next_id("checkpoints"),
            "route_stop_id": route_stop.get("id"),
            "event_type": "Confirmación_Entrega",
            "timestamp": datetime.now().isoformat(),
            "gps_lat": None,  # Se puede obtener del GPS si es necesario
            "gps_lng": None
        }
        storage.create("checkpoints", checkpoint)
        
        # Actualizar departure_time del route_stop
        storage.update("route_stops", route_stop.get("id"), {
            "departure_time": checkpoint["timestamp"]
        })
    
    return {"message": "Evidencia registrada", "evidence": evidence}

# ==================== CIERRE DE RUTA ====================

@app.post("/api/v2/load-orders/{load_order_id}/finish-route")
async def finish_route(
    load_order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Finalizar ruta - Detecta rechazos y sugiere retorno"""
    load_order = storage.get_by_id("load_orders", load_order_id, "id")
    if not load_order:
        raise HTTPException(status_code=404, detail="Orden de carga no encontrada")
    
    # Obtener pedidos de esta carga
    route_stops = storage.filter_by("route_stops", "load_order_id", load_order_id)
    order_ids = [rs.get("order_id") for rs in route_stops]
    
    # Verificar si hay rechazos
    orders = storage.get_all("orders")
    rejected_orders = [o for o in orders if o.get("id") in order_ids and o.get("status") == "Rechazado"]
    
    return_to_base = len(rejected_orders) > 0
    
    # Actualizar load_order
    storage.update("load_orders", load_order_id, {
        "status": "Finalizada",
        "return_to_base": return_to_base
    }, "id")
    
    return {
        "message": "Ruta finalizada",
        "load_order_id": load_order_id,
        "rejected_orders": len(rejected_orders),
        "return_to_base": return_to_base,
        "rejected_order_ids": [o.get("id") for o in rejected_orders]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
