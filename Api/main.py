from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime, date
import json
import os
from pathlib import Path
import tempfile

from models import (
    Usuario, UsuarioCreate, UsuarioLogin,
    Planeacion, PlaneacionCreate, PlaneacionUpdate,
    Pedido, PedidoCreate,
    EntregaEvidencia, EntregaEvidenciaCreate, EntregaEvidenciaUpdate,
    ConfigLogistica
)
from auth import verify_token, create_token
from auth_deps import get_current_user
from storage import JSONStorage
from excel_processor import procesar_excel
from route_optimizer import optimizar_rutas

app = FastAPI(title="TMS API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()
storage = JSONStorage()

# ==================== AUTH ====================

@app.post("/api/auth/login", response_model=dict)
async def login(credentials: UsuarioLogin):
    """Login de usuario"""
    usuarios = storage.get_all("usuarios")
    usuario = next((u for u in usuarios if u.get("usuario") == credentials.usuario), None)
    
    if not usuario or usuario["password"] != credentials.password:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    
    token = create_token(usuario["id"], usuario["rol"])
    
    return {
        "token": token,
        "usuario": {
            "id": usuario["id"],
            "usuario": usuario["usuario"],
            "nombre": usuario["nombre"],
            "rol": usuario["rol"],
            "permisos": usuario.get("permisos", [])
        }
    }

@app.get("/api/auth/validate")
async def validate_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Validar token"""
    payload = verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido")
    
    usuario = storage.get_by_id("usuarios", payload["user_id"])
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {
        "valid": True,
        "usuario": {
            "id": usuario["id"],
            "nombre": usuario["nombre"],
            "rol": usuario["rol"]
        }
    }

# ==================== PLANEACIÓN ====================

@app.post("/api/planeacion", response_model=dict)
async def crear_planeacion(
    planeacion_data: PlaneacionCreate,
    current_user: dict = Depends(get_current_user)
):
    """Cargar layout de planeación (JSON)"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores pueden crear planeaciones")
    
    planeacion = {
        "id": storage.get_next_id("planeaciones"),
        "fecha": planeacion_data.fecha,
        "ruta_id": planeacion_data.ruta_id,
        "estado": planeacion_data.estado or "pendiente",
        "created_at": datetime.now().isoformat()
    }
    
    storage.create("planeacion", planeacion, "planeacion_id")
    
    return {"message": "Planeación creada", "planeacion": planeacion}

@app.post("/api/planeacion/cargar-layout", response_model=dict)
async def cargar_layout(
    layout: dict,
    current_user: dict = Depends(get_current_user)
):
    """Cargar layout completo desde JSON"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    # Procesar layout (puede contener múltiples planeaciones, pedidos)
    resultados = {
        "planeaciones_creadas": 0,
        "pedidos_creados": 0
    }
    
    # Crear planeaciones
    if "planeacion" in layout or "planeaciones" in layout:
        planeaciones = layout.get("planeacion", layout.get("planeaciones", []))
        for p in planeaciones:
            if "planeacion_id" not in p:
                p["planeacion_id"] = f"PLAN-{datetime.now().strftime('%Y%m%d')}-{storage.get_next_id('planeacion', 'planeacion_id')}"
            if "fecha_creacion" not in p:
                p["fecha_creacion"] = datetime.now().isoformat()
            storage.create("planeacion", p, "planeacion_id")
            resultados["planeaciones_creadas"] += 1
    
    # Crear pedidos
    if "pedidos" in layout:
        for pedido in layout["pedidos"]:
            storage.create("pedidos", pedido, "pedido_id")
            resultados["pedidos_creados"] += 1
    
    return {"message": "Layout cargado exitosamente", "resultados": resultados}

@app.post("/api/planeacion/cargar-excel", response_model=dict)
async def cargar_excel(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Cargar layout desde archivo Excel"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    # Validar extensión
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="El archivo debe ser un Excel (.xlsx o .xls)")
    
    # Guardar archivo temporalmente
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name
    
    try:
        # Procesar Excel - Solo extrae pedidos
        layout = procesar_excel(tmp_path)
        
        resultados = {
            "pedidos_creados": 0,
            "planeaciones_creadas": 0
        }
        
        # Crear pedidos primero
        pedidos_nuevos = []
        if "pedidos" in layout and layout["pedidos"]:
            for pedido in layout["pedidos"]:
                # No se requieren coordenadas - se dejarán en 0.0
                if "coordenadas" not in pedido:
                    pedido["coordenadas"] = {"lat": 0.0, "lng": 0.0}
                pedido["estado_geocodificacion"] = "pendiente"
                
                storage.create("pedidos", pedido, "pedido_id")
                pedidos_nuevos.append(pedido)
                resultados["pedidos_creados"] += 1
        
        # Generar planeaciones automáticamente desde los pedidos
        if pedidos_nuevos:
            # Obtener choferes disponibles
            usuarios = storage.get_all("usuarios")
            choferes = [u for u in usuarios if u.get("rol") == "chofer"]
            
            # Generar planeaciones optimizadas
            planeaciones_generadas = optimizar_rutas(pedidos_nuevos, choferes)
            
            # Guardar planeaciones
            for planeacion in planeaciones_generadas:
                storage.create("planeacion", planeacion, "planeacion_id")
                resultados["planeaciones_creadas"] += 1
        
        return {
            "message": "Layout cargado exitosamente desde Excel",
            "resultados": resultados,
            "preview": layout
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al procesar Excel: {str(e)}")
    finally:
        # Eliminar archivo temporal
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.get("/api/planeacion", response_model=List[dict])
async def obtener_planeaciones(
    chofer_id: Optional[int] = None,
    estado_viaje: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Consultar planeaciones"""
    planeaciones = storage.get_all("planeacion")
    
    if chofer_id:
        planeaciones = [p for p in planeaciones if p.get("chofer_id") == chofer_id]
    elif current_user["rol"] == "chofer":
        planeaciones = [p for p in planeaciones if p.get("chofer_id") == current_user["id"]]
    
    if estado_viaje:
        planeaciones = [p for p in planeaciones if p.get("estado_viaje") == estado_viaje]
    
    return planeaciones

@app.get("/api/planeacion/{planeacion_id}", response_model=dict)
async def obtener_planeacion(
    planeacion_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtener una planeación específica"""
    planeacion = storage.get_by_id("planeacion", planeacion_id, "planeacion_id")
    if not planeacion:
        raise HTTPException(status_code=404, detail="Planeación no encontrada")
    
    # Verificar permisos
    if current_user["rol"] == "chofer" and planeacion.get("chofer_id") != current_user["id"]:
        raise HTTPException(status_code=403, detail="No tienes acceso a esta planeación")
    
    return planeacion

# ==================== RUTAS (OBSOLETO - Mantenido para compatibilidad) ====================
# NOTA: Estos endpoints usan la estructura antigua. Se recomienda usar /api/planeacion

# @app.get("/api/rutas/{ruta_id}", response_model=dict)
# @app.get("/api/rutas", response_model=List[dict])
# @app.put("/api/rutas/{ruta_id}", response_model=dict)

# ==================== ENTREGAS/PARADAS (OBSOLETO - Mantenido para compatibilidad) ====================
# NOTA: Estos endpoints usan la estructura antigua. Se recomienda usar /api/entregas

# @app.patch("/api/entregas/{parada_id}/llegada", response_model=dict)
# @app.patch("/api/entregas/{parada_id}/entrega", response_model=dict)
# @app.patch("/api/entregas/{parada_id}/incidencia", response_model=dict)

# ==================== REPORTES ====================

@app.get("/api/reportes/historial", response_model=List[dict])
async def obtener_historial(
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None,
    evento: Optional[str] = None,
    usuario_id: Optional[int] = None,
    current_user: dict = Depends(get_current_user)
):
    """Obtener historial completo con filtros (usando entregas como historial)"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores pueden ver el historial completo")
    
    # Usar entregas como historial principal
    entregas = storage.get_all("entregas_evidencias")
    
    # Convertir entregas a formato de historial
    historial = []
    for entrega in entregas:
        historial.append({
            "id": entrega.get("entrega_id"),
            "usuario_id": None,  # Se puede obtener del chofer de la planeación
            "evento": f"entrega_{entrega.get('estatus_final', 'pendiente')}",
            "timestamp": entrega.get("fecha_hora_entrega", ""),
            "detalles": f"Entrega {entrega.get('entrega_id')} - Pedido {entrega.get('pedido_id')} - {entrega.get('estatus_final', 'pendiente')}"
        })
    
    if fecha_inicio:
        historial = [h for h in historial if h.get("timestamp", "") >= fecha_inicio]
    
    if fecha_fin:
        historial = [h for h in historial if h.get("timestamp", "") <= fecha_fin]
    
    if evento:
        historial = [h for h in historial if evento in h.get("evento", "")]
    
    if usuario_id:
        # Filtrar por chofer de la planeación
        planeaciones = storage.get_all("planeacion")
        planeaciones_chofer = [p["planeacion_id"] for p in planeaciones if p.get("chofer_id") == usuario_id]
        historial = [h for h in historial if any(
            e.get("planeacion_id") in planeaciones_chofer 
            for e in entregas if e.get("entrega_id") == h.get("id")
        )]
    
    return sorted(historial, key=lambda x: x.get("timestamp", ""), reverse=True)

@app.get("/api/reportes/entregas", response_model=List[dict])
async def obtener_entregas(
    fecha_inicio: Optional[str] = None,
    fecha_fin: Optional[str] = None,
    estado: Optional[str] = None,
    chofer_id: Optional[int] = None,
    cliente: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Obtener entregas con filtros avanzados (compatibilidad con endpoint antiguo)"""
    entregas = storage.get_all("entregas_evidencias")
    
    # Si es chofer, solo sus entregas
    if current_user["rol"] == "chofer":
        planeaciones = storage.get_all("planeacion")
        planeaciones_chofer = [p["planeacion_id"] for p in planeaciones if p.get("chofer_id") == current_user["id"]]
        entregas = [e for e in entregas if e.get("planeacion_id") in planeaciones_chofer]
    
    if fecha_inicio:
        entregas = [e for e in entregas if e.get("fecha_hora_entrega", "") >= fecha_inicio]
    
    if fecha_fin:
        entregas = [e for e in entregas if e.get("fecha_hora_entrega", "") <= fecha_fin]
    
    if estado:
        # Mapear estados antiguos a nuevos
        estado_map = {
            "entregado": "entregado_completo",
            "en_espera": "pendiente",
            "incidente": "incidente"
        }
        estado_buscar = estado_map.get(estado, estado)
        entregas = [e for e in entregas if e.get("estatus_final") == estado_buscar]
    
    if chofer_id:
        planeaciones = storage.get_all("planeacion")
        planeaciones_chofer = [p["planeacion_id"] for p in planeaciones if p.get("chofer_id") == chofer_id]
        entregas = [e for e in entregas if e.get("planeacion_id") in planeaciones_chofer]
    
    if cliente:
        # Buscar en pedidos
        pedidos = storage.get_all("pedidos")
        pedidos_cliente = [p["pedido_id"] for p in pedidos if cliente.lower() in p.get("cliente", "").lower()]
        entregas = [e for e in entregas if e.get("pedido_id") in pedidos_cliente]
    
    # Enriquecer con datos del pedido
    pedidos_dict = {p["pedido_id"]: p for p in storage.get_all("pedidos")}
    for entrega in entregas:
        pedido = pedidos_dict.get(entrega.get("pedido_id"))
        if pedido:
            entrega["cliente"] = pedido.get("cliente", "")
            entrega["direccion"] = pedido.get("direccion_texto", "")
            entrega["coordenadas"] = f"{pedido.get('coordenadas', {}).get('lat', '')},{pedido.get('coordenadas', {}).get('lng', '')}"
    
    return entregas

@app.get("/api/reportes/dashboard", response_model=dict)
async def obtener_dashboard(current_user: dict = Depends(get_current_user)):
    """Dashboard con estadísticas"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    planeaciones = storage.get_all("planeacion")
    entregas = storage.get_all("entregas_evidencias")
    pedidos = storage.get_all("pedidos")
    
    planeaciones_activas = [p for p in planeaciones if p.get("estado_viaje") == "en_ruta"]
    
    estadisticas = {
        "total_planeaciones": len(planeaciones),
        "planeaciones_activas": len(planeaciones_activas),
        "total_entregas": len(entregas),
        "entregas_completadas": len([e for e in entregas if e.get("estatus_final") == "entregado_completo"]),
        "entregas_parciales": len([e for e in entregas if e.get("estatus_final") == "entregado_parcial"]),
        "entregas_pendientes": len([e for e in entregas if e.get("estatus_final") == "pendiente"]),
        "incidencias": len([e for e in entregas if e.get("estatus_final") == "incidente" or e.get("incidente_reportado")]),
        "total_pedidos": len(pedidos),
        "planeaciones_pendientes": len([p for p in planeaciones if p.get("estado_viaje") == "pendiente"])
    }
    
    return estadisticas

# ==================== PEDIDOS ====================

@app.get("/api/pedidos", response_model=List[dict])
async def listar_pedidos(
    cliente: Optional[str] = None,
    pedido_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Listar pedidos"""
    pedidos = storage.get_all("pedidos")
    
    if pedido_id:
        pedidos = [p for p in pedidos if p.get("pedido_id") == pedido_id]
    
    if cliente:
        pedidos = [p for p in pedidos if cliente.lower() in p.get("cliente", "").lower()]
    
    return pedidos

@app.get("/api/pedidos/{pedido_id}", response_model=dict)
async def obtener_pedido(
    pedido_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtener un pedido específico"""
    pedido = storage.get_by_id("pedidos", pedido_id, "pedido_id")
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido

@app.post("/api/pedidos", response_model=dict)
async def crear_pedido(
    pedido_data: PedidoCreate,
    current_user: dict = Depends(get_current_user)
):
    """Crear un nuevo pedido"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    pedido_dict = pedido_data.dict()
    pedido_creado = storage.create("pedidos", pedido_dict, "pedido_id")
    
    return {"message": "Pedido creado", "pedido": pedido_creado}

# ==================== ENTREGAS Y EVIDENCIAS ====================

@app.post("/api/entregas", response_model=dict)
async def crear_entrega(
    entrega_data: EntregaEvidenciaCreate,
    current_user: dict = Depends(get_current_user)
):
    """Registrar una nueva entrega con evidencias (desde App Móvil)"""
    entrega_dict = entrega_data.dict()
    
    # Generar ID si no existe
    if "entrega_id" not in entrega_dict or not entrega_dict["entrega_id"]:
        entrega_dict["entrega_id"] = f"EV-{datetime.now().strftime('%Y%m%d')}-{len(storage.get_all('entregas_evidencias')) + 1}"
    
    # Agregar fecha si no existe
    if not entrega_dict.get("fecha_hora_entrega"):
        entrega_dict["fecha_hora_entrega"] = datetime.now().isoformat()
    
    entrega_creada = storage.create("entregas_evidencias", entrega_dict, "entrega_id")
    
    return {"message": "Entrega registrada exitosamente", "entrega": entrega_creada}

@app.get("/api/entregas", response_model=List[dict])
async def listar_entregas(
    pedido_id: Optional[str] = None,
    planeacion_id: Optional[str] = None,
    estatus_final: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Listar entregas con filtros"""
    entregas = storage.get_all("entregas_evidencias")
    
    if pedido_id:
        entregas = [e for e in entregas if e.get("pedido_id") == pedido_id]
    
    if planeacion_id:
        entregas = [e for e in entregas if e.get("planeacion_id") == planeacion_id]
    
    if estatus_final:
        entregas = [e for e in entregas if e.get("estatus_final") == estatus_final]
    
    # Si es chofer, solo sus entregas
    if current_user["rol"] == "chofer":
        planeaciones_chofer = [
            p["planeacion_id"] for p in storage.get_all("planeacion") 
            if p.get("chofer_id") == current_user["id"]
        ]
        entregas = [e for e in entregas if e.get("planeacion_id") in planeaciones_chofer]
    
    return entregas

@app.get("/api/entregas/{entrega_id}", response_model=dict)
async def obtener_entrega(
    entrega_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Obtener una entrega específica"""
    entrega = storage.get_by_id("entregas_evidencias", entrega_id, "entrega_id")
    if not entrega:
        raise HTTPException(status_code=404, detail="Entrega no encontrada")
    return entrega

@app.patch("/api/entregas/{entrega_id}", response_model=dict)
async def actualizar_entrega(
    entrega_id: str,
    entrega_update: EntregaEvidenciaUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Actualizar una entrega"""
    entrega = storage.get_by_id("entregas_evidencias", entrega_id, "entrega_id")
    if not entrega:
        raise HTTPException(status_code=404, detail="Entrega no encontrada")
    
    update_data = entrega_update.dict(exclude_unset=True)
    entrega_actualizada = storage.update("entregas_evidencias", entrega_id, update_data, "entrega_id")
    
    return {"message": "Entrega actualizada", "entrega": entrega_actualizada}

# ==================== CONFIG LOGÍSTICA ====================

@app.get("/api/config", response_model=dict)
async def obtener_config(current_user: dict = Depends(get_current_user)):
    """Obtener configuración logística"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    config = storage.get_all("config_logistica")
    return config

@app.put("/api/config", response_model=dict)
async def actualizar_config(
    config_data: ConfigLogistica,
    current_user: dict = Depends(get_current_user)
):
    """Actualizar configuración logística"""
    if current_user["rol"] != "admin":
        raise HTTPException(status_code=403, detail="Solo administradores")
    
    config_dict = config_data.dict()
    config_actualizada = storage.update("config_logistica", None, config_dict)
    
    return {"message": "Configuración actualizada", "config": config_actualizada}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
