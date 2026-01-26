"""
Script para generar un archivo Excel con plantilla para cargar pedidos
Solo requiere PEDIDOS - Las planeaciones se generan automáticamente
"""
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("openpyxl no esta instalado. Instalando...")
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl"])
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    OPENPYXL_AVAILABLE = True

# Crear workbook
wb = Workbook()

# Eliminar hoja por defecto
wb.remove(wb.active)

# ========== HOJA: PEDIDOS ==========
ws = wb.create_sheet("PEDIDOS")

# Encabezados (solo los requeridos)
headers = ["pedido_id", "cliente", "direccion_texto"]
ws.append(headers)

# Estilo para encabezados
for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.alignment = Alignment(horizontal="center")

# Datos de ejemplo
ejemplos = [
    ["ORD-001", "Farmacias del Ahorro", "Av. Juarez 150, Centro, Monterrey, CP 64000"],
    ["ORD-002", "Supermercado Central", "Av. Reforma 500, Col. Centro, CDMX, CP 06000"],
    ["ORD-003", "Tienda de Conveniencia", "Calle Principal 123, Guadalajara, Jalisco"],
    ["ORD-004", "Restaurante El Buen Sabor", "Boulevard Industrial 456, Puebla"],
    ["ORD-005", "Farmacia San Pablo", "Calle 5 de Mayo 789, Querétaro"],
]

for row in ejemplos:
    ws.append(row)

# Ajustar ancho de columnas
ws.column_dimensions['A'].width = 15
ws.column_dimensions['B'].width = 30
ws.column_dimensions['C'].width = 60

# ========== HOJA: INSTRUCCIONES ==========
ws2 = wb.create_sheet("INSTRUCCIONES")

instrucciones = [
    ["GUIA PARA CARGAR PEDIDOS - SISTEMA TMS"],
    [""],
    ["INSTRUCCIONES SIMPLES:"],
    [""],
    ["1. SOLO NECESITAS LA HOJA 'PEDIDOS'"],
    ["   El archivo Excel solo debe tener una hoja llamada 'PEDIDOS'"],
    [""],
    ["2. COLUMNAS REQUERIDAS (SOLO ESTAS 3):"],
    ["   - pedido_id: ID único del pedido (ej: ORD-001)"],
    ["   - cliente: Nombre del cliente"],
    ["   - direccion_texto: Dirección completa del cliente"],
    [""],
    ["3. PROCESO AUTOMÁTICO:"],
    ["   ✓ El sistema geocodificará automáticamente las direcciones"],
    ["   ✓ Se optimizarán las rutas automáticamente"],
    ["   ✓ Se asignarán choferes automáticamente"],
    ["   ✓ Se crearán las planeaciones automáticamente"],
    [""],
    ["4. PASOS:"],
    ["   1. Llena la hoja PEDIDOS con tus órdenes (solo las 3 columnas requeridas)"],
    ["   2. Guarda el archivo Excel"],
    ["   3. Sube el Excel en la pantalla 'Carga de Planeación'"],
    ["   4. El sistema procesará todo automáticamente"],
    [""],
    ["IMPORTANTE: NO necesitas proporcionar coordenadas."],
    ["El sistema las obtendrá automáticamente desde las direcciones."],
]

for row in instrucciones:
    ws2.append(row)

# Estilo para el título
ws2['A1'].font = Font(bold=True, size=14, color="366092")
ws2.column_dimensions['A'].width = 80

# Guardar archivo
wb.save("PLANTILLA_CARGA_PEDIDOS.xlsx")
print("Archivo Excel creado: PLANTILLA_CARGA_PEDIDOS.xlsx")
print("Solo requiere la hoja PEDIDOS con: pedido_id, cliente, direccion_texto")
