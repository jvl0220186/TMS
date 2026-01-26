import { useState, useEffect } from 'react'
import apiService from '../services/apiService'

export default function CargaAlmacenScreen() {
  const [planeaciones, setPlaneaciones] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedPlaneacion, setSelectedPlaneacion] = useState(null)
  const [validado, setValidado] = useState(false)

  useEffect(() => {
    loadPlaneaciones()
  }, [])

  const loadPlaneaciones = async () => {
    try {
      const data = await apiService.obtenerPlaneaciones(null, 'pendiente')
      setPlaneaciones(data)
    } catch (error) {
      console.error('Error cargando planeaciones:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleValidar = () => {
    setValidado(true)
    // Aquí se podría enviar una actualización a la API
    alert('Carga validada exitosamente')
  }

  if (loading) {
    return <div className="text-center py-12">Cargando...</div>
  }

  return (
    <div className="px-4 py-6">
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Carga en Almacén</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Planeaciones Pendientes</h2>
          <div className="space-y-2">
            {planeaciones.length === 0 ? (
              <p className="text-gray-500">No hay planeaciones pendientes</p>
            ) : (
              planeaciones.map((p) => (
                <div
                  key={p.planeacion_id}
                  className={`p-4 border rounded cursor-pointer ${
                    selectedPlaneacion?.planeacion_id === p.planeacion_id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                  onClick={() => {
                    setSelectedPlaneacion(p)
                    setValidado(false)
                  }}
                >
                  <div className="font-semibold">Planeación {p.planeacion_id}</div>
                  <div className="text-sm text-gray-600">Fecha: {p.fecha_creacion}</div>
                  <div className="text-sm text-gray-600">Vehículo: {p.vehiculo_placas}</div>
                  <div className="text-sm text-gray-600">Paradas: {p.ruta_optimizada?.length || 0}</div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Validación de Carga</h2>
          {selectedPlaneacion ? (
            <div>
              <div className="mb-4">
                <p className="text-sm text-gray-600 mb-2">
                  Confirme que la carga del camión coincide con el layout de la planeación:
                </p>
                <div className="bg-gray-50 p-4 rounded">
                  <p><strong>Planeación:</strong> {selectedPlaneacion.planeacion_id}</p>
                  <p><strong>Vehículo:</strong> {selectedPlaneacion.vehiculo_placas}</p>
                  <p><strong>Fecha:</strong> {selectedPlaneacion.fecha_creacion}</p>
                  <p><strong>Paradas:</strong> {selectedPlaneacion.ruta_optimizada?.length || 0}</p>
                </div>
              </div>
              <button
                onClick={handleValidar}
                disabled={validado}
                className={`w-full py-2 px-4 rounded ${
                  validado
                    ? 'bg-green-500 text-white'
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
              >
                {validado ? '✓ Validado' : 'Confirmar Validación'}
              </button>
            </div>
          ) : (
            <p className="text-gray-500">Seleccione una planeación para validar</p>
          )}
        </div>
      </div>
    </div>
  )
}
