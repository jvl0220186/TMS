"""
Procesador de archivos Excel para cargar pedidos
Solo requiere PEDIDOS - Las planeaciones se generan automáticamente
"""
from openpyxl import load_workbook
from typing import Dict, List
import json
from datetime import datetime

def procesar_excel(file_path: str) -> Dict:
    """
    Procesa un archivo Excel con solo PEDIDOS
    
    El Excel solo necesita la hoja:
    - PEDIDOS (con columnas: pedido_id, cliente, direccion_texto)
    
    Las coordenadas se geocodificarán automáticamente desde la dirección.
    Las planeaciones se generan automáticamente después de procesar los pedidos.
    """
    wb = load_workbook(file_path, data_only=True)
    
    resultado = {
        "pedidos": []
    }
    
    # Procesar hoja PEDIDOS (única hoja requerida)
    if "PEDIDOS" not in wb.sheetnames:
        raise ValueError("El archivo Excel debe contener la hoja 'PEDIDOS'")
    
    ws = wb["PEDIDOS"]
    headers = [cell.value for cell in ws[1] if cell.value]
    
    for row in ws.iter_rows(min_row=2, values_only=False):
        if not any(cell.value for cell in row):
            continue
        
        pedido = {}
        for i, header in enumerate(headers):
            if i < len(row):
                value = row[i].value
                if value is not None:
                    header_str = str(header).strip().lower()
                    
                    if header_str == "pedido_id":
                        pedido["pedido_id"] = str(value).strip()
                    elif header_str == "cliente":
                        pedido["cliente"] = str(value).strip()
                    elif header_str == "direccion_texto":
                        pedido["direccion_texto"] = str(value).strip()
                    elif header_str == "detalles":
                        # Procesar JSON string o lista
                        if isinstance(value, str):
                            try:
                                pedido["detalles"] = json.loads(value)
                            except:
                                pedido["detalles"] = []
                        else:
                            pedido["detalles"] = value if isinstance(value, list) else []
                    elif header_str in ["peso_total_kg", "volumen_total_m3"]:
                        try:
                            pedido[header_str] = float(value) if value else 0.0
                        except:
                            pedido[header_str] = 0.0
                    else:
                        pedido[header_str] = value
        
        if pedido:
            # Validar que tenga las columnas requeridas
            if not pedido.get("pedido_id") or not pedido.get("cliente") or not pedido.get("direccion_texto"):
                continue  # Saltar pedidos incompletos
            
            # Valores por defecto
            if "pedido_id" not in pedido:
                pedido["pedido_id"] = f"ORD-{datetime.now().strftime('%Y%m%d')}-{len(resultado['pedidos']) + 1}"
            
            # Las coordenadas se geocodificarán automáticamente después
            pedido["coordenadas"] = {"lat": 0.0, "lng": 0.0}
            pedido["estado_geocodificacion"] = "pendiente"  # Pendiente de geocodificar
            
            # Valores opcionales
            if "detalles" not in pedido:
                pedido["detalles"] = []
            if "peso_total_kg" not in pedido:
                pedido["peso_total_kg"] = 0.0
            if "volumen_total_m3" not in pedido:
                pedido["volumen_total_m3"] = 0.0
            
            resultado["pedidos"].append(pedido)
    
    return resultado
