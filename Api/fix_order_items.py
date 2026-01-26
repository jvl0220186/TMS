"""
Script para agregar items a órdenes que no tienen items
"""
import json
from pathlib import Path

def fix_order_items():
    """Agregar items genéricos a órdenes que no tienen items"""
    data_dir = Path("data")
    
    # Cargar órdenes
    orders_file = data_dir / "orders.json"
    with open(orders_file, "r", encoding="utf-8") as f:
        orders = json.load(f)
    
    # Cargar order_items
    items_file = data_dir / "order_items.json"
    with open(items_file, "r", encoding="utf-8") as f:
        order_items = json.load(f)
    
    # Obtener IDs de órdenes que ya tienen items
    orders_with_items = set(item.get("order_id") for item in order_items)
    
    # Encontrar órdenes sin items
    orders_without_items = [o for o in orders if o.get("id") not in orders_with_items]
    
    print(f"Órdenes sin items: {len(orders_without_items)}")
    
    # Obtener el siguiente ID disponible
    next_id = max([item.get("id", 0) for item in order_items], default=0) + 1
    
    # Agregar items genéricos a órdenes sin items
    for order in orders_without_items:
        order_item = {
            "id": next_id,
            "order_id": order.get("id"),
            "sku": "GEN-001",
            "description": "Mercancía General",
            "quantity": 1,
            "unit": "Pedido"
        }
        order_items.append(order_item)
        next_id += 1
        print(f"Agregado item genérico a orden {order.get('id')}")
    
    # Guardar order_items actualizado
    with open(items_file, "w", encoding="utf-8") as f:
        json.dump(order_items, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal items después de la corrección: {len(order_items)}")
    print("¡Corrección completada!")

if __name__ == "__main__":
    fix_order_items()
