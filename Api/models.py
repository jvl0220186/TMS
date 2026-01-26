from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime

# ==================== USUARIOS ====================

class UsuarioBase(BaseModel):
    usuario: str
    password: str
    nombre: str
    rol: str = Field(..., pattern="^(admin|chofer)$")
    permisos: List[str] = []

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioLogin(BaseModel):
    usuario: str  # Cambiado de "nombre" a "usuario"
    password: str

class Usuario(UsuarioBase):
    id: int
    
    class Config:
        from_attributes = True

# ==================== PEDIDOS ====================

class DetallePedido(BaseModel):
    sku: str
    descripcion: str
    cantidad_pedida: int
    unidad: str

class Coordenadas(BaseModel):
    lat: float
    lng: float

class PedidoBase(BaseModel):
    pedido_id: str
    cliente: str
    direccion_texto: str
    coordenadas: Coordenadas
    estado_geocodificacion: Optional[str] = "exitoso"
    detalles: List[DetallePedido] = []
    peso_total_kg: Optional[float] = 0.0
    volumen_total_m3: Optional[float] = 0.0

class PedidoCreate(PedidoBase):
    pass

class Pedido(PedidoBase):
    pass
    
    class Config:
        from_attributes = True

# ==================== PLANEACIÓN ====================

class ParadaRuta(BaseModel):
    orden_visita: int
    pedido_id: str
    estado_parada: str = Field(default="pendiente", pattern="^(pendiente|en_espera|en_proceso|entregado|incidente)$")
    hora_estimada_llegada: Optional[str] = None
    validacion_carga_almacen: bool = False

class PlaneacionBase(BaseModel):
    planeacion_id: str
    fecha_creacion: str
    chofer_id: int
    vehiculo_placas: str
    estado_viaje: str = Field(default="pendiente", pattern="^(pendiente|en_ruta|finalizado|cancelado)$")
    ruta_optimizada: List[ParadaRuta] = []

class PlaneacionCreate(PlaneacionBase):
    pass

class PlaneacionUpdate(BaseModel):
    estado_viaje: Optional[str] = None
    ruta_optimizada: Optional[List[ParadaRuta]] = None

class Planeacion(PlaneacionBase):
    pass
    
    class Config:
        from_attributes = True

# ==================== ENTREGAS Y EVIDENCIAS ====================

class DetalleRecibido(BaseModel):
    sku: str
    cantidad_recibida: int
    novedad: Optional[str] = None

class GeolocalizacionReal(BaseModel):
    lat: float
    lng: float

class Evidencias(BaseModel):
    foto_fachada_url: Optional[str] = None
    foto_mercancia_url: Optional[str] = None
    firma_base64: Optional[str] = None
    geolocalizacion_real: Optional[GeolocalizacionReal] = None

class EntregaEvidenciaBase(BaseModel):
    entrega_id: str
    pedido_id: str
    planeacion_id: str
    estatus_final: str = Field(default="pendiente", pattern="^(pendiente|entregado_completo|entregado_parcial|rechazado|incidente)$")
    fecha_hora_entrega: Optional[str] = None
    detalles_recibidos: List[DetalleRecibido] = []
    evidencias: Optional[Evidencias] = None
    incidente_reportado: Optional[str] = None
    pago_transportista_autorizado: bool = False

class EntregaEvidenciaCreate(EntregaEvidenciaBase):
    pass

class EntregaEvidenciaUpdate(BaseModel):
    estatus_final: Optional[str] = None
    fecha_hora_entrega: Optional[str] = None
    detalles_recibidos: Optional[List[DetalleRecibido]] = None
    evidencias: Optional[Evidencias] = None
    incidente_reportado: Optional[str] = None
    pago_transportista_autorizado: Optional[bool] = None

class EntregaEvidencia(EntregaEvidenciaBase):
    pass
    
    class Config:
        from_attributes = True

# ==================== CONFIG LOGÍSTICA ====================

class PuntoPartida(BaseModel):
    lat: float
    lng: float
    nombre: str

class ApiKeys(BaseModel):
    google_maps: Optional[str] = None

class ConfigLogistica(BaseModel):
    punto_partida_almacen: PuntoPartida
    costo_km_promedio: float
    capacidad_maxima_m3: float
    api_keys: ApiKeys
    
    class Config:
        from_attributes = True
