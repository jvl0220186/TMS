import { useState } from 'react'
import apiService from '../services/apiService'

export default function CargaPlaneacionScreen() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setMessage('')
      setPreview(null)
      
      // Validar que sea un archivo Excel
      if (!selectedFile.name.match(/\.(xlsx|xls)$/i)) {
        setMessage('Error: El archivo debe ser un Excel (.xlsx o .xls)')
        return
      }
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) {
      setMessage('Por favor, seleccione un archivo Excel')
      return
    }

    setLoading(true)
    setMessage('')

    try {
      const result = await apiService.cargarExcel(file)
      setMessage(`Pedidos cargados exitosamente: ${result.resultados.pedidos_creados} pedidos. Se generaron ${result.resultados.planeaciones_creadas} planeaciones automáticamente.`)
      setPreview(result.preview || null)
      setFile(null)
      document.getElementById('file-input').value = ''
    } catch (error) {
      setMessage(`Error: ${error.message}`)
      setPreview(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="px-4 py-6">
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Carga de Planeación</h1>

      <div className="bg-white shadow rounded-lg p-6">
        <form onSubmit={handleSubmit}>
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Seleccionar archivo Excel (.xlsx)
            </label>
            <input
              id="file-input"
              type="file"
              accept=".xlsx,.xls"
              onChange={handleFileChange}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
            <p className="mt-2 text-xs text-gray-500">
              El archivo Excel solo debe contener la hoja: <strong>PEDIDOS</strong>
            </p>
            <p className="mt-1 text-xs font-semibold text-gray-700">
              Columnas requeridas (solo estas 3):
            </p>
            <ul className="mt-1 text-xs text-gray-600 list-disc list-inside ml-2">
              <li><strong>pedido_id</strong> - ID único del pedido (ej: ORD-001)</li>
              <li><strong>cliente</strong> - Nombre del cliente</li>
              <li><strong>direccion_texto</strong> - Dirección completa</li>
            </ul>
            <p className="mt-2 text-xs text-blue-600 font-semibold">
              ✓ Las coordenadas se obtendrán automáticamente desde las direcciones
            </p>
            <p className="mt-1 text-xs text-blue-600">
              ✓ Las planeaciones y rutas se generarán automáticamente
            </p>
          </div>

          {message && (
            <div className={`mb-4 p-4 rounded ${
              message.includes('Error') 
                ? 'bg-red-100 text-red-700' 
                : 'bg-green-100 text-green-700'
            }`}>
              {message}
            </div>
          )}

          {preview && (
            <div className="mb-4">
              <h3 className="text-lg font-semibold mb-2">Vista Previa:</h3>
              <div className="bg-gray-50 p-4 rounded border max-h-96 overflow-auto">
                <pre className="text-xs">{JSON.stringify(preview, null, 2)}</pre>
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={!file || loading}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Cargando...' : 'Cargar Layout'}
          </button>
        </form>
      </div>
    </div>
  )
}
