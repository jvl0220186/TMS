"""
Modelos Pydantic para la nueva estructura de base de datos
Flujo: Planeación Nocturna → Carga → Ejecución
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date

# ==================== USUARIOS Y SEGURIDAD ====================

class UserBase(BaseModel):
    username: str
    password_hash: str
    full_name: str
    role: str = Field(..., pattern="^(Admin|Chofer)$")
    active_status: bool = True

class UserCreate(UserBase):
    password: str  # Se hasheará antes de guardar

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    
    class Config:
        from_attributes = True

class Session(BaseModel):
    id: int
    user_id: int
    token: str
    last_login: str

# ==================== CATÁLOGOS BASE ====================

class Vehicle(BaseModel):
    id: int
    plates: str
    model: str
    max_volume_m3: float
    max_weight_kg: float

class VehicleCreate(BaseModel):
    plates: str
    model: str
    max_volume_m3: float
    max_weight_kg: float

class Customer(BaseModel):
    id: int
    name: str
    tax_id: Optional[str] = None
    default_address: Optional[str] = None
    default_lat: Optional[float] = None
    default_lng: Optional[float] = None

class CustomerCreate(BaseModel):
    name: str
    tax_id: Optional[str] = None
    default_address: Optional[str] = None
    default_lat: Optional[float] = None
    default_lng: Optional[float] = None

# ==================== GESTIÓN DE PEDIDOS (WMS) ====================

class OrderItem(BaseModel):
    id: Optional[int] = None
    order_id: str
    sku: str
    description: str
    quantity: float
    unit: str

class OrderItemCreate(BaseModel):
    sku: str
    description: str
    quantity: float
    unit: str

class Order(BaseModel):
    id: str  # WMS ID
    customer_id: int
    date_created: str
    total_weight: float
    total_volume: float
    full_address: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    status: str = Field(default="Pendiente_Agrupación", pattern="^(Pendiente_Agrupación|Asignado|Cargado|Entregado|Rechazado)$")

class OrderCreate(BaseModel):
    id: str  # WMS ID
    customer_id: int
    date_created: Optional[str] = None
    total_weight: float
    total_volume: float
    full_address: str
    lat: Optional[float] = None
    lng: Optional[float] = None
    status: str = "Pendiente_Agrupación"
    items: List[OrderItemCreate] = []

# ==================== ÓRDENES DE CARGA ====================

class LoadOrder(BaseModel):
    id: str  # LC-2024-001
    user_id: int  # Quién planeó
    vehicle_id: int
    driver_id: int
    date_planned: str
    status: str = Field(default="Pendiente_Carga", pattern="^(Pendiente_Carga|En_Ruta|Finalizada)$")
    return_to_base: bool = False

class LoadOrderCreate(BaseModel):
    vehicle_id: int
    driver_id: int
    date_planned: Optional[str] = None
    order_ids: List[str]  # Lista de order_id a agrupar

class LoadOrderDetail(BaseModel):
    """Respuesta para la App - Detalle de carga"""
    load_order_id: str
    vehicle: str
    driver: str
    status: str
    items_to_load: List[Dict[str, Any]]

# ==================== EJECUCIÓN Y TRAZABILIDAD ====================

class RouteStop(BaseModel):
    id: int
    load_order_id: str
    order_id: str
    sequence_number: int
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None

class RouteStopCreate(BaseModel):
    load_order_id: str
    order_id: str
    sequence_number: int

class Checkpoint(BaseModel):
    id: int
    route_stop_id: int
    event_type: str = Field(..., pattern="^(Llegada|Confirmación_Entrega|Inicio_Viaje)$")
    timestamp: str
    gps_lat: float
    gps_lng: float

class CheckpointCreate(BaseModel):
    route_stop_id: int
    event_type: str
    gps_lat: float
    gps_lng: float

class DeliveryEvidence(BaseModel):
    id: int
    order_id: str
    is_success: bool
    reason_code: Optional[str] = None
    signature_path: Optional[str] = None
    photo_1_path: Optional[str] = None
    photo_2_path: Optional[str] = None
    notes: Optional[str] = None

class DeliveryEvidenceCreate(BaseModel):
    order_id: str
    is_success: bool
    reason_code: Optional[str] = None
    signature_path: Optional[str] = None
    photo_1_path: Optional[str] = None
    photo_2_path: Optional[str] = None
    notes: Optional[str] = None

# ==================== RUTA OPTIMIZADA ====================

class OptimizedRouteStep(BaseModel):
    step: int
    order_id: str
    address: str
    google_maps_link: str
    status: str = "waiting"  # next, waiting, completed

class OptimizedRoute(BaseModel):
    load_order_id: str
    optimized_sequence: List[OptimizedRouteStep]
