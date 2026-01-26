import { BrowserRouter as Router, Route, Switch, Redirect } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import LoginScreen from './screens/LoginScreen'
import Dashboard from './screens/Dashboard'
import CargaPlaneacionScreen from './screens/CargaPlaneacionScreen'
import MonitorRepartosScreen from './screens/MonitorRepartosScreen'
import CargaAlmacenScreen from './screens/CargaAlmacenScreen'
import HistorialScreen from './screens/HistorialScreen'
import Layout from './components/Layout'

function PrivateRoute({ children, ...rest }) {
  const { isAuthenticated } = useAuth()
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
      <Route path="/login" component={LoginScreen} />
      <PrivateRoute path="/">
        <Layout>
          <Switch>
            <Route exact path="/" component={Dashboard} />
            <Route path="/carga-planeacion" component={CargaPlaneacionScreen} />
            <Route path="/monitor-repartos" component={MonitorRepartosScreen} />
            <Route path="/carga-almacen" component={CargaAlmacenScreen} />
            <Route path="/historial" component={HistorialScreen} />
          </Switch>
        </Layout>
      </PrivateRoute>
    </Switch>
  )
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProvider>
  )
}

export default App
