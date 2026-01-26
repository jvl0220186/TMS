# Comandos para Ejecutar TMS v2

## Paso 1: Generar Datos de Ejemplo
```bash
cd C:\DNSolutions\TMS\Api
python generate_sample_data.py
```

## Paso 2: Iniciar API v2
```bash
cd C:\DNSolutions\TMS\Api
python -m uvicorn main_v2:app --reload --port 8001
```

O alternativamente:
```bash
cd C:\DNSolutions\TMS\Api
python main_v2.py
```

## Paso 3: Iniciar Frontend
```bash
cd C:\DNSolutions\TMS\WebSite
npm start
```

## Verificar que Funciona

1. Abrir navegador en: `http://localhost:3000`
2. Login con: `admin` / `admin123`
3. Deberías ver el Dashboard con estadísticas

## Estructura de Archivos

### Backend (Api/)
- `main_v2.py` - API principal v2
- `models_v2.py` - Modelos Pydantic
- `storage_v2.py` - Sistema de almacenamiento JSON
- `generate_sample_data.py` - Generador de datos
- `data/` - Archivos JSON de datos

### Frontend (WebSite/src/)
- `AppV2.js` - App principal v2
- `services/apiServiceV2.js` - Servicio API v2
- `contexts/AuthContextV2.jsx` - Contexto de autenticación v2
- `screens/LoginScreenV2.jsx` - Login v2
- `screens/DashboardV2.jsx` - Dashboard v2
- `screens/CargaPedidosScreen.jsx` - Carga de pedidos
- `screens/AgrupacionScreen.jsx` - Agrupación
- `components/LayoutV2.js` - Layout v2

## Notas

- La API v2 corre en puerto 8001 (para no conflictuar con v1 en 8000)
- El frontend está configurado para usar el proxy en puerto 8001
- Los datos se guardan automáticamente en `Api/data/*.json`
