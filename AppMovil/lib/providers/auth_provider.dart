import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/api_service.dart';

class AuthProvider with ChangeNotifier {
  String? _token;
  Map<String, dynamic>? _usuario;
  bool _isLoading = false;

  String? get token => _token;
  Map<String, dynamic>? get usuario => _usuario;
  bool get isAuthenticated => _token != null;
  bool get isLoading => _isLoading;

  AuthProvider() {
    _loadToken();
  }

  Future<void> _loadToken() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('token');
    final usuarioJson = prefs.getString('usuario');
    if (usuarioJson != null) {
      _usuario = jsonDecode(usuarioJson);
    }
    if (_token != null) {
      ApiService.setToken(_token!);
    }
    notifyListeners();
  }

  Future<bool> login(String username, String password) async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await ApiService.login(username, password);
      if (response['token'] != null) {
        _token = response['token'];
        _usuario = response['usuario'];
        
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('token', _token!);
        await prefs.setString('usuario', jsonEncode(_usuario));
        
        ApiService.setToken(_token!);
        
        _isLoading = false;
        notifyListeners();
        return true;
      }
    } catch (e) {
      debugPrint('Error en login: $e');
    }

    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<void> logout() async {
    _token = null;
    _usuario = null;
    
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
    await prefs.remove('usuario');
    
    ApiService.setToken(null);
    notifyListeners();
  }
}
