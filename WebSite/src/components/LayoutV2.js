import { Link, useLocation } from 'react-router-dom'
import { useAuthV2 } from '../contexts/AuthContextV2'

export default function LayoutV2({ children }) {
  const { user, logout } = useAuthV2()
  const location = useLocation()

  const navigation = [
    { 
      name: 'Dashboard', 
      path: '/', 
      icon: '📊',
      description: 'Vista general del sistema'
    },
    { 
      name: 'Carga de Pedidos', 
      path: '/carga-pedidos',
      icon: '📤',
      description: 'Importar pedidos desde Excel'
    },
    { 
      name: 'Agrupación', 
      path: '/agrupacion',
      icon: '📦',
      description: 'Crear órdenes de carga'
    },
    { 
      name: 'Monitor de Rutas', 
      path: '/monitor-rutas',
      icon: '🚚',
      description: 'Seguimiento en tiempo real'
    },
    { 
      name: 'Historial', 
      path: '/historial',
      icon: '📋',
      description: 'Registro de entregas'
    },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Navbar Superior */}
      <nav className="bg-white shadow-lg border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <div className="flex-shrink-0 flex items-center">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-blue-600 rounded-lg flex items-center justify-center text-white font-bold text-lg">
                    TMS
                  </div>
                  <div>
                    <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-blue-800 bg-clip-text text-transparent">
                      Sistema de Gestión
                    </h1>
                    <p className="text-xs text-gray-500">Transportation Management</p>
                  </div>
                </div>
              </div>
            </div>
            
            {/* User Menu */}
            <div className="flex items-center space-x-4">
              <div className="hidden sm:flex items-center space-x-3 px-4 py-2 bg-gray-50 rounded-lg">
                <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white text-sm font-semibold">
                  {user?.full_name?.charAt(0) || 'U'}
                </div>
                <div className="text-sm">
                  <div className="font-medium text-gray-900">{user?.full_name}</div>
                  <div className="text-xs text-gray-500">{user?.role}</div>
                </div>
              </div>
              <button
                onClick={logout}
                className="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg text-sm font-medium transition-colors duration-200 shadow-sm hover:shadow"
              >
                Salir
              </button>
            </div>
          </div>
        </div>
      </nav>

      <div className="flex">
        {/* Sidebar */}
        <aside className="w-64 bg-white shadow-lg min-h-screen border-r border-gray-200">
          <nav className="p-4 space-y-2">
            {navigation.map((item) => {
              const isActive = location.pathname === item.path
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                    isActive
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white shadow-md'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  <span className="text-xl">{item.icon}</span>
                  <div className="flex-1">
                    <div className="font-medium">{item.name}</div>
                    <div className={`text-xs ${isActive ? 'text-blue-100' : 'text-gray-500'}`}>
                      {item.description}
                    </div>
                  </div>
                </Link>
              )
            })}
          </nav>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-6">
          {children}
        </main>
      </div>
    </div>
  )
}
