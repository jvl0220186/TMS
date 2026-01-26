import { useState, useRef } from 'react'
import apiServiceV2 from '../services/apiServiceV2'

export default function CargaPedidosScreen() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const selectedFile = e.dataTransfer.files[0]
      validateAndSetFile(selectedFile)
    }
  }

  const validateAndSetFile = (selectedFile) => {
    if (!selectedFile.name.match(/\.(xlsx|xls)$/i)) {
      setMessage('Error: El archivo debe ser un Excel (.xlsx o .xls)')
      setFile(null)
      return
    }
    setFile(selectedFile)
    setMessage('')
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0])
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
      const result = await apiServiceV2.uploadOrdersExcel(file)
      setMessage(`✅ Pedidos cargados exitosamente: ${result.resultados.orders_created} pedidos, ${result.resultados.items_created} items.`)
      setFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    } catch (error) {
      setMessage(`❌ Error: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Carga de Pedidos</h1>
        <p className="text-gray-600 mt-1">Importa pedidos desde tu sistema WMS mediante archivo Excel</p>
      </div>

      {/* Main Card */}
      <div className="bg-white rounded-xl shadow-lg p-8 border border-gray-100">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Drag & Drop Zone */}
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-xl p-12 text-center transition-all duration-200 ${
              dragActive
                ? 'border-blue-500 bg-blue-50'
                : file
                ? 'border-green-500 bg-green-50'
                : 'border-gray-300 bg-gray-50 hover:border-gray-400 hover:bg-gray-100'
            }`}
          >
            {file ? (
              <div className="space-y-4">
                <div className="text-5xl">📄</div>
                <div>
                  <div className="font-semibold text-gray-900 text-lg">{file.name}</div>
                  <div className="text-sm text-gray-500 mt-1">
                    {formatFileSize(file.size)}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setFile(null)
                    if (fileInputRef.current) {
                      fileInputRef.current.value = ''
                    }
                  }}
                  className="text-sm text-red-600 hover:text-red-700 font-medium"
                >
                  Cambiar archivo
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="text-6xl">📤</div>
                <div>
                  <div className="font-semibold text-gray-900 text-lg mb-2">
                    Arrastra tu archivo Excel aquí
                  </div>
                  <div className="text-sm text-gray-500 mb-4">o</div>
                  <label className="inline-block">
                    <span className="px-6 py-3 bg-blue-600 text-white rounded-lg font-medium cursor-pointer hover:bg-blue-700 transition-colors shadow-sm">
                      Seleccionar archivo
                    </span>
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".xlsx,.xls"
                      onChange={handleFileChange}
                      className="hidden"
                    />
                  </label>
                </div>
              </div>
            )}
          </div>

          {/* Instructions */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="font-semibold text-blue-900 mb-3 flex items-center">
              <span className="mr-2">ℹ️</span>
              Instrucciones
            </h3>
            <div className="space-y-2 text-sm text-blue-800">
              <p><strong>Formato requerido:</strong> El archivo Excel debe contener una hoja llamada <code className="bg-blue-100 px-1 rounded">PEDIDOS</code></p>
              <p><strong>Columnas requeridas:</strong></p>
              <ul className="list-disc list-inside ml-4 space-y-1">
                <li><code className="bg-blue-100 px-1 rounded">pedido_id</code> - ID único (ej: ORD-001)</li>
                <li><code className="bg-blue-100 px-1 rounded">cliente</code> - Nombre del cliente</li>
                <li><code className="bg-blue-100 px-1 rounded">direccion_texto</code> - Dirección completa</li>
              </ul>
              <p className="mt-3 text-blue-700">
                <strong>Nota:</strong> Las coordenadas se obtendrán automáticamente desde las direcciones.
              </p>
            </div>
          </div>

          {/* Message */}
          {message && (
            <div className={`p-4 rounded-lg border ${
              message.includes('Error') || message.includes('❌')
                ? 'bg-red-50 border-red-200 text-red-800'
                : 'bg-green-50 border-green-200 text-green-800'
            }`}>
              <div className="flex items-center">
                <span className="mr-2 text-xl">{message.includes('Error') || message.includes('❌') ? '❌' : '✅'}</span>
                <span>{message}</span>
              </div>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={!file || loading}
            className="w-full py-4 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-lg font-semibold text-lg hover:from-blue-700 hover:to-blue-800 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-[1.02] disabled:transform-none"
          >
            {loading ? (
              <span className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Procesando...
              </span>
            ) : (
              '📤 Cargar Pedidos'
            )}
          </button>
        </form>
      </div>
    </div>
  )
}
