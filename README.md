# Sistema TMS (Transport Management System)

Sistema completo de gestión de transporte con tres componentes principales:

1. **API Backend** (FastAPI + JSON)
2. **App Móvil** (Flutter)
3. **Panel Web** (React + Vite + Tailwind)

## Estructura del Proyecto

```
TMS/
├── Api/              # Backend FastAPI con persistencia JSON
├── AppMovil/         # Aplicación Flutter para choferes
└── WebSite/          # Panel administrativo React
```

## Inicio Rápido

### 1. API Backend

```bash
cd Api
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

La API estará disponible en: `http://localhost:8000`
Documentación: `http://localhost:8000/docs`

### 2. App Móvil (Flutter)

```bash
cd AppMovil
flutter pub get
flutter run
```

**Nota**: Configurar la URL de la API en `lib/services/api_service.dart`:
- Emulador Android: `http://10.0.2.2:8000/api`
- Dispositivo físico: `http://TU_IP:8000/api`

### 3. Panel Web (React)

```bash
cd WebSite
npm install
npm run dev
```

El panel estará disponible en: `http://localhost:3000`

## Características Principales

### API Backend
- ✅ Autenticación JWT
- ✅ Gestión de usuarios (admin/chofer)
- ✅ CRUD de planeaciones, rutas y paradas
- ✅ Registro de entregas con fotos y firmas
- ✅ Sistema de reportes e historial
- ✅ Persistencia en archivos JSON

### App Móvil
- ✅ Login para choferes
- ✅ Vista "Mi Día" con planeaciones asignadas
- ✅ Mapa de ruta con integración a Google Maps
- ✅ Proceso de entrega completo:
  - Registro de llegada
  - Captura de 2 fotos
  - Firma digital del cliente
  - Reporte de incidencias

### Panel Web
- ✅ Login para administradores
- ✅ Carga de planeaciones (JSON con vista previa)
- ✅ Monitor de repartos en tiempo real
- ✅ Módulo de validación de carga en almacén
- ✅ Historial y evidencias con filtros avanzados

## Entidades del Sistema

- **Usuarios**: ID, nombre, rol (admin/chofer), password
- **Planeaciones**: ID, fecha, ruta_id, estado
- **Rutas**: ID, chofer_id, vehiculo, lista_de_paradas
- **Paradas/Entregas**: ID, ruta_id, cliente, direccion, coordenadas, orden_entrega, estado, evidencia_url, firma_base64, notas_incidente
- **Historial**: Log de eventos con timestamp

## Endpoints Principales

### Autenticación
- `POST /api/auth/login` - Login
- `GET /api/auth/validate` - Validar token

### Planeación
- `POST /api/planeacion/cargar-layout` - Cargar layout JSON
- `GET /api/planeacion` - Consultar planeaciones

### Rutas
- `GET /api/rutas/{ruta_id}` - Obtener ruta óptima
- `PUT /api/rutas/{ruta_id}` - Actualizar ruta

### Entregas
- `PATCH /api/entregas/{parada_id}/llegada` - Registrar llegada
- `PATCH /api/entregas/{parada_id}/entrega` - Registrar entrega
- `PATCH /api/entregas/{parada_id}/incidencia` - Reportar incidencia

### Reportes
- `GET /api/reportes/historial` - Historial completo
- `GET /api/reportes/entregas` - Entregas con filtros
- `GET /api/reportes/dashboard` - Dashboard con estadísticas

## Datos de Prueba

Los archivos JSON se crean automáticamente en `Api/data/` al ejecutar la API por primera vez. Puedes inicializar datos de prueba manualmente o mediante los endpoints.

## Notas Importantes

1. **CORS**: La API tiene CORS habilitado para todos los orígenes (ajustar en producción)
2. **Seguridad**: El token JWT usa una clave secreta simple (cambiar en producción)
3. **Persistencia**: Los datos se guardan en archivos JSON locales (considerar migrar a base de datos en producción)
4. **URLs**: Ajustar las URLs de la API en la app móvil según el entorno

## Tecnologías Utilizadas

- **Backend**: FastAPI, Pydantic, JWT, Python
- **Móvil**: Flutter, Provider, HTTP, Image Picker, Signature
- **Web**: React, Vite, Tailwind CSS, React Router

## Licencia

Este proyecto es de uso interno.
