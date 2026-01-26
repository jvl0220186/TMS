import { useState, useEffect } from 'react'
import apiService from '../services/apiService'

export default function MonitorRepartosScreen() {
  const [rutas, setRutas] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadRutas()
    const interval = setInterval(loadRutas, 5000) // Actualizar cada 5 segundos
    return () => clearInterval(interval)
  }, [])

  const loadRutas = async () => {
    try {
      const data = await apiService.obtenerPlaneaciones(null, 'en_ruta')
      setRutas(data)
    } catch (error) {
      console.error('Error cargando planeaciones:', error)
    } finally {
      setLoading(false)
    }
  }

  const getProgreso = async (planeacionId) => {
    try {
      const planeacion = await apiService.obtenerPlaneacion(planeacionId)
      const rutaOptimizada = planeacion.ruta_optimizada || []
      
      // Obtener entregas de esta planeación
      const entregas = await apiService.obtenerEntregas(null, planeacionId, null)
      
      const completadas = entregas.filter(e => 
        e.estatus_final === 'entregado_completo' || e.estatus_final === 'entregado_parcial'
      ).length
      const total = rutaOptimizada.length
      const incidencias = entregas.filter(e => 
        e.estatus_final === 'incidente' || e.incidente_reportado
      ).length
      
      return { completadas, total, incidencias }
    } catch (error) {
      return { completadas: 0, total: 0, incidencias: 0 }
    }
  }

  if (loading) {
    return <div className="text-center py-12">Cargando...</div>
  }

  return (
    <div className="px-4 py-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Monitor de Repartos</h1>
        <button
          onClick={loadRutas}
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
        >
          Actualizar
        </button>
      </div>

      {rutas.length === 0 ? (
        <div className="bg-white shadow rounded-lg p-6 text-center">
          <p className="text-gray-500">No hay planeaciones activas en este momento</p>
        </div>
      ) : (
        <div className="grid gap-4">
          {rutas.map((planeacion) => (
            <RutaCard key={planeacion.planeacion_id} planeacion={planeacion} getProgreso={getProgreso} />
          ))}
        </div>
      )}
    </div>
  )
}

function RutaCard({ planeacion, getProgreso }) {
  const [progreso, setProgreso] = useState({ completadas: 0, total: 0, incidencias: 0 })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProgreso()
    const interval = setInterval(loadProgreso, 5000)
    return () => clearInterval(interval)
  }, [planeacion.planeacion_id])

  const loadProgreso = async () => {
    const prog = await getProgreso(planeacion.planeacion_id)
    setProgreso(prog)
    setLoading(false)
  }

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <div className="flex justify-between items-start">
        <div>
          <h3 className="text-lg font-semibold">Planeación {planeacion.planeacion_id}</h3>
          <p className="text-sm text-gray-600">Vehículo: {planeacion.vehiculo_placas}</p>
          <p className="text-sm text-gray-600">Chofer ID: {planeacion.chofer_id}</p>
          <p className="text-sm text-gray-600">Estado: {planeacion.estado_viaje}</p>
        </div>
        <div className="text-right">
          {loading ? (
            <div className="text-gray-500">Cargando...</div>
          ) : (
            <>
              <div className="text-2xl font-bold text-blue-600">
                {progreso.completadas}/{progreso.total}
              </div>
              <div className="text-sm text-gray-500">Entregas</div>
              {progreso.incidencias > 0 && (
                <div className="mt-2 text-sm text-red-600 font-semibold">
                  ⚠ {progreso.incidencias} Incidencias
                </div>
              )}
            </>
          )}
        </div>
      </div>
      <div className="mt-4">
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className="bg-blue-600 h-2 rounded-full"
            style={{ width: `${(progreso.completadas / Math.max(progreso.total, 1)) * 100}%` }}
          />
        </div>
      </div>
    </div>
  )
}
