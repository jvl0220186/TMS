import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import '../providers/ruta_provider.dart';
import 'proceso_entrega_screen.dart';
import 'package:geolocator/geolocator.dart';

class MapaRutaScreen extends StatefulWidget {
  const MapaRutaScreen({super.key});

  @override
  State<MapaRutaScreen> createState() => _MapaRutaScreenState();
}

class _MapaRutaScreenState extends State<MapaRutaScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final rutaProvider = Provider.of<RutaProvider>(context, listen: false);
      if (rutaProvider.loadOrderActual == null && rutaProvider.loadOrders.isNotEmpty) {
        final firstOrder = rutaProvider.loadOrders.first;
        final loadOrderId = firstOrder['id']?.toString() ?? 
                           firstOrder['load_order_id']?.toString();
        if (loadOrderId != null) {
          rutaProvider.cargarLoadOrderDetail(loadOrderId);
        }
      }
    });
  }

  Future<void> _abrirMapaExterno(String address, double? lat, double? lng) async {
    String url;
    if (lat != null && lng != null && lat != 0 && lng != 0) {
      url = 'https://www.google.com/maps/search/?api=1&query=$lat,$lng';
    } else {
      url = 'https://www.google.com/maps/search/?api=1&query=${Uri.encodeComponent(address)}';
    }

    final uri = Uri.parse(url);
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    }
  }

  Future<Position?> _obtenerUbicacion() async {
    bool serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) {
      return null;
    }

    LocationPermission permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied) {
        return null;
      }
    }

    if (permission == LocationPermission.deniedForever) {
      return null;
    }

    return await Geolocator.getCurrentPosition();
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<RutaProvider>(
      builder: (context, rutaProvider, _) {
        if (rutaProvider.isLoading && rutaProvider.loadOrderActual == null) {
          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        }

        if (rutaProvider.loadOrderActual == null) {
          return Scaffold(
            appBar: AppBar(
              title: const Text('Ruta'),
            ),
            body: const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.route, size: 64, color: Colors.grey),
                  SizedBox(height: 16),
                  Text(
                    'Selecciona una orden de carga',
                    style: TextStyle(fontSize: 18, color: Colors.grey),
                  ),
                ],
              ),
            ),
          );
        }

        final loadOrder = rutaProvider.loadOrderActual!;
        final orderIds = loadOrder['order_ids'] as List<dynamic>? ?? [];
        final itemsToLoad = loadOrder['items_to_load'] as List<dynamic>? ?? [];
        final status = loadOrder['status'] ?? 'Pendiente_Carga';

        // Si no hay route stops, mostrar items para cargar
        if (status == 'Pendiente_Carga' || rutaProvider.routeStops.isEmpty) {
          return Scaffold(
            appBar: AppBar(
              title: Text('Orden: ${loadOrder['id'] ?? loadOrder['load_order_id'] ?? 'N/A'}'),
              backgroundColor: Colors.blue.shade600,
              foregroundColor: Colors.white,
            ),
            body: Column(
              children: [
                // Status Card
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(16),
                  color: Colors.blue.shade50,
                  child: Column(
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceAround,
                        children: [
                          _buildStatCard('Pedidos', '${orderIds.length}', Colors.blue),
                          _buildStatCard('Items', '${itemsToLoad.length}', Colors.green),
                        ],
                      ),
                      const SizedBox(height: 16),
                      if (status == 'Pendiente_Carga')
                        SizedBox(
                          width: double.infinity,
                          child: ElevatedButton.icon(
                            onPressed: () async {
                              // Intentar obtener el ID de múltiples formas posibles
                              final loadOrderId = loadOrder['id']?.toString() ?? 
                                                 loadOrder['load_order_id']?.toString();
                              
                              if (loadOrderId == null || loadOrderId.isEmpty) {
                                debugPrint('LoadOrder data: $loadOrder');
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text('Error: ID de orden no válido'),
                                    backgroundColor: Colors.red,
                                  ),
                                );
                                return;
                              }
                              
                              try {
                                final success = await rutaProvider.confirmarCarga(loadOrderId);
                                if (context.mounted) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(
                                      content: Text(success
                                          ? 'Carga confirmada exitosamente'
                                          : 'Error al confirmar carga'),
                                      backgroundColor: success ? Colors.green : Colors.red,
                                    ),
                                  );
                                }
                              } catch (e) {
                                if (context.mounted) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(
                                      content: Text('Error: ${e.toString()}'),
                                      backgroundColor: Colors.red,
                                    ),
                                  );
                                }
                              }
                            },
                            icon: const Icon(Icons.check),
                            label: const Text('Confirmar Carga'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: Colors.green,
                              foregroundColor: Colors.white,
                              padding: const EdgeInsets.symmetric(vertical: 16),
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
                // Items List
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: itemsToLoad.length,
                    itemBuilder: (context, index) {
                      final item = itemsToLoad[index];
                      final orderId = item['order_id']?.toString() ?? 'N/A';
                      final items = item['items'] as List<dynamic>? ?? [];
                      
                      return Card(
                        margin: const EdgeInsets.only(bottom: 12),
                        child: ExpansionTile(
                          leading: const Icon(Icons.shopping_cart, color: Colors.blue),
                          title: Text(
                            orderId,
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                          subtitle: Text('${items.length} items'),
                          children: items.map<Widget>((itemDetail) {
                            return ListTile(
                              dense: true,
                              leading: const Icon(Icons.inventory_2, size: 20),
                              title: Text(itemDetail['desc']?.toString() ?? 'Sin descripción'),
                              subtitle: Text('SKU: ${itemDetail['sku']?.toString() ?? 'N/A'}'),
                              trailing: Text(
                                '${itemDetail['qty'] ?? 0} ${itemDetail['unit']?.toString() ?? ''}',
                                style: const TextStyle(fontWeight: FontWeight.bold),
                              ),
                            );
                          }).toList(),
                        ),
                      );
                    },
                  ),
                ),
                // Start Route Button
                if (status == 'Cargado' || status == 'Pendiente_Carga')
                  Container(
                    padding: const EdgeInsets.all(16),
                    child: SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: () async {
                          // Intentar obtener el ID de múltiples formas posibles
                          final loadOrderId = loadOrder['id']?.toString() ?? 
                                             loadOrder['load_order_id']?.toString();
                          
                          if (loadOrderId == null || loadOrderId.isEmpty) {
                            debugPrint('LoadOrder data: $loadOrder');
                            ScaffoldMessenger.of(context).showSnackBar(
                              const SnackBar(
                                content: Text('Error: ID de orden no válido'),
                                backgroundColor: Colors.red,
                              ),
                            );
                            return;
                          }
                          
                          try {
                            final success = await rutaProvider.iniciarRuta(loadOrderId);
                            if (context.mounted) {
                              if (success) {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text('Ruta iniciada exitosamente'),
                                    backgroundColor: Colors.green,
                                  ),
                                );
                                // Recargar route stops
                                await rutaProvider.cargarRouteStops(loadOrderId);
                                // Recargar el detalle de la load order para actualizar el estado
                                await rutaProvider.cargarLoadOrderDetail(loadOrderId);
                              } else {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text('Error al iniciar ruta. Verifica que la API esté corriendo.'),
                                    backgroundColor: Colors.red,
                                    duration: Duration(seconds: 5),
                                  ),
                                );
                              }
                            }
                          } catch (e) {
                            if (context.mounted) {
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text('Error: ${e.toString()}'),
                                  backgroundColor: Colors.red,
                                  duration: const Duration(seconds: 5),
                                ),
                              );
                            }
                          }
                        },
                        icon: const Icon(Icons.play_arrow),
                        label: const Text('Iniciar Ruta'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.green,
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 16),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          );
        }

        // Mostrar route stops
        final routeStops = rutaProvider.routeStops;
        final completed = routeStops.where((rs) {
          final checkpoints = rs['checkpoints'] as List<dynamic>? ?? [];
          return checkpoints.any((cp) => cp['event_type'] == 'Confirmación_Entrega');
        }).length;

        return Scaffold(
          appBar: AppBar(
            title: Text('Ruta: ${loadOrder['id']}'),
            backgroundColor: Colors.blue.shade600,
            foregroundColor: Colors.white,
          ),
          body: Column(
            children: [
              // Stats
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(16),
                color: Colors.blue.shade50,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _buildStatCard('Total', '${routeStops.length}', Colors.blue),
                    _buildStatCard('Completadas', '$completed', Colors.green),
                    _buildStatCard(
                      'Pendientes',
                      '${routeStops.length - completed}',
                      Colors.orange,
                    ),
                  ],
                ),
              ),
              // Route Stops List
              Expanded(
                child: ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: routeStops.length,
                  itemBuilder: (context, index) {
                    final routeStop = routeStops[index];
                    final order = routeStop['order'] as Map<String, dynamic>? ?? {};
                    final checkpoints = routeStop['checkpoints'] as List<dynamic>? ?? [];
                    
                    // Debug: imprimir checkpoints para verificar
                    debugPrint('Route Stop ${routeStop['id']} - Order ${order['id']} - Checkpoints: $checkpoints');
                    
                    final hasArrival = checkpoints.any((cp) {
                      final eventType = cp['event_type']?.toString() ?? '';
                      return eventType == 'Llegada';
                    });
                    final hasDelivery = checkpoints.any((cp) {
                      final eventType = cp['event_type']?.toString() ?? '';
                      return eventType == 'Confirmación_Entrega';
                    });
                    
                    debugPrint('Route Stop ${routeStop['id']} - hasArrival: $hasArrival, hasDelivery: $hasDelivery');
                    
                    Color estadoColor;
                    IconData estadoIcon;
                    String estadoText;
                    
                    if (hasDelivery) {
                      estadoColor = Colors.green;
                      estadoIcon = Icons.check_circle;
                      estadoText = 'Entregado';
                    } else if (hasArrival) {
                      estadoColor = Colors.orange;
                      estadoIcon = Icons.access_time;
                      estadoText = 'En proceso';
                    } else {
                      estadoColor = Colors.grey;
                      estadoIcon = Icons.radio_button_unchecked;
                      estadoText = 'Pendiente';
                    }

                    return Card(
                      margin: const EdgeInsets.only(bottom: 12),
                      elevation: 2,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: ListTile(
                        contentPadding: const EdgeInsets.all(16),
                        leading: CircleAvatar(
                          backgroundColor: estadoColor.withOpacity(0.2),
                          radius: 28,
                          child: Icon(estadoIcon, color: estadoColor, size: 28),
                        ),
                        title: Text(
                          '${routeStop['sequence_number'] ?? index + 1}. ${order['id']?.toString() ?? 'N/A'}',
                          style: const TextStyle(
                            fontWeight: FontWeight.bold,
                            fontSize: 16,
                          ),
                        ),
                        subtitle: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const SizedBox(height: 4),
                            Text(
                              order['full_address']?.toString() ?? 'Sin dirección',
                              style: TextStyle(color: Colors.grey.shade700),
                            ),
                            const SizedBox(height: 8),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 4,
                              ),
                              decoration: BoxDecoration(
                                color: estadoColor.withOpacity(0.2),
                                borderRadius: BorderRadius.circular(8),
                              ),
                              child: Text(
                                estadoText,
                                style: TextStyle(
                                  color: estadoColor,
                                  fontSize: 12,
                                  fontWeight: FontWeight.w600,
                                ),
                              ),
                            ),
                          ],
                        ),
                        trailing: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            IconButton(
                              icon: const Icon(Icons.map),
                              onPressed: () => _abrirMapaExterno(
                                order['full_address']?.toString() ?? '',
                                order['lat'] != null ? (order['lat'] is num ? order['lat'].toDouble() : double.tryParse(order['lat'].toString())) : null,
                                order['lng'] != null ? (order['lng'] is num ? order['lng'].toDouble() : double.tryParse(order['lng'].toString())) : null,
                              ),
                            ),
                            if (!hasDelivery)
                              IconButton(
                                icon: const Icon(Icons.arrow_forward),
                                onPressed: () async {
                                  final routeStopId = routeStop['id']?.toString();
                                  final orderId = order['id']?.toString() ?? '';
                                  
                                  if (routeStopId == null) {
                                    ScaffoldMessenger.of(context).showSnackBar(
                                      const SnackBar(
                                        content: Text('Error: ID de parada no válido'),
                                        backgroundColor: Colors.red,
                                      ),
                                    );
                                    return;
                                  }
                                  
                                  try {
                                    final position = await _obtenerUbicacion();
                                    await rutaProvider.registrarLlegada(
                                      routeStopId,
                                      position?.latitude,
                                      position?.longitude,
                                    );
                                    if (context.mounted) {
                                      final result = await Navigator.push(
                                        context,
                                        MaterialPageRoute(
                                          builder: (context) => ProcesoEntregaScreen(
                                            routeStopId: routeStopId,
                                            orderId: orderId,
                                            order: order,
                                          ),
                                        ),
                                      );
                                      // Si la entrega se completó, recargar route stops
                                      if (result == true && context.mounted) {
                                        final loadOrderId = loadOrder['id']?.toString() ?? 
                                                           loadOrder['load_order_id']?.toString();
                                        if (loadOrderId != null) {
                                          // Esperar un momento para que el servidor procese
                                          await Future.delayed(const Duration(milliseconds: 800));
                                          // Recargar route stops
                                          await rutaProvider.cargarRouteStops(loadOrderId);
                                          // Recargar también el detalle para asegurar sincronización
                                          await rutaProvider.cargarLoadOrderDetail(loadOrderId);
                                          // Forzar actualización de la UI
                                          if (context.mounted) {
                                            setState(() {});
                                          }
                                        }
                                      }
                                    }
                                  } catch (e) {
                                    if (context.mounted) {
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        SnackBar(
                                          content: Text('Error: ${e.toString()}'),
                                          backgroundColor: Colors.red,
                                        ),
                                      );
                                    }
                                  }
                                },
                              ),
                          ],
                        ),
                      ),
                    );
                  },
                ),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildStatCard(String label, String value, Color color) {
    return Column(
      children: [
        Text(
          value,
          style: TextStyle(
            fontSize: 28,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
        Text(
          label,
          style: const TextStyle(fontSize: 12, color: Colors.grey),
        ),
      ],
    );
  }
}
