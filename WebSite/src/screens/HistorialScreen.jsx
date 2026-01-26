import { useState, useEffect } from 'react'
import apiService from '../services/apiService'

export default function HistorialScreen() {
  const [entregas, setEntregas] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    fechaInicio: '',
    fechaFin: '',
    estado: '',
    choferId: '',
    cliente: '',
  })
  const [selectedEntrega, setSelectedEntrega] = useState(null)

  useEffect(() => {
    loadEntregas()
  }, [])

  const loadEntregas = async () => {
    setLoading(true)
    try {
      // Usar el nuevo endpoint de entregas
      const data = await apiService.obtenerEntregas(
        null, // pedidoId
        null, // planeacionId
        filters.estado || null // estatusFinal
      )
      
      // Filtrar por fecha si se proporciona
      let filtered = data
      if (filters.fechaInicio) {
        filtered = filtered.filter(e => 
          e.fecha_hora_entrega && e.fecha_hora_entrega >= filters.fechaInicio
        )
      }
      if (filters.fechaFin) {
        filtered = filtered.filter(e => 
          e.fecha_hora_entrega && e.fecha_hora_entrega <= filters.fechaFin
        )
      }
      
      setEntregas(filtered)
    } catch (error) {
      console.error('Error cargando entregas:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleFilterChange = (field, value) => {
    setFilters({ ...filters, [field]: value })
  }

  const handleApplyFilters = () => {
    loadEntregas()
  }

  return (
    <div className="px-4 py-6">
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Historial y Evidencias</h1>

      <div className="bg-white shadow rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Filtros</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Fecha Inicio
            </label>
            <input
              type="date"
              value={filters.fechaInicio}
              onChange={(e) => handleFilterChange('fechaInicio', e.target.value)}
              className="w-full border border-gray-300 rounded px-3 py-2"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Fecha Fin
            </label>
            <input
              type="date"
              value={filters.fechaFin}
              onChange={(e) => handleFilterChange('fechaFin', e.target.value)}
              className="w-full border border-gray-300 rounded px-3 py-2"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Estado
            </label>
            <select
              value={filters.estado}
              onChange={(e) => handleFilterChange('estado', e.target.value)}
              className="w-full border border-gray-300 rounded px-3 py-2"
            >
              <option value="">Todos</option>
              <option value="pendiente">Pendiente</option>
              <option value="entregado_completo">Entregado Completo</option>
              <option value="entregado_parcial">Entregado Parcial</option>
              <option value="rechazado">Rechazado</option>
              <option value="incidente">Incidencia</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Chofer ID
            </label>
            <input
              type="number"
              value={filters.choferId}
              onChange={(e) => handleFilterChange('choferId', e.target.value)}
              className="w-full border border-gray-300 rounded px-3 py-2"
              placeholder="ID del chofer"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Cliente
            </label>
            <input
              type="text"
              value={filters.cliente}
              onChange={(e) => handleFilterChange('cliente', e.target.value)}
              className="w-full border border-gray-300 rounded px-3 py-2"
              placeholder="Nombre del cliente"
            />
          </div>
        </div>
        <button
          onClick={handleApplyFilters}
          className="mt-4 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
        >
          Aplicar Filtros
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12">Cargando...</div>
      ) : (
        <div className="bg-white shadow rounded-lg overflow-hidden">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Cliente
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Dirección
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Estado
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Fecha Entrega
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Acciones
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {entregas.map((entrega) => {
                // Obtener datos del pedido para mostrar cliente y dirección
                const pedidoId = entrega.pedido_id
                return (
                  <tr key={entrega.entrega_id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {entrega.entrega_id}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      Pedido: {pedidoId}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {entrega.evidencias?.geolocalizacion_real 
                        ? `${entrega.evidencias.geolocalizacion_real.lat}, ${entrega.evidencias.geolocalizacion_real.lng}`
                        : '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          entrega.estatus_final === 'entregado_completo'
                            ? 'bg-green-100 text-green-800'
                            : entrega.estatus_final === 'entregado_parcial'
                            ? 'bg-blue-100 text-blue-800'
                            : entrega.estatus_final === 'incidente'
                            ? 'bg-red-100 text-red-800'
                            : 'bg-yellow-100 text-yellow-800'
                        }`}
                      >
                        {entrega.estatus_final}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {entrega.fecha_hora_entrega || '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button
                        onClick={() => setSelectedEntrega(entrega)}
                        className="text-blue-600 hover:text-blue-900"
                      >
                        Ver Detalles
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}

      {selectedEntrega && (
        <EntregaModal
          entrega={selectedEntrega}
          onClose={() => setSelectedEntrega(null)}
        />
      )}
    </div>
  )
}

function EntregaModal({ entrega, onClose }) {
  const evidencias = entrega.evidencias || {}
  const fotos = []
  
  if (evidencias.foto_fachada_url) {
    // Si es URL, usar directamente; si es base64, procesar
    if (evidencias.foto_fachada_url.startsWith('data:') || evidencias.foto_fachada_url.startsWith('http')) {
      fotos.push(evidencias.foto_fachada_url)
    } else {
      fotos.push(`data:image/jpeg;base64,${evidencias.foto_fachada_url}`)
    }
  }
  
  if (evidencias.foto_mercancia_url) {
    if (evidencias.foto_mercancia_url.startsWith('data:') || evidencias.foto_mercancia_url.startsWith('http')) {
      fotos.push(evidencias.foto_mercancia_url)
    } else {
      fotos.push(`data:image/jpeg;base64,${evidencias.foto_mercancia_url}`)
    }
  }

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 shadow-lg rounded-md bg-white max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-bold">Detalles de Entrega {entrega.entrega_id}</h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            ✕
          </button>
        </div>

        <div className="space-y-4">
          <div>
            <strong>Pedido ID:</strong> {entrega.pedido_id}
          </div>
          <div>
            <strong>Planeación ID:</strong> {entrega.planeacion_id}
          </div>
          <div>
            <strong>Estatus:</strong> {entrega.estatus_final}
          </div>
          <div>
            <strong>Fecha/Hora Entrega:</strong> {entrega.fecha_hora_entrega || '-'}
          </div>
          
          {entrega.detalles_recibidos && entrega.detalles_recibidos.length > 0 && (
            <div>
              <strong>Detalles Recibidos:</strong>
              <ul className="list-disc list-inside mt-2">
                {entrega.detalles_recibidos.map((detalle, idx) => (
                  <li key={idx}>
                    SKU: {detalle.sku} - Cantidad: {detalle.cantidad_recibida} 
                    {detalle.novedad && ` (${detalle.novedad})`}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {evidencias.geolocalizacion_real && (
            <div>
              <strong>Geolocalización Real:</strong> 
              Lat: {evidencias.geolocalizacion_real.lat}, Lng: {evidencias.geolocalizacion_real.lng}
            </div>
          )}

          {entrega.incidente_reportado && (
            <div>
              <strong>Incidencia Reportada:</strong> {entrega.incidente_reportado}
            </div>
          )}

          {fotos.length > 0 && (
            <div>
              <strong>Fotos de Evidencia:</strong>
              <div className="grid grid-cols-2 gap-4 mt-2">
                {fotos.map((foto, index) => (
                  <img
                    key={index}
                    src={foto}
                    alt={`Evidencia ${index + 1}`}
                    className="w-full h-auto rounded"
                  />
                ))}
              </div>
            </div>
          )}

          {evidencias.firma_base64 && (
            <div>
              <strong>Firma del Cliente:</strong>
              <div className="mt-2">
                <img
                  src={evidencias.firma_base64.startsWith('data:') 
                    ? evidencias.firma_base64 
                    : `data:image/png;base64,${evidencias.firma_base64}`}
                  alt="Firma"
                  className="border border-gray-300 rounded max-w-md"
                />
              </div>
            </div>
          )}
        </div>

        <div className="mt-6">
          <button
            onClick={onClose}
            className="bg-gray-500 text-white px-4 py-2 rounded hover:bg-gray-600"
          >
            Cerrar
          </button>
        </div>
      </div>
    </div>
  )
}
