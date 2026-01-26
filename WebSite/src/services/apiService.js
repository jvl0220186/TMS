const API_BASE_URL = '/api'

class ApiService {
  constructor() {
    this.token = null
  }

  setToken(token) {
    this.token = token
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`
    const config = {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...(this.token && { Authorization: `Bearer ${this.token}` }),
        ...options.headers,
      },
    }

    if (options.body && typeof options.body === 'object') {
      config.body = JSON.stringify(options.body)
    }

    const response = await fetch(url, config)
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Error desconocido' }))
      throw new Error(error.detail || `Error ${response.status}`)
    }

    return response.json()
  }

  // Auth
  async login(usuario, password) {
    return this.request('/auth/login', {
      method: 'POST',
      body: { usuario, password },
    })
  }

  async validateToken() {
    return this.request('/auth/validate')
  }

  // Planeación
  async cargarLayout(layout) {
    return this.request('/planeacion/cargar-layout', {
      method: 'POST',
      body: layout,
    })
  }

  async cargarExcel(file) {
    const formData = new FormData()
    formData.append('file', file)

    const url = `${API_BASE_URL}/planeacion/cargar-excel`
    const config = {
      method: 'POST',
      headers: {
        ...(this.token && { Authorization: `Bearer ${this.token}` }),
      },
      body: formData,
    }

    const response = await fetch(url, config)
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Error desconocido' }))
      throw new Error(error.detail || `Error ${response.status}`)
    }

    return response.json()
  }

  // Planeación
  async obtenerPlaneaciones(choferId, estadoViaje) {
    const params = new URLSearchParams()
    if (choferId) params.append('chofer_id', choferId)
    if (estadoViaje) params.append('estado_viaje', estadoViaje)
    return this.request(`/planeacion?${params.toString()}`)
  }

  async obtenerPlaneacion(planeacionId) {
    return this.request(`/planeacion/${planeacionId}`)
  }

  // Pedidos
  async obtenerPedidos(cliente, pedidoId) {
    const params = new URLSearchParams()
    if (cliente) params.append('cliente', cliente)
    if (pedidoId) params.append('pedido_id', pedidoId)
    return this.request(`/pedidos?${params.toString()}`)
  }

  async obtenerPedido(pedidoId) {
    return this.request(`/pedidos/${pedidoId}`)
  }

  // Entregas y Evidencias
  async obtenerEntregas(pedidoId, planeacionId, estatusFinal) {
    const params = new URLSearchParams()
    if (pedidoId) params.append('pedido_id', pedidoId)
    if (planeacionId) params.append('planeacion_id', planeacionId)
    if (estatusFinal) params.append('estatus_final', estatusFinal)
    return this.request(`/entregas?${params.toString()}`)
  }

  async obtenerEntrega(entregaId) {
    return this.request(`/entregas/${entregaId}`)
  }

  async crearEntrega(entregaData) {
    return this.request('/entregas', {
      method: 'POST',
      body: entregaData,
    })
  }

  // Config
  async obtenerConfig() {
    return this.request('/config')
  }

  async actualizarConfig(configData) {
    return this.request('/config', {
      method: 'PUT',
      body: configData,
    })
  }

  async obtenerDashboard() {
    return this.request('/reportes/dashboard')
  }
}

export default new ApiService()
