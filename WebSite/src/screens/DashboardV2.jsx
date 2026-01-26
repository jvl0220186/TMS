import { useState, useEffect } from 'react'
import apiServiceV2 from '../services/apiServiceV2'
import { Link } from 'react-router-dom'

export default function DashboardV2() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [recentOrders, setRecentOrders] = useState([])
  const [recentLoadOrders, setRecentLoadOrders] = useState([])

  useEffect(() => {
    loadDashboard()
    const interval = setInterval(loadDashboard, 30000) // Actualizar cada 30s
    return () => clearInterval(interval)
  }, [])

  const loadDashboard = async () => {
    try {
      const [dashboardData, ordersData, loadOrdersData] = await Promise.all([
        apiServiceV2.getDashboard(),
        apiServiceV2.getOrders(),
        apiServiceV2.getLoadOrders()
      ])
      setStats(dashboardData)
      setRecentOrders(ordersData.slice(0, 5))
      setRecentLoadOrders(loadOrdersData.slice(0, 5))
    } catch (error) {
      console.error('Error cargando dashboard:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  const statCards = [
    {
      title: 'Total Pedidos',
      value: stats?.total_orders || 0,
      icon: '📦',
      color: 'from-blue-500 to-blue-600',
      bgColor: 'bg-blue-50',
      textColor: 'text-blue-600'
    },
    {
      title: 'Pendientes Agrupación',
      value: stats?.orders_pendientes || 0,
      icon: '⏳',
      color: 'from-yellow-500 to-yellow-600',
      bgColor: 'bg-yellow-50',
      textColor: 'text-yellow-600'
    },
    {
      title: 'En Ruta',
      value: stats?.load_orders_en_ruta || 0,
      icon: '🚚',
      color: 'from-green-500 to-green-600',
      bgColor: 'bg-green-50',
      textColor: 'text-green-600'
    },
    {
      title: 'Entregados',
      value: stats?.orders_entregados || 0,
      icon: '✅',
      color: 'from-emerald-500 to-emerald-600',
      bgColor: 'bg-emerald-50',
      textColor: 'text-emerald-600'
    },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">Vista general del sistema de gestión</p>
        </div>
        <button
          onClick={loadDashboard}
          className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 shadow-sm"
        >
          🔄 Actualizar
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat, index) => (
          <div
            key={index}
            className="bg-white rounded-xl shadow-lg overflow-hidden border border-gray-100 hover:shadow-xl transition-shadow duration-300"
          >
            <div className={`bg-gradient-to-r ${stat.color} p-6`}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-white/80 text-sm font-medium">{stat.title}</p>
                  <p className="text-white text-3xl font-bold mt-2">{stat.value}</p>
                </div>
                <div className="text-4xl opacity-80">{stat.icon}</div>
              </div>
            </div>
            <div className="p-4 bg-gray-50">
              <div className="flex items-center text-xs text-gray-600">
                <span className="w-2 h-2 bg-green-400 rounded-full mr-2 animate-pulse"></span>
                Actualizado hace unos segundos
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Acciones Rápidas</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link
            to="/carga-pedidos"
            className="flex items-center space-x-4 p-4 bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg hover:from-blue-100 hover:to-blue-200 transition-all duration-200 border border-blue-200"
          >
            <div className="text-3xl">📤</div>
            <div>
              <div className="font-semibold text-gray-900">Cargar Pedidos</div>
              <div className="text-sm text-gray-600">Importar desde Excel</div>
            </div>
          </Link>
          <Link
            to="/agrupacion"
            className="flex items-center space-x-4 p-4 bg-gradient-to-r from-green-50 to-green-100 rounded-lg hover:from-green-100 hover:to-green-200 transition-all duration-200 border border-green-200"
          >
            <div className="text-3xl">📦</div>
            <div>
              <div className="font-semibold text-gray-900">Agrupar Pedidos</div>
              <div className="text-sm text-gray-600">Crear orden de carga</div>
            </div>
          </Link>
          <Link
            to="/monitor-rutas"
            className="flex items-center space-x-4 p-4 bg-gradient-to-r from-purple-50 to-purple-100 rounded-lg hover:from-purple-100 hover:to-purple-200 transition-all duration-200 border border-purple-200"
          >
            <div className="text-3xl">🚚</div>
            <div>
              <div className="font-semibold text-gray-900">Monitor de Rutas</div>
              <div className="text-sm text-gray-600">Seguimiento en vivo</div>
            </div>
          </Link>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Orders */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">Pedidos Recientes</h2>
            <Link to="/agrupacion" className="text-sm text-blue-600 hover:text-blue-700 font-medium">
              Ver todos →
            </Link>
          </div>
          <div className="space-y-3">
            {recentOrders.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No hay pedidos</p>
            ) : (
              recentOrders.map((order) => (
                <div
                  key={order.id}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className="flex-1">
                    <div className="font-semibold text-gray-900">{order.id}</div>
                    <div className="text-sm text-gray-600 truncate">{order.full_address}</div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      order.status === 'Pendiente_Agrupación' ? 'bg-yellow-100 text-yellow-800' :
                      order.status === 'Asignado' ? 'bg-blue-100 text-blue-800' :
                      order.status === 'Cargado' ? 'bg-purple-100 text-purple-800' :
                      order.status === 'Entregado' ? 'bg-green-100 text-green-800' :
                      'bg-gray-100 text-gray-800'
                    }`}>
                      {order.status}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Recent Load Orders */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">Órdenes de Carga</h2>
            <Link to="/monitor-rutas" className="text-sm text-blue-600 hover:text-blue-700 font-medium">
              Ver todas →
            </Link>
          </div>
          <div className="space-y-3">
            {recentLoadOrders.length === 0 ? (
              <p className="text-gray-500 text-center py-8">No hay órdenes de carga</p>
            ) : (
              recentLoadOrders.map((lo) => (
                <div
                  key={lo.id}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className="flex-1">
                    <div className="font-semibold text-gray-900">{lo.id}</div>
                    <div className="text-sm text-gray-600">
                      {lo.order_ids?.length || 0} pedidos
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      lo.status === 'Pendiente_Carga' ? 'bg-yellow-100 text-yellow-800' :
                      lo.status === 'En_Ruta' ? 'bg-green-100 text-green-800' :
                      lo.status === 'Finalizada' ? 'bg-gray-100 text-gray-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {lo.status}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
