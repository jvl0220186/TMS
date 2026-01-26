import { BrowserRouter as Router, Route, Switch, Redirect } from 'react-router-dom'
import { AuthProviderV2, useAuthV2 } from './contexts/AuthContextV2'
import LoginScreenV2 from './screens/LoginScreenV2'
import DashboardV2 from './screens/DashboardV2'
import CargaPedidosScreen from './screens/CargaPedidosScreen'
import AgrupacionScreen from './screens/AgrupacionScreen'
import MonitorRutasScreen from './screens/MonitorRutasScreen'
import HistorialScreenV2 from './screens/HistorialScreenV2'
import LayoutV2 from './components/LayoutV2'

function PrivateRoute({ children, ...rest }) {
  const { isAuthenticated } = useAuthV2()
  return (
    <Route
      {...rest}
      render={({ location }) =>
        isAuthenticated ? (
          children
        ) : (
          <Redirect
            to={{
              pathname: "/login",
              state: { from: location }
            }}
          />
        )
      }
    />
  )
}

function AppRoutes() {
  return (
    <Switch>
      <Route path="/login" component={LoginScreenV2} />
      <PrivateRoute path="/">
        <LayoutV2>
          <Switch>
            <Route exact path="/" component={DashboardV2} />
            <Route path="/carga-pedidos" component={CargaPedidosScreen} />
            <Route path="/agrupacion" component={AgrupacionScreen} />
            <Route path="/monitor-rutas" component={MonitorRutasScreen} />
            <Route path="/historial" component={HistorialScreenV2} />
            <Redirect to="/" />
          </Switch>
        </LayoutV2>
      </PrivateRoute>
    </Switch>
  )
}

function App() {
  return (
    <AuthProviderV2>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProviderV2>
  )
}

export default App
