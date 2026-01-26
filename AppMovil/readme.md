# TMS App Móvil - Flutter

Aplicación móvil para Android desarrollada en Flutter para choferes del sistema TMS.

## Requisitos

- Flutter SDK 3.0.0 o superior
- Android Studio / VS Code con extensiones de Flutter
- Dispositivo Android o emulador

## Instalación

1. Instalar dependencias:
```bash
flutter pub get
```

2. Configurar URL de la API:
Editar `lib/services/api_service.dart` y cambiar `baseUrl` si es necesario:
```dart
static const String baseUrl = 'http://TU_IP:8000/api';
```

Para emulador Android, usar: `http://10.0.2.2:8000/api`
Para dispositivo físico, usar la IP de tu máquina: `http://192.168.x.x:8000/api`

## Ejecución

```bash
flutter run
```

## Características

- **Login**: Autenticación de choferes
- **Mi Día**: Lista de planeaciones asignadas
- **Mapa de Ruta**: Visualización de paradas ordenadas con integración a Google Maps
- **Proceso de Entrega**:
  - Registro de llegada
  - Captura de 2 fotos
  - Firma digital del cliente
  - Reporte de incidencias

## Estructura

- `lib/main.dart`: Punto de entrada
- `lib/providers/`: Gestión de estado (Provider)
- `lib/services/`: Servicio de API
- `lib/screens/`: Pantallas de la aplicación
- `lib/widgets/`: Componentes reutilizables
