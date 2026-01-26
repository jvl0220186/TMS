"""
Optimizador de rutas - Genera planeaciones automáticamente desde pedidos
NO requiere coordenadas - Solo agrupa pedidos y asigna choferes
"""
from typing import List, Dict, Any
from datetime import datetime

def optimizar_rutas(pedidos: List[Dict], choferes_disponibles: List[Dict], 
                    max_pedidos_por_ruta: int = 20) -> List[Dict]:
    """
    Genera planeaciones automáticamente desde pedidos
    NO requiere coordenadas - Solo agrupa pedidos y asigna choferes
    
    Args:
        pedidos: Lista de pedidos (sin necesidad de coordenadas)
        choferes_disponibles: Lista de choferes disponibles
        max_pedidos_por_ruta: Máximo número de pedidos por ruta
    
    Returns:
        Lista de planeaciones generadas
    """
    planeaciones = []
    
    # Usar todos los pedidos
    pedidos_validos = pedidos if pedidos else []
    
    if not pedidos_validos:
        return planeaciones
    
    # Agrupar pedidos en lotes de max_pedidos_por_ruta (sin optimización geográfica)
    grupos = []
    for i in range(0, len(pedidos_validos), max_pedidos_por_ruta):
        grupos.append(pedidos_validos[i:i + max_pedidos_por_ruta])
    
    # Crear una planeación por grupo
    for idx, grupo in enumerate(grupos):
        # Asignar chofer (round-robin)
        chofer = choferes_disponibles[idx % len(choferes_disponibles)] if choferes_disponibles else None
        
        # Crear ruta simple en orden de los pedidos (sin optimización geográfica)
        ruta_optimizada = []
        for orden, pedido in enumerate(grupo, 1):
            ruta_optimizada.append({
                "orden_visita": orden,
                "pedido_id": pedido.get("pedido_id"),
                "estado_parada": "pendiente",
                "hora_estimada_llegada": f"{8 + orden}:00:00",
                "validacion_carga_almacen": False
            })
        
        # Crear planeación
        planeacion = {
            "planeacion_id": f"PLAN-{datetime.now().strftime('%Y%m%d')}-{idx + 1}",
            "fecha_creacion": datetime.now().isoformat(),
            "chofer_id": chofer.get("id") if chofer else None,
            "vehiculo_placas": chofer.get("vehiculo_placas", "") if chofer else "",
            "estado_viaje": "pendiente",
            "ruta_optimizada": ruta_optimizada
        }
        
        planeaciones.append(planeacion)
    
    return planeaciones
