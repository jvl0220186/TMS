"""
Script para agregar coordenadas a órdenes que no las tienen
"""
import json
from pathlib import Path

def fix_coordinates():
    """Agregar coordenadas por defecto a órdenes sin coordenadas"""
    data_dir = Path("data")
    
    # Cargar órdenes
    orders_file = data_dir / "orders.json"
    with open(orders_file, "r", encoding="utf-8") as f:
        orders = json.load(f)
    
    updated = 0
    
    # Actualizar órdenes sin coordenadas
    for order in orders:
        if not order.get("lat") or not order.get("lng"):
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
            
            order["lat"] = default_lat
            order["lng"] = default_lng
            updated += 1
            print(f"Actualizada orden {order.get('id')} con coordenadas: {default_lat}, {default_lng}")
    
    # Guardar órdenes actualizadas
    with open(orders_file, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal órdenes actualizadas: {updated}")
    print("¡Corrección completada!")

if __name__ == "__main__":
    fix_coordinates()
