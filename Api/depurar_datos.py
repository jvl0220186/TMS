"""
Script para depurar y limpiar los JSON de pedidos y agrupación
"""
import json
from pathlib import Path
from datetime import datetime

data_dir = Path("data")

# Cargar datos
def load_json(filename):
    file_path = data_dir / filename
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_json(filename, data):
    file_path = data_dir / filename
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

print("Depurando datos...")

# 1. Cargar todos los datos
customers = load_json("customers.json")
orders = load_json("orders.json")
load_orders = load_json("load_orders.json")
order_items = load_json("order_items.json")

# 2. Consolidar clientes duplicados
print("\n1. Consolidando clientes duplicados...")
customer_map = {}  # Mapeo de customer_id viejo a nuevo
customers_clean = []
customer_names_seen = {}  # nombre -> customer_id

for customer in customers:
    name_key = customer["name"].upper().strip()
    
    if name_key in customer_names_seen:
        # Cliente duplicado - usar el existente
        existing_id = customer_names_seen[name_key]
        customer_map[customer["id"]] = existing_id
        
        # Actualizar datos del cliente existente si tiene más info
        existing_customer = next(c for c in customers_clean if c["id"] == existing_id)
        if customer.get("tax_id") and not existing_customer.get("tax_id"):
            existing_customer["tax_id"] = customer["tax_id"]
        if customer.get("default_lat") and not existing_customer.get("default_lat"):
            existing_customer["default_lat"] = customer["default_lat"]
            existing_customer["default_lng"] = customer["default_lng"]
            existing_customer["default_address"] = customer.get("default_address", existing_customer.get("default_address", ""))
    else:
        # Nuevo cliente
        new_id = len(customers_clean) + 1
        customer["id"] = new_id
        customers_clean.append(customer)
        customer_names_seen[name_key] = new_id
        customer_map[customer["id"]] = new_id

print(f"   Clientes consolidados: {len(customers)} -> {len(customers_clean)}")

# 3. Limpiar pedidos
print("\n2. Limpiando pedidos...")
orders_clean = []
order_ids_seen = set()

for order in orders:
    # Verificar customer_id válido
    old_customer_id = order.get("customer_id")
    if old_customer_id in customer_map:
        order["customer_id"] = customer_map[old_customer_id]
    elif old_customer_id not in [c["id"] for c in customers_clean]:
        print(f"   [WARN] Pedido {order.get('id')} tiene customer_id invalido: {old_customer_id}")
        # Crear cliente si no existe
        customer_name = "Cliente Desconocido"
        new_customer = {
            "id": len(customers_clean) + 1,
            "name": customer_name,
            "tax_id": None,
            "default_address": order.get("full_address", ""),
            "default_lat": order.get("lat"),
            "default_lng": order.get("lng")
        }
        customers_clean.append(new_customer)
        order["customer_id"] = new_customer["id"]
    
    # Asegurar coordenadas válidas
    if order.get("lat") is None:
        order["lat"] = 0.0
    if order.get("lng") is None:
        order["lng"] = 0.0
    
    # Resetear estado a Pendiente_Agrupación si está Asignado pero no está en ninguna load_order
    order_id = order.get("id")
    if order.get("status") == "Asignado":
        # Verificar si está en alguna load_order
        in_load_order = False
        for lo in load_orders:
            if order_id in lo.get("order_ids", []):
                in_load_order = True
                break
        
        if not in_load_order:
            order["status"] = "Pendiente_Agrupación"
            print(f"   [RESET] Resetear estado de {order_id} a Pendiente_Agrupacion")
    
    # Evitar duplicados
    if order_id not in order_ids_seen:
        orders_clean.append(order)
        order_ids_seen.add(order_id)
    else:
        print(f"   [DUPLICATE] Pedido duplicado eliminado: {order_id}")

print(f"   Pedidos limpios: {len(orders)} -> {len(orders_clean)}")

# 4. Limpiar load_orders - eliminar las que tienen pedidos inválidos
print("\n3. Limpiando órdenes de carga...")
load_orders_clean = []
valid_order_ids = {o.get("id") for o in orders_clean}

for lo in load_orders:
    order_ids = lo.get("order_ids", [])
    valid_order_ids_in_lo = [oid for oid in order_ids if oid in valid_order_ids]
    
    if len(valid_order_ids_in_lo) != len(order_ids):
        print(f"   [WARN] Load Order {lo.get('id')} tiene pedidos invalidos")
        print(f"      Pedidos validos: {valid_order_ids_in_lo}")
        print(f"      Pedidos invalidos: {[oid for oid in order_ids if oid not in valid_order_ids]}")
    
    if valid_order_ids_in_lo:
        lo["order_ids"] = valid_order_ids_in_lo
        load_orders_clean.append(lo)
    else:
        print(f"   [DELETE] Eliminando Load Order {lo.get('id')} (sin pedidos validos)")

print(f"   Load Orders limpias: {len(load_orders)} -> {len(load_orders_clean)}")

# 5. Limpiar order_items - solo los que tienen order_id válido
print("\n4. Limpiando items de pedidos...")
order_items_clean = [item for item in order_items if item.get("order_id") in valid_order_ids]
print(f"   Items limpios: {len(order_items)} -> {len(order_items_clean)}")

# 6. Guardar datos limpios
print("\n5. Guardando datos depurados...")
save_json("customers.json", customers_clean)
save_json("orders.json", orders_clean)
save_json("load_orders.json", load_orders_clean)
save_json("order_items.json", order_items_clean)

print("\n[OK] Depuracion completada!")
print(f"\nResumen:")
print(f"   - Clientes: {len(customers_clean)}")
print(f"   - Pedidos: {len(orders_clean)}")
print(f"   - Load Orders: {len(load_orders_clean)}")
print(f"   - Order Items: {len(order_items_clean)}")
