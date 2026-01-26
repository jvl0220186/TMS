# TMS Website - React + Vite + Tailwind

Panel administrativo web desarrollado con React, Vite y Tailwind CSS.

## Instalación

```bash
npm install
```

## Ejecución

```bash
npm run dev
```

La aplicación estará disponible en: `http://localhost:3000`

## Características

- **Login**: Autenticación de administradores
- **Carga de Planeación**: Subida de archivos JSON con vista previa
- **Monitor de Repartos**: Dashboard en tiempo real de rutas activas
- **Carga en Almacén**: Validación de carga de camiones
- **Historial y Evidencias**: Visualización de entregas con filtros avanzados y modal de detalles

## Estructura

- `src/App.jsx`: Componente principal con rutas
- `src/contexts/`: Contexto de autenticación
- `src/services/`: Servicio centralizado de API
- `src/screens/`: Pantallas principales
- `src/components/`: Componentes reutilizables

## Configuración

El proxy de Vite está configurado para redirigir `/api` a `http://localhost:8000`. Ajusta la URL en `vite.config.js` si es necesario.
