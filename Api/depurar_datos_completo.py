"""
Depuración completa: Consolidar clientes duplicados y limpiar datos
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

print("Depuracion completa de datos...")

# Cargar
customers = load_json("customers.json")
orders = load_json("orders.json")
load_orders = load_json("load_orders.json")
order_items = load_json("order_items.json")

# 1. Consolidar clientes duplicados
print("\n1. Consolidando clientes duplicados...")
customers_clean = []
customer_name_to_id = {}  # nombre normalizado -> id

# Mapeo manual de duplicados conocidos
duplicate_map = {
    "SUMERMERCADO CENTRAL": "Supermercado Central",
    "TIENDA CONVENIENCIA": "Tienda de Conveniencia"
}

for customer in customers:
    name_normalized = customer["name"].upper().strip()
    
    # Verificar si es un duplicado conocido
    if name_normalized in duplicate_map:
        # Buscar el cliente original
        original_name = duplicate_map[name_normalized]
        original_normalized = original_name.upper().strip()
        
        if original_normalized in customer_name_to_id:
            # Ya existe el cliente original, usar ese ID
            new_id = customer_name_to_id[original_normalized]
            print(f"   Duplicado: '{customer['name']}' -> '{original_name}' (ID {new_id})")
        else:
            # Crear el cliente original
            new_id = len(customers_clean) + 1
            original_customer = {
                "id": new_id,
                "name": original_name,
                "tax_id": customer.get("tax_id"),
                "default_address": customer.get("default_address", ""),
                "default_lat": customer.get("default_lat"),
                "default_lng": customer.get("default_lng")
            }
            customers_clean.append(original_customer)
            customer_name_to_id[original_normalized] = new_id
            print(f"   Cliente original creado: '{original_name}' (ID {new_id})")
    else:
        # Cliente nuevo o único
        if name_normalized not in customer_name_to_id:
            new_id = len(customers_clean) + 1
            customer["id"] = new_id
            customers_clean.append(customer)
            customer_name_to_id[name_normalized] = new_id
            print(f"   Cliente: '{customer['name']}' (ID {new_id})")

# Crear mapeo de IDs viejos a nuevos
customer_id_map = {}
for old_customer in customers:
    name_normalized = old_customer["name"].upper().strip()
    
    if name_normalized in duplicate_map:
        # Es duplicado, mapear al original
        original_name = duplicate_map[name_normalized]
        original_normalized = original_name.upper().strip()
        customer_id_map[old_customer["id"]] = customer_name_to_id[original_normalized]
    else:
        # Cliente único
        customer_id_map[old_customer["id"]] = customer_name_to_id[name_normalized]

print(f"   Clientes consolidados: {len(customers)} -> {len(customers_clean)}")

# 2. Actualizar pedidos
print("\n2. Actualizando pedidos...")
orders_clean = []
for order in orders:
    old_customer_id = order.get("customer_id")
    if old_customer_id in customer_id_map:
        order["customer_id"] = customer_id_map[old_customer_id]
        print(f"   Pedido {order.get('id')}: customer_id {old_customer_id} -> {customer_id_map[old_customer_id]}")
    
    # Coordenadas
    if order.get("lat") is None:
        order["lat"] = 0.0
    if order.get("lng") is None:
        order["lng"] = 0.0
    
    # Estado - resetear si no está en load_order
    order_id = order.get("id")
    in_load_order = any(order_id in lo.get("order_ids", []) for lo in load_orders)
    if order.get("status") == "Asignado" and not in_load_order:
        order["status"] = "Pendiente_Agrupación"
        print(f"   Pedido {order_id}: estado resetado a Pendiente_Agrupacion")
    
    orders_clean.append(order)

print(f"   Pedidos actualizados: {len(orders_clean)}")

# 3. Verificar load_orders
print("\n3. Verificando load_orders...")
load_orders_clean = []
valid_order_ids = {o.get("id") for o in orders_clean}

for lo in load_orders:
    order_ids = lo.get("order_ids", [])
    valid_ids = [oid for oid in order_ids if oid in valid_order_ids]
    
    if valid_ids:
        lo["order_ids"] = valid_ids
        load_orders_clean.append(lo)
        print(f"   Load Order {lo.get('id')}: {len(valid_ids)} pedidos")
    else:
        print(f"   [ELIMINAR] Load Order {lo.get('id')} sin pedidos validos")

# 4. Guardar
print("\n4. Guardando...")
save_json("customers.json", customers_clean)
save_json("orders.json", orders_clean)
save_json("load_orders.json", load_orders_clean)

print("\n[OK] Depuracion completa finalizada!")
print(f"\nResumen:")
print(f"   - Clientes: {len(customers_clean)} (de {len(customers)})")
print(f"   - Pedidos: {len(orders_clean)}")
print(f"   - Load Orders: {len(load_orders_clean)}")
