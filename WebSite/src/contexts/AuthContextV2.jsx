import { createContext, useContext, useState, useEffect } from 'react'
import apiServiceV2 from '../services/apiServiceV2'

const AuthContext = createContext()

export function AuthProviderV2({ children }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token) {
      apiServiceV2.setToken(token)
      // Validar token intentando obtener datos del usuario
      validateToken()
    } else {
      setLoading(false)
    }
  }, [])

  const validateToken = async () => {
    try {
      // Intentar obtener dashboard o cualquier endpoint protegido
      const data = await apiServiceV2.getDashboard()
      setIsAuthenticated(true)
      // Obtener usuario desde localStorage
      const userData = localStorage.getItem('user')
      if (userData) {
        setUser(JSON.parse(userData))
      }
    } catch (error) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      apiServiceV2.setToken(null)
      setIsAuthenticated(false)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  const login = async (username, password) => {
    try {
      const data = await apiServiceV2.login(username, password)
      localStorage.setItem('token', data.token)
      localStorage.setItem('user', JSON.stringify(data.user))
      apiServiceV2.setToken(data.token)
      setUser(data.user)
      setIsAuthenticated(true)
      return { success: true }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }

  const logout = async () => {
    try {
      await apiServiceV2.logout()
    } catch (error) {
      console.error('Error en logout:', error)
    } finally {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      apiServiceV2.setToken(null)
      setUser(null)
      setIsAuthenticated(false)
    }
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuthV2() {
  return useContext(AuthContext)
}
