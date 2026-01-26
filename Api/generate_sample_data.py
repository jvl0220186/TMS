"""
Generar datos de ejemplo para probar el flujo completo
"""
from storage_v2 import JSONStorageV2
from datetime import datetime
import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

storage = JSONStorageV2()

# Limpiar datos existentes
for entity in storage.entities:
    storage.save_to_json(entity, [])

# ==================== USUARIOS ====================
users = [
    {
        "id": 1,
        "username": "admin",
        "password_hash": hash_password("admin123"),
        "full_name": "Administrador Sistema",
        "role": "Admin",
        "active_status": True
    },
    {
        "id": 2,
        "username": "chofer01",
        "password_hash": hash_password("chofer123"),
        "full_name": "Juan Pérez",
        "role": "Chofer",
        "active_status": True
    },
    {
        "id": 3,
        "username": "chofer02",
        "password_hash": hash_password("chofer123"),
        "full_name": "Carlos Rodríguez",
        "role": "Chofer",
        "active_status": True
    }
]
storage.save_to_json("users", users)

# ==================== VEHÍCULOS ====================
vehicles = [
    {
        "id": 1,
        "plates": "ABC-123",
        "model": "Camioneta 3.5 Ton",
        "max_volume_m3": 15.0,
        "max_weight_kg": 3500.0
    },
    {
        "id": 2,
        "plates": "XYZ-456",
        "model": "Camioneta 2.5 Ton",
        "max_volume_m3": 12.0,
        "max_weight_kg": 2500.0
    },
    {
        "id": 3,
        "plates": "DEF-789",
        "model": "Camioneta 3.5 Ton",
        "max_volume_m3": 15.0,
        "max_weight_kg": 3500.0
    },
    {
        "id": 4,
        "plates": "GHI-012",
        "model": "Camioneta 2.5 Ton",
        "max_volume_m3": 12.0,
        "max_weight_kg": 2500.0
    },
    {
        "id": 5,
        "plates": "JKL-345",
        "model": "Camioneta 3.5 Ton",
        "max_volume_m3": 15.0,
        "max_weight_kg": 3500.0
    }
]
storage.save_to_json("vehicles", vehicles)

# ==================== CLIENTES ====================
customers = [
    {
        "id": 1,
        "name": "Farmacias del Ahorro",
        "tax_id": "FAH123456789",
        "default_address": "Av. Juarez 150, Centro, Monterrey, CP 64000",
        "default_lat": 25.6714,
        "default_lng": -100.3095
    },
    {
        "id": 2,
        "name": "Supermercado Central",
        "tax_id": "SCM987654321",
        "default_address": "Av. Reforma 500, Col. Centro, CDMX, CP 06000",
        "default_lat": 19.4326,
        "default_lng": -99.1332
    },
    {
        "id": 3,
        "name": "Tienda de Conveniencia",
        "tax_id": "TCV456789123",
        "default_address": "Calle Principal 123, Guadalajara, Jalisco",
        "default_lat": 20.6597,
        "default_lng": -103.3496
    }
]
storage.save_to_json("customers", customers)

# ==================== PEDIDOS (WMS) ====================
orders = [
    {
        "id": "WMS-101",
        "customer_id": 1,
        "date_created": datetime.now().isoformat(),
        "total_weight": 450.0,
        "total_volume": 2.5,
        "full_address": "Av. Juarez 150, Centro, Monterrey, CP 64000",
        "lat": 25.6714,
        "lng": -100.3095,
        "status": "Pendiente_Agrupación"
    },
    {
        "id": "WMS-102",
        "customer_id": 2,
        "date_created": datetime.now().isoformat(),
        "total_weight": 320.0,
        "total_volume": 1.8,
        "full_address": "Av. Reforma 500, Col. Centro, CDMX, CP 06000",
        "lat": 19.4326,
        "lng": -99.1332,
        "status": "Pendiente_Agrupación"
    },
    {
        "id": "WMS-103",
        "customer_id": 3,
        "date_created": datetime.now().isoformat(),
        "total_weight": 280.0,
        "total_volume": 1.5,
        "full_address": "Calle Principal 123, Guadalajara, Jalisco",
        "lat": 20.6597,
        "lng": -103.3496,
        "status": "Pendiente_Agrupación"
    },
    {
        "id": "WMS-104",
        "customer_id": 1,
        "date_created": datetime.now().isoformat(),
        "total_weight": 380.0,
        "total_volume": 2.0,
        "full_address": "Av. Constitución 200, Monterrey",
        "lat": 25.6800,
        "lng": -100.3100,
        "status": "Pendiente_Agrupación"
    },
    {
        "id": "WMS-105",
        "customer_id": 2,
        "date_created": datetime.now().isoformat(),
        "total_weight": 250.0,
        "total_volume": 1.2,
        "full_address": "Calle Insurgentes 300, CDMX",
        "lat": 19.4300,
        "lng": -99.1400,
        "status": "Pendiente_Agrupación"
    }
]
storage.save_to_json("orders", orders)

# ==================== ITEMS DE PEDIDOS ====================
order_items = [
    {
        "id": 1,
        "order_id": "WMS-101",
        "sku": "SKU-01",
        "description": "Caja Aceite Vegetal 1L",
        "quantity": 10,
        "unit": "Cajas"
    },
    {
        "id": 2,
        "order_id": "WMS-101",
        "sku": "SKU-02",
        "description": "Pack Jabón Líquido",
        "quantity": 5,
        "unit": "Packs"
    },
    {
        "id": 3,
        "order_id": "WMS-102",
        "sku": "SKU-03",
        "description": "Detergente Multiusos",
        "quantity": 8,
        "unit": "Garrafones"
    },
    {
        "id": 4,
        "order_id": "WMS-103",
        "sku": "SKU-04",
        "description": "Aceite de Cocina",
        "quantity": 12,
        "unit": "Botellas"
    }
]
storage.save_to_json("order_items", order_items)

print("Datos de ejemplo generados exitosamente")
print(f"   - {len(users)} usuarios")
print(f"   - {len(vehicles)} vehículos")
print(f"   - {len(customers)} clientes")
print(f"   - {len(orders)} pedidos")
print(f"   - {len(order_items)} items")
