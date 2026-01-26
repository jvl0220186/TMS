import { useState, useEffect } from 'react'
import apiServiceV2 from '../services/apiServiceV2'

export default function MonitorRutasScreen() {
  const [loadOrders, setLoadOrders] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
    const interval = setInterval(loadData, 5000) // Actualizar cada 5 segundos
    return () => clearInterval(interval)
  }, [])

  const loadData = async () => {
    try {
      const data = await apiServiceV2.getLoadOrders()
      setLoadOrders(data)
    } catch (error) {
      console.error('Error cargando load orders:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'Pendiente_Carga':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'En_Ruta':
        return 'bg-green-100 text-green-800 border-green-200'
      case 'Finalizada':
        return 'bg-gray-100 text-gray-800 border-gray-200'
      default:
        return 'bg-blue-100 text-blue-800 border-blue-200'
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Pendiente_Carga':
        return '⏳'
      case 'En_Ruta':
        return '🚚'
      case 'Finalizada':
        return '✅'
      default:
        return '📦'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Monitor de Rutas</h1>
          <p className="text-gray-600 mt-1">Seguimiento en tiempo real de las órdenes de carga</p>
        </div>
        <button
          onClick={loadData}
          className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 shadow-sm"
        >
          🔄 Actualizar
        </button>
      </div>

      {loadOrders.length === 0 ? (
        <div className="bg-white rounded-xl shadow-lg p-12 text-center border border-gray-100">
          <div className="text-6xl mb-4">📭</div>
          <p className="text-gray-500 text-lg">No hay órdenes de carga activas</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6">
          {loadOrders.map((lo) => (
            <div
              key={lo.id}
              className="bg-white rounded-xl shadow-lg p-6 border border-gray-100 hover:shadow-xl transition-shadow"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <span className="text-2xl">{getStatusIcon(lo.status)}</span>
                    <h3 className="text-xl font-bold text-gray-900">{lo.id}</h3>
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold border ${getStatusColor(lo.status)}`}>
                      {lo.status}
                    </span>
                  </div>
                  <div className="text-sm text-gray-600 space-y-1">
                    <p>📦 {lo.order_ids?.length || 0} pedidos asignados</p>
                    <p>📅 {new Date(lo.date_planned).toLocaleDateString('es-MX')}</p>
                  </div>
                </div>
                {lo.return_to_base && (
                  <div className="bg-red-50 border border-red-200 rounded-lg px-3 py-2">
                    <span className="text-red-700 text-sm font-semibold">⚠️ Retorno al almacén</span>
                  </div>
                )}
              </div>

              <div className="mt-4 pt-4 border-t border-gray-200">
                <div className="flex items-center justify-between">
                  <div className="text-sm text-gray-600">
                    Ver detalles de la ruta
                  </div>
                  <button className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors">
                    Ver Detalles →
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
