import { useState, useEffect, useMemo } from 'react'
import apiServiceV2 from '../services/apiServiceV2'

export default function AgrupacionScreen() {
  const [orders, setOrders] = useState([])
  const [vehicles, setVehicles] = useState([])
  const [drivers, setDrivers] = useState([])
  const [selectedOrders, setSelectedOrders] = useState([])
  const [selectedVehicle, setSelectedVehicle] = useState('')
  const [selectedDriver, setSelectedDriver] = useState('')
  const [loading, setLoading] = useState(true)
  const [message, setMessage] = useState('')
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [ordersData, vehiclesData, driversData] = await Promise.all([
        apiServiceV2.getOrders('Pendiente_Agrupación'),
        apiServiceV2.getVehicles(),
        apiServiceV2.getDrivers()
      ])
      setOrders(ordersData)
      setVehicles(vehiclesData)
      setDrivers(driversData)
    } catch (error) {
      console.error('Error cargando datos:', error)
      setMessage(`Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const toggleOrder = (orderId) => {
    if (selectedOrders.includes(orderId)) {
      setSelectedOrders(selectedOrders.filter(id => id !== orderId))
    } else {
      setSelectedOrders([...selectedOrders, orderId])
    }
  }

  const toggleAll = () => {
    if (selectedOrders.length === filteredOrders.length) {
      setSelectedOrders([])
    } else {
      setSelectedOrders(filteredOrders.map(o => o.id))
    }
  }

  // Calcular totales de pedidos seleccionados
  const selectedOrdersData = useMemo(() => {
    return orders.filter(o => selectedOrders.includes(o.id))
  }, [orders, selectedOrders])

  const totalWeight = selectedOrdersData.reduce((sum, o) => sum + (o.total_weight || 0), 0)
  const totalVolume = selectedOrdersData.reduce((sum, o) => sum + (o.total_volume || 0), 0)

  // Filtrar pedidos por búsqueda
  const filteredOrders = useMemo(() => {
    if (!searchTerm) return orders
    const term = searchTerm.toLowerCase()
    return orders.filter(o => 
      o.id.toLowerCase().includes(term) ||
      o.full_address.toLowerCase().includes(term)
    )
  }, [orders, searchTerm])

  // Validar capacidad del vehículo
  const selectedVehicleData = vehicles.find(v => v.id === parseInt(selectedVehicle))
  const exceedsCapacity = selectedVehicleData && (
    totalWeight > selectedVehicleData.max_weight_kg ||
    totalVolume > selectedVehicleData.max_volume_m3
  )

  const handleCreateLoadOrder = async (e) => {
    e.preventDefault()
    if (!selectedVehicle || !selectedDriver || selectedOrders.length === 0) {
      setMessage('Por favor, seleccione vehículo, chofer y al menos un pedido')
      return
    }

    if (exceedsCapacity) {
      setMessage('Error: El peso o volumen excede la capacidad del vehículo seleccionado')
      return
    }

    setLoading(true)
    setMessage('')

    try {
      const result = await apiServiceV2.createLoadOrder(
        parseInt(selectedVehicle),
        parseInt(selectedDriver),
        selectedOrders
      )
      setMessage(`✅ Orden de carga creada exitosamente: ${result.load_order.id}`)
      setSelectedOrders([])
      setSelectedVehicle('')
      setSelectedDriver('')
      await loadData()
    } catch (error) {
      setMessage(`❌ Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  if (loading && orders.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Agrupación de Pedidos</h1>
        <p className="text-gray-600 mt-1">Selecciona pedidos y crea órdenes de carga asignadas a vehículos y choferes</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Panel de Pedidos */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">
              Pedidos Pendientes ({orders.length})
            </h2>
            {orders.length > 0 && (
              <button
                onClick={toggleAll}
                className="text-sm text-blue-600 hover:text-blue-700 font-medium"
              >
                {selectedOrders.length === filteredOrders.length ? 'Deseleccionar todos' : 'Seleccionar todos'}
              </button>
            )}
          </div>

          {/* Search */}
          <div className="mb-4">
            <input
              type="text"
              placeholder="Buscar por ID o dirección..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Orders List */}
          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {filteredOrders.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-5xl mb-4">📭</div>
                <p className="text-gray-500">
                  {searchTerm ? 'No se encontraron pedidos' : 'No hay pedidos pendientes'}
                </p>
              </div>
            ) : (
              filteredOrders.map((order) => {
                const isSelected = selectedOrders.includes(order.id)
                return (
                  <div
                    key={order.id}
                    onClick={() => toggleOrder(order.id)}
                    className={`p-4 border-2 rounded-lg cursor-pointer transition-all duration-200 ${
                      isSelected
                        ? 'border-blue-500 bg-blue-50 shadow-md'
                        : 'border-gray-200 bg-white hover:border-gray-300 hover:shadow-sm'
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <span className="font-bold text-gray-900">{order.id}</span>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            order.status === 'Pendiente_Agrupación' 
                              ? 'bg-yellow-100 text-yellow-800' 
                              : 'bg-gray-100 text-gray-800'
                          }`}>
                            {order.status}
                          </span>
                        </div>
                        <div className="text-sm text-gray-600 mb-2 line-clamp-2">
                          {order.full_address}
                        </div>
                        <div className="flex items-center space-x-4 text-xs text-gray-500">
                          <span>⚖️ {order.total_weight}kg</span>
                          <span>📦 {order.total_volume}m³</span>
                          {order.lat && order.lat !== 0 && (
                            <span className="text-green-600">📍 Geocodificado</span>
                          )}
                        </div>
                      </div>
                      <div className="ml-4">
                        <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ${
                          isSelected
                            ? 'border-blue-500 bg-blue-500'
                            : 'border-gray-300'
                        }`}>
                          {isSelected && (
                            <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                            </svg>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                )
              })
            )}
          </div>
        </div>

        {/* Panel de Creación */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Crear Orden de Carga</h2>
          
          <form onSubmit={handleCreateLoadOrder} className="space-y-6">
            {/* Resumen de Selección */}
            {selectedOrders.length > 0 && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="text-sm font-semibold text-blue-900 mb-2">
                  📋 Resumen de Selección
                </div>
                <div className="space-y-1 text-sm text-blue-800">
                  <div>Pedidos: <strong>{selectedOrders.length}</strong></div>
                  <div>Peso total: <strong>{totalWeight.toFixed(2)}kg</strong></div>
                  <div>Volumen total: <strong>{totalVolume.toFixed(2)}m³</strong></div>
                </div>
              </div>
            )}

            {/* Vehículo */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                🚚 Vehículo
              </label>
              <select
                value={selectedVehicle}
                onChange={(e) => setSelectedVehicle(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                required
              >
                <option value="">Seleccionar vehículo</option>
                {vehicles.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.plates} - {v.model} ({v.max_weight_kg}kg / {v.max_volume_m3}m³)
                  </option>
                ))}
              </select>
              {selectedVehicleData && selectedOrders.length > 0 && (
                <div className={`mt-2 text-xs p-2 rounded ${
                  exceedsCapacity
                    ? 'bg-red-50 text-red-700 border border-red-200'
                    : 'bg-green-50 text-green-700 border border-green-200'
                }`}>
                  {exceedsCapacity ? (
                    <span>⚠️ Excede capacidad: {totalWeight.toFixed(2)}kg / {totalVolume.toFixed(2)}m³</span>
                  ) : (
                    <span>✅ Dentro de capacidad: {((selectedVehicleData.max_weight_kg - totalWeight) / selectedVehicleData.max_weight_kg * 100).toFixed(0)}% disponible</span>
                  )}
                </div>
              )}
            </div>

            {/* Chofer */}
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                👤 Chofer
              </label>
              <select
                value={selectedDriver}
                onChange={(e) => setSelectedDriver(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                required
              >
                <option value="">Seleccionar chofer</option>
                {drivers.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.full_name}
                  </option>
                ))}
              </select>
            </div>

            {/* Message */}
            {message && (
              <div className={`p-4 rounded-lg border ${
                message.includes('Error') || message.includes('❌')
                  ? 'bg-red-50 border-red-200 text-red-800'
                  : 'bg-green-50 border-green-200 text-green-800'
              }`}>
                {message}
              </div>
            )}

            {/* Submit Button */}
            <button
              type="submit"
              disabled={!selectedVehicle || !selectedDriver || selectedOrders.length === 0 || loading || exceedsCapacity}
              className="w-full py-4 bg-gradient-to-r from-green-600 to-green-700 text-white rounded-lg font-semibold text-lg hover:from-green-700 hover:to-green-800 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-[1.02] disabled:transform-none"
            >
              {loading ? (
                <span className="flex items-center justify-center">
                  <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Creando...
                </span>
              ) : (
                '✅ Crear Orden de Carga'
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
