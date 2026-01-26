"""
Script final para depurar completamente los JSON
Consolida clientes duplicados y limpia todos los datos
"""
import json
from pathlib import Path

data_dir = Path("data")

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

print("Depuracion final de datos...")

# Cargar datos
customers = load_json("customers.json")
orders = load_json("orders.json")
load_orders = load_json("load_orders.json")
order_items = load_json("order_items.json")

# 1. Consolidar clientes duplicados correctamente
print("\n1. Consolidando clientes...")
customers_clean = []
customer_name_map = {}  # nombre normalizado -> customer_id

for customer in customers:
    name_normalized = customer["name"].upper().strip()
    
    if name_normalized in customer_name_map:
        # Cliente duplicado - usar el existente
        existing_id = customer_name_map[name_normalized]
        print(f"   Cliente duplicado: '{customer['name']}' -> ID {existing_id}")
    else:
        # Nuevo cliente
        new_id = len(customers_clean) + 1
        customer["id"] = new_id
        customers_clean.append(customer)
        customer_name_map[name_normalized] = new_id
        print(f"   Cliente nuevo: '{customer['name']}' -> ID {new_id}")

print(f"   Total clientes: {len(customers)} -> {len(customers_clean)}")

# 2. Crear mapeo de customer_id viejo a nuevo
customer_id_map = {}
for old_customer in customers:
    name_normalized = old_customer["name"].upper().strip()
    new_id = customer_name_map[name_normalized]
    customer_id_map[old_customer["id"]] = new_id

# 3. Actualizar pedidos con customer_id correcto
print("\n2. Actualizando pedidos...")
orders_clean = []
for order in orders:
    old_customer_id = order.get("customer_id")
    if old_customer_id in customer_id_map:
        order["customer_id"] = customer_id_map[old_customer_id]
    
    # Asegurar coordenadas válidas
    if order.get("lat") is None:
        order["lat"] = 0.0
    if order.get("lng") is None:
        order["lng"] = 0.0
    
    # Resetear estado si no está en load_order
    order_id = order.get("id")
    in_load_order = any(order_id in lo.get("order_ids", []) for lo in load_orders)
    if order.get("status") == "Asignado" and not in_load_order:
        order["status"] = "Pendiente_Agrupación"
    
    orders_clean.append(order)

print(f"   Pedidos actualizados: {len(orders_clean)}")

# 4. Limpiar load_orders - actualizar order_ids si hay cambios
print("\n3. Verificando load_orders...")
load_orders_clean = []
valid_order_ids = {o.get("id") for o in orders_clean}

for lo in load_orders:
    order_ids = lo.get("order_ids", [])
    valid_ids = [oid for oid in order_ids if oid in valid_order_ids]
    
    if valid_ids:
        lo["order_ids"] = valid_ids
        load_orders_clean.append(lo)
        print(f"   Load Order {lo.get('id')}: {len(valid_ids)} pedidos validos")
    else:
        print(f"   [ELIMINAR] Load Order {lo.get('id')} sin pedidos validos")

# 5. Guardar
print("\n4. Guardando datos...")
save_json("customers.json", customers_clean)
save_json("orders.json", orders_clean)
save_json("load_orders.json", load_orders_clean)

print("\n[OK] Depuracion final completada!")
print(f"\nResumen final:")
print(f"   - Clientes: {len(customers_clean)}")
print(f"   - Pedidos: {len(orders_clean)}")
print(f"   - Load Orders: {len(load_orders_clean)}")
