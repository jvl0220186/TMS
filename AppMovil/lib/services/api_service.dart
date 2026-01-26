import 'dart:convert';
import 'dart:io';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

class ApiService {
  // Detectar la URL base según la plataforma
  static String get baseUrl {
    if (kIsWeb) {
      // Para web (Chrome, etc.) usar localhost
      return 'http://localhost:8001/api/v2';
    } else if (Platform.isAndroid) {
      // Para Android emulator usar 10.0.2.2
      // Para dispositivo físico, cambiar a la IP de tu máquina
      return 'http://10.0.2.2:8001/api/v2';
    } else if (Platform.isIOS) {
      // Para iOS simulator usar localhost
      return 'http://localhost:8001/api/v2';
    } else {
      // Por defecto
      return 'http://localhost:8001/api/v2';
    }
  }

  static String? _token;

  static void setToken(String? token) {
    _token = token;
  }

  static Map<String, String> get _headers => {
        'Content-Type': 'application/json',
        if (_token != null) 'Authorization': 'Bearer $_token',
      };

  // Auth v2
  static Future<Map<String, dynamic>> login(String username, String password) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/auth/login'),
        headers: _headers,
        body: jsonEncode({'username': username, 'password': password}),
      ).timeout(
        const Duration(seconds: 10),
        onTimeout: () {
          throw Exception('Tiempo de espera agotado. Verifica que la API esté corriendo en $baseUrl');
        },
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        return {
          'token': data['token'],
          'usuario': data['user'],
        };
      } else {
        final error = jsonDecode(response.body);
        throw Exception(error['detail'] ?? 'Error en login: ${response.statusCode}');
      }
    } catch (e) {
      if (e.toString().contains('Failed host lookup') || 
          e.toString().contains('Connection refused') ||
          e.toString().contains('ERR_CONNECTION')) {
        throw Exception(
          'No se puede conectar a la API.\n'
          'URL: $baseUrl\n'
          'Verifica que:\n'
          '1. La API esté corriendo (python -m uvicorn main_v2:app --reload --port 8001)\n'
          '2. Si estás en web, usa localhost:8001\n'
          '3. Si estás en Android físico, cambia la IP en api_service.dart'
        );
      }
      rethrow;
    }
  }

  // Obtener load orders del chofer actual
  static Future<List<dynamic>> obtenerLoadOrders() async {
    final response = await http.get(
      Uri.parse('$baseUrl/load-orders'),
      headers: _headers,
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Error obteniendo load orders: ${response.statusCode}');
    }
  }

  // Obtener detalle de load order con items
  static Future<Map<String, dynamic>> obtenerLoadOrderDetail(String loadOrderId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/load-orders/$loadOrderId/detail'),
      headers: _headers,
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Error obteniendo detalle: ${response.statusCode}');
    }
  }

  // Confirmar carga
  static Future<void> confirmarCarga(String loadOrderId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/load-orders/$loadOrderId/confirm-load'),
      headers: _headers,
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode != 200) {
      throw Exception('Error confirmando carga: ${response.statusCode}');
    }
  }

  // Iniciar ruta (optimización)
  static Future<Map<String, dynamic>> iniciarRuta(String loadOrderId) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/load-orders/$loadOrderId/start-route'),
        headers: _headers,
      ).timeout(
        const Duration(seconds: 30),
        onTimeout: () {
          throw Exception('Tiempo de espera agotado al iniciar ruta');
        },
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        final errorBody = response.body;
        String errorDetail = 'Error iniciando ruta: ${response.statusCode}';
        try {
          final errorJson = jsonDecode(errorBody);
          errorDetail = errorJson['detail'] ?? errorDetail;
        } catch (e) {
          errorDetail = '$errorDetail - $errorBody';
        }
        throw Exception(errorDetail);
      }
    } catch (e) {
      if (e.toString().contains('Failed host lookup') || 
          e.toString().contains('Connection refused') ||
          e.toString().contains('ERR_CONNECTION') ||
          e.toString().contains('Failed to fetch')) {
        throw Exception(
          'No se puede conectar a la API.\n'
          'URL: $baseUrl/load-orders/$loadOrderId/start-route\n'
          'Verifica que:\n'
          '1. La API esté corriendo (python -m uvicorn main_v2:app --reload --port 8001)\n'
          '2. Si estás en web, usa localhost:8001\n'
          '3. Si estás en Android físico, cambia la IP en api_service.dart'
        );
      }
      rethrow;
    }
  }

  // Obtener route stops de una load order
  static Future<List<dynamic>> obtenerRouteStops(String loadOrderId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/load-orders/$loadOrderId/route-stops'),
      headers: _headers,
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      // Asegurar que siempre retorne una lista
      return data is List ? data : [];
    } else {
      final errorBody = response.body;
      throw Exception('Error obteniendo route stops: ${response.statusCode} - $errorBody');
    }
  }

  // Registrar checkpoint (Llegada)
  static Future<void> registrarCheckpoint(
    String routeStopId,
    String eventType,
    double? lat,
    double? lng,
  ) async {
    // Convertir routeStopId a int si es string
    int? routeStopIdInt;
    try {
      routeStopIdInt = int.parse(routeStopId);
    } catch (e) {
      throw Exception('route_stop_id debe ser un número: $routeStopId');
    }
    
    final response = await http.post(
      Uri.parse('$baseUrl/checkpoints'),
      headers: _headers,
      body: jsonEncode({
        'route_stop_id': routeStopIdInt,
        'event_type': eventType,
        'gps_lat': lat,
        'gps_lng': lng,
      }),
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode != 200 && response.statusCode != 201) {
      final errorBody = response.body;
      throw Exception('Error registrando checkpoint: ${response.statusCode} - $errorBody');
    }
  }

  // Registrar entrega con evidencia
  static Future<void> registrarEntrega(
    String orderId,
    List<String> fotosBase64,
    String firmaBase64,
    bool isSuccess,
    String? reasonCode,
    String? notes,
  ) async {
    final response = await http.post(
      Uri.parse('$baseUrl/delivery-evidence'),
      headers: _headers,
      body: jsonEncode({
        'order_id': orderId,
        'is_success': isSuccess,
        'reason_code': reasonCode,
        'signature_path': firmaBase64, // En producción sería una URL
        'photo_1_path': fotosBase64.isNotEmpty ? fotosBase64[0] : null,
        'photo_2_path': fotosBase64.length > 1 ? fotosBase64[1] : null,
        'notes': notes,
      }),
    ).timeout(const Duration(seconds: 30));

    if (response.statusCode != 200 && response.statusCode != 201) {
      throw Exception('Error registrando entrega: ${response.statusCode}');
    }
  }

  // Finalizar ruta
  static Future<void> finalizarRuta(String loadOrderId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/load-orders/$loadOrderId/finish-route'),
      headers: _headers,
    ).timeout(const Duration(seconds: 10));

    if (response.statusCode != 200) {
      throw Exception('Error finalizando ruta: ${response.statusCode}');
    }
  }
}
