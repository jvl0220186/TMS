import 'dart:convert';
import 'package:flutter/foundation.dart';
import '../services/api_service.dart';

class RutaProvider with ChangeNotifier {
  List<dynamic> _loadOrders = [];
  Map<String, dynamic>? _loadOrderActual;
  List<dynamic> _routeStops = [];
  Map<String, dynamic>? _optimizedRoute;
  bool _isLoading = false;

  List<dynamic> get loadOrders => _loadOrders;
  Map<String, dynamic>? get loadOrderActual => _loadOrderActual;
  List<dynamic> get routeStops => _routeStops;
  Map<String, dynamic>? get optimizedRoute => _optimizedRoute;
  bool get isLoading => _isLoading;

  Future<void> cargarLoadOrders() async {
    _isLoading = true;
    notifyListeners();

    try {
      _loadOrders = await ApiService.obtenerLoadOrders();
    } catch (e) {
      debugPrint('Error cargando load orders: $e');
      _loadOrders = [];
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<void> cargarLoadOrderDetail(String loadOrderId) async {
    _isLoading = true;
    notifyListeners();

    try {
      final data = await ApiService.obtenerLoadOrderDetail(loadOrderId);
      // Asegurar que el campo 'id' esté presente
      if (data['id'] == null && data['load_order_id'] != null) {
        data['id'] = data['load_order_id'];
      }
      _loadOrderActual = data;
      debugPrint('LoadOrder cargado: $_loadOrderActual');
    } catch (e) {
      debugPrint('Error cargando detalle: $e');
    }

    _isLoading = false;
    notifyListeners();
  }

  Future<bool> confirmarCarga(String loadOrderId) async {
    try {
      await ApiService.confirmarCarga(loadOrderId);
      await cargarLoadOrderDetail(loadOrderId);
      return true;
    } catch (e) {
      debugPrint('Error confirmando carga: $e');
      return false;
    }
  }

  Future<bool> iniciarRuta(String loadOrderId) async {
    try {
      debugPrint('Iniciando ruta para loadOrderId: $loadOrderId');
      _optimizedRoute = await ApiService.iniciarRuta(loadOrderId);
      debugPrint('Ruta iniciada exitosamente: $_optimizedRoute');
      
      // Esperar un momento para que los route stops se guarden en el archivo JSON
      await Future.delayed(const Duration(milliseconds: 1000));
      
      // Intentar obtener route stops con reintentos
      int intentos = 0;
      while (intentos < 3) {
        try {
          _routeStops = await ApiService.obtenerRouteStops(loadOrderId);
          debugPrint('Route stops obtenidos: ${_routeStops.length}');
          break;
        } catch (e) {
          intentos++;
          debugPrint('Intento $intentos: Error obteniendo route stops: $e');
          if (intentos < 3) {
            await Future.delayed(const Duration(milliseconds: 500));
          } else {
            // Si después de 3 intentos no funciona, usar lista vacía
            _routeStops = [];
            debugPrint('No se pudieron obtener route stops, usando lista vacía');
          }
        }
      }
      notifyListeners();
      return true;
    } catch (e) {
      debugPrint('Error iniciando ruta: $e');
      debugPrint('Tipo de error: ${e.runtimeType}');
      debugPrint('Stack trace: ${StackTrace.current}');
      return false;
    }
  }

  Future<bool> registrarLlegada(String routeStopId, double? lat, double? lng) async {
    try {
      await ApiService.registrarCheckpoint(routeStopId, 'Llegada', lat, lng);
      if (_loadOrderActual != null) {
        final loadOrderId = _loadOrderActual!['id']?.toString();
        if (loadOrderId != null) {
          await cargarRouteStops(loadOrderId);
        }
      }
      return true;
    } catch (e) {
      debugPrint('Error registrando llegada: $e');
      return false;
    }
  }

  Future<bool> registrarEntrega(
    String orderId,
    List<String> fotosBase64,
    String firmaBase64,
    bool isSuccess,
    String? reasonCode,
    String? notes,
  ) async {
    try {
      await ApiService.registrarEntrega(
        orderId,
        fotosBase64,
        firmaBase64,
        isSuccess,
        reasonCode,
        notes,
      );
      // Esperar un momento para que el servidor procese el checkpoint
      await Future.delayed(const Duration(milliseconds: 800));
      
      if (_loadOrderActual != null) {
        final loadOrderId = _loadOrderActual!['id']?.toString() ?? 
                           _loadOrderActual!['load_order_id']?.toString();
        if (loadOrderId != null) {
          // Recargar route stops con reintentos para asegurar que se obtengan los datos actualizados
          int intentos = 0;
          while (intentos < 3) {
            try {
              await cargarRouteStops(loadOrderId);
              debugPrint('Route stops recargados después de entrega');
              break;
            } catch (e) {
              intentos++;
              debugPrint('Intento $intentos: Error recargando route stops: $e');
              if (intentos < 3) {
                await Future.delayed(const Duration(milliseconds: 500));
              }
            }
          }
        }
      }
      return true;
    } catch (e) {
      debugPrint('Error registrando entrega: $e');
      return false;
    }
  }

  Future<void> cargarRouteStops(String loadOrderId) async {
    try {
      _routeStops = await ApiService.obtenerRouteStops(loadOrderId);
      notifyListeners();
    } catch (e) {
      debugPrint('Error cargando route stops: $e');
    }
  }

  Future<bool> finalizarRuta(String loadOrderId) async {
    try {
      await ApiService.finalizarRuta(loadOrderId);
      await cargarLoadOrders();
      return true;
    } catch (e) {
      debugPrint('Error finalizando ruta: $e');
      return false;
    }
  }
}
