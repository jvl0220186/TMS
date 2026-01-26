# TMS API - FastAPI Backend

API REST para el sistema de gestión de transporte (TMS) con persistencia en archivos JSON.

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

La API estará disponible en: `http://localhost:8000`

Documentación interactiva: `http://localhost:8000/docs`

## Estructura

- `main.py`: Endpoints principales de la API
- `models.py`: Modelos Pydantic para validación
- `auth.py`: Funciones de autenticación JWT
- `auth_deps.py`: Dependencias de autenticación
- `storage.py`: Gestión de persistencia en archivos JSON
- `data/`: Carpeta con archivos JSON de cada entidad

## Endpoints

### Autenticación
- `POST /api/auth/login` - Login de usuario
- `GET /api/auth/validate` - Validar token

### Planeación
- `POST /api/planeacion` - Crear planeación
- `POST /api/planeacion/cargar-layout` - Cargar layout completo (JSON)
- `GET /api/planeacion` - Consultar planeaciones (filtros: fecha, estado)

### Rutas
- `GET /api/rutas` - Listar rutas
- `GET /api/rutas/{ruta_id}` - Obtener ruta óptima ordenada
- `PUT /api/rutas/{ruta_id}` - Actualizar estado de ruta

### Entregas
- `PATCH /api/entregas/{parada_id}/llegada` - Registrar llegada
- `PATCH /api/entregas/{parada_id}/entrega` - Registrar entrega con foto/firma
- `PATCH /api/entregas/{parada_id}/incidencia` - Reportar incidencia

### Reportes
- `GET /api/reportes/historial` - Historial completo con filtros
- `GET /api/reportes/entregas` - Entregas con filtros avanzados
- `GET /api/reportes/dashboard` - Dashboard con estadísticas

## Datos de Prueba

Los archivos JSON se crean automáticamente en la carpeta `data/`. Puedes inicializar datos de prueba manualmente o mediante los endpoints.
