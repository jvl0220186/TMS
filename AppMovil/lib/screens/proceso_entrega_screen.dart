import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:image_picker/image_picker.dart';
import 'package:signature/signature.dart';
import '../providers/ruta_provider.dart';

class ProcesoEntregaScreen extends StatefulWidget {
  final String routeStopId;
  final String orderId;
  final Map<String, dynamic> order;

  const ProcesoEntregaScreen({
    super.key,
    required this.routeStopId,
    required this.orderId,
    required this.order,
  });

  @override
  State<ProcesoEntregaScreen> createState() => _ProcesoEntregaScreenState();
}

class _ProcesoEntregaScreenState extends State<ProcesoEntregaScreen> {
  final SignatureController _signatureController = SignatureController(
    penStrokeWidth: 3,
    penColor: Colors.black,
    exportBackgroundColor: Colors.white,
  );

  final ImagePicker _imagePicker = ImagePicker();
  List<String> _fotos = [];
  bool _llegadaRegistrada = false;
  String? _tipoIncidencia;
  final TextEditingController _notasController = TextEditingController();
  bool _mostrarIncidencia = false;
  bool _isLoading = false;

  @override
  void dispose() {
    _signatureController.dispose();
    _notasController.dispose();
    super.dispose();
  }

  Future<void> _tomarFoto() async {
    if (_fotos.length >= 2) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Máximo 2 fotos permitidas'),
          backgroundColor: Colors.orange,
        ),
      );
      return;
    }

    final foto = await _imagePicker.pickImage(
      source: ImageSource.camera,
      imageQuality: 85,
    );
    if (foto != null) {
      final bytes = await foto.readAsBytes();
      final base64 = base64Encode(bytes);
      setState(() {
        _fotos.add(base64);
      });
    }
  }

  Future<void> _eliminarFoto(int index) async {
    setState(() {
      _fotos.removeAt(index);
    });
  }

  Future<void> _finalizarEntrega() async {
    if (_fotos.length < 2) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Debe tomar 2 fotos como evidencia'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }

    final signatureBytes = await _signatureController.toPngBytes();
    if (signatureBytes == null || signatureBytes.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Debe capturar la firma del cliente'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }

    setState(() => _isLoading = true);

    final firmaBase64 = base64Encode(signatureBytes);

    final rutaProvider = Provider.of<RutaProvider>(context, listen: false);
    final success = await rutaProvider.registrarEntrega(
      widget.orderId,
      _fotos,
      firmaBase64,
      true, // isSuccess
      null, // reasonCode
      _notasController.text.isEmpty ? null : _notasController.text,
    );

    if (!mounted) return;

    setState(() => _isLoading = false);

    if (success) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Row(
              children: [
                Icon(Icons.check_circle, color: Colors.white),
                SizedBox(width: 8),
                Text('Entrega completada exitosamente'),
              ],
            ),
            backgroundColor: Colors.green,
            duration: Duration(seconds: 2),
          ),
        );
        // Esperar un momento para que se muestre el mensaje
        await Future.delayed(const Duration(milliseconds: 300));
        // Cerrar la pantalla y retornar true
        if (mounted) {
          Navigator.of(context).pop(true);
        }
      }
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Row(
            children: [
              Icon(Icons.error, color: Colors.white),
              SizedBox(width: 8),
              Text('Error al registrar entrega'),
            ],
          ),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  Future<void> _reportarIncidencia() async {
    if (_tipoIncidencia == null || _tipoIncidencia!.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Seleccione un tipo de incidencia'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }

    setState(() => _isLoading = true);

    final rutaProvider = Provider.of<RutaProvider>(context, listen: false);
    final success = await rutaProvider.registrarEntrega(
      widget.orderId,
      [],
      '',
      false, // isSuccess
      _tipoIncidencia,
      _notasController.text.isEmpty ? null : _notasController.text,
    );

    if (!mounted) return;

    setState(() => _isLoading = false);

    if (success) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Row(
            children: [
              Icon(Icons.warning, color: Colors.white),
              SizedBox(width: 8),
              Text('Incidencia reportada'),
            ],
          ),
          backgroundColor: Colors.orange,
        ),
      );
      Navigator.pop(context);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Error al reportar incidencia'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Entrega: ${widget.orderId}'),
        backgroundColor: Colors.blue.shade600,
        foregroundColor: Colors.white,
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  // Order Info Card
                  Card(
                    elevation: 4,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Container(
                                padding: const EdgeInsets.all(12),
                                decoration: BoxDecoration(
                                  color: Colors.blue.shade50,
                                  borderRadius: BorderRadius.circular(12),
                                ),
                                child: const Icon(
                                  Icons.location_on,
                                  color: Colors.blue,
                                  size: 28,
                                ),
                              ),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      widget.orderId,
                                      style: const TextStyle(
                                        fontSize: 20,
                                        fontWeight: FontWeight.bold,
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(
                                      widget.order['full_address'] ?? '',
                                      style: TextStyle(
                                        color: Colors.grey.shade700,
                                        fontSize: 14,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 24),
                  
                  // Photos Section
                  const Text(
                    '📸 Fotos de Evidencia',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'Se requieren 2 fotos como evidencia de entrega',
                    style: TextStyle(
                      color: Colors.grey,
                      fontSize: 14,
                    ),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: ElevatedButton.icon(
                          onPressed: _tomarFoto,
                          icon: const Icon(Icons.camera_alt),
                          label: const Text('Tomar Foto'),
                          style: ElevatedButton.styleFrom(
                            backgroundColor: Colors.blue.shade600,
                            foregroundColor: Colors.white,
                            padding: const EdgeInsets.symmetric(vertical: 16),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  if (_fotos.isNotEmpty)
                    SizedBox(
                      height: 200,
                      child: ListView.builder(
                        scrollDirection: Axis.horizontal,
                        itemCount: _fotos.length,
                        itemBuilder: (context, index) {
                          final bytes = base64Decode(_fotos[index]);
                          return Container(
                            margin: const EdgeInsets.only(right: 12),
                            child: Stack(
                              children: [
                                ClipRRect(
                                  borderRadius: BorderRadius.circular(12),
                                  child: Image.memory(
                                    Uint8List.fromList(bytes),
                                    width: 200,
                                    height: 200,
                                    fit: BoxFit.cover,
                                  ),
                                ),
                                Positioned(
                                  top: 8,
                                  right: 8,
                                  child: CircleAvatar(
                                    backgroundColor: Colors.red,
                                    radius: 16,
                                    child: IconButton(
                                      icon: const Icon(Icons.close, size: 16),
                                      color: Colors.white,
                                      onPressed: () => _eliminarFoto(index),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          );
                        },
                      ),
                    ),
                  const SizedBox(height: 24),
                  
                  // Signature Section
                  const Text(
                    '✍️ Firma del Cliente',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 12),
                  Container(
                    height: 250,
                    decoration: BoxDecoration(
                      border: Border.all(color: Colors.grey.shade300, width: 2),
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(14),
                      child: Signature(
                        controller: _signatureController,
                        backgroundColor: Colors.white,
                      ),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      TextButton.icon(
                        onPressed: () => _signatureController.clear(),
                        icon: const Icon(Icons.refresh),
                        label: const Text('Limpiar'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  
                  // Notes
                  TextField(
                    controller: _notasController,
                    decoration: InputDecoration(
                      labelText: 'Notas adicionales (opcional)',
                      hintText: 'Agregar comentarios sobre la entrega...',
                      prefixIcon: const Icon(Icons.note),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                      filled: true,
                      fillColor: Colors.grey.shade50,
                    ),
                    maxLines: 3,
                  ),
                  const SizedBox(height: 24),
                  
                  // Finalize Button
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton.icon(
                      onPressed: _finalizarEntrega,
                      icon: const Icon(Icons.check_circle),
                      label: const Text(
                        'Finalizar Entrega',
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                      ),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.green,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 18),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                        elevation: 4,
                      ),
                    ),
                  ),
                  const SizedBox(height: 24),
                  
                  // Incident Section
                  const Divider(),
                  TextButton.icon(
                    onPressed: () => setState(() => _mostrarIncidencia = !_mostrarIncidencia),
                    icon: Icon(
                      _mostrarIncidencia ? Icons.expand_less : Icons.expand_more,
                    ),
                    label: const Text(
                      'Reportar Incidencia',
                      style: TextStyle(fontSize: 16),
                    ),
                  ),
                  if (_mostrarIncidencia) ...[
                    const SizedBox(height: 16),
                    DropdownButtonFormField<String>(
                      decoration: InputDecoration(
                        labelText: 'Tipo de Incidencia',
                        prefixIcon: const Icon(Icons.warning),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                        filled: true,
                        fillColor: Colors.grey.shade50,
                      ),
                      value: _tipoIncidencia,
                      items: const [
                        DropdownMenuItem(
                          value: 'Cliente no disponible',
                          child: Text('Cliente no disponible'),
                        ),
                        DropdownMenuItem(
                          value: 'Dirección incorrecta',
                          child: Text('Dirección incorrecta'),
                        ),
                        DropdownMenuItem(
                          value: 'Producto dañado',
                          child: Text('Producto dañado'),
                        ),
                        DropdownMenuItem(
                          value: 'Rechazo del cliente',
                          child: Text('Rechazo del cliente'),
                        ),
                        DropdownMenuItem(
                          value: 'Otro',
                          child: Text('Otro'),
                        ),
                      ],
                      onChanged: (value) => setState(() => _tipoIncidencia = value),
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        onPressed: _reportarIncidencia,
                        icon: const Icon(Icons.report_problem),
                        label: const Text('Reportar Incidencia'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.red,
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 18),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                        ),
                      ),
                    ),
                  ],
                ],
              ),
            ),
    );
  }
}
