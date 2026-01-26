const API_BASE_URL = '/api/v2'

class ApiServiceV2 {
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
  async login(username, password) {
    const result = await this.request('/auth/login', {
      method: 'POST',
      body: { username, password },
    })
    if (result.token) {
      this.setToken(result.token)
    }
    return result
  }

  async logout() {
    await this.request('/auth/logout', { method: 'POST' })
    this.setToken(null)
  }

  // Orders (Pedidos WMS)
  async uploadOrdersExcel(file) {
    const formData = new FormData()
    formData.append('file', file)

    const url = `${API_BASE_URL}/orders/upload-excel`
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

  async getOrders(status = null) {
    const params = new URLSearchParams()
    if (status) params.append('status', status)
    return this.request(`/orders?${params.toString()}`)
  }

  // Load Orders (Órdenes de Carga)
  async createLoadOrder(vehicleId, driverId, orderIds, datePlanned = null) {
    return this.request('/load-orders', {
      method: 'POST',
      body: {
        vehicle_id: vehicleId,
        driver_id: driverId,
        order_ids: orderIds,
        date_planned: datePlanned,
      },
    })
  }

  async getLoadOrders() {
    return this.request('/load-orders')
  }

  async getLoadOrderDetail(loadOrderId) {
    return this.request(`/load-orders/${loadOrderId}/detail`)
  }

  async confirmLoad(loadOrderId) {
    return this.request(`/load-orders/${loadOrderId}/confirm-load`, {
      method: 'POST',
    })
  }

  async startRoute(loadOrderId) {
    return this.request(`/load-orders/${loadOrderId}/start-route`, {
      method: 'POST',
    })
  }

  async finishRoute(loadOrderId) {
    return this.request(`/load-orders/${loadOrderId}/finish-route`, {
      method: 'POST',
    })
  }

  // Vehicles
  async getVehicles() {
    return this.request('/vehicles')
  }

  // Drivers (Choferes)
  async getDrivers() {
    const users = await this.request('/users')
    return users.filter(u => u.role === 'Chofer')
  }

  // Dashboard
  async getDashboard() {
    return this.request('/dashboard')
  }
}

export default new ApiServiceV2()
