import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../widgets/app_header.dart';
import '../providers/auth_provider.dart';
import '../providers/ruta_provider.dart';
import 'mi_dia_screen.dart';
import 'mapa_ruta_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _selectedIndex = 0;

  final List<Widget> _screens = [
    const MiDiaScreen(),
    const MapaRutaScreen(),
  ];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      Provider.of<RutaProvider>(context, listen: false).cargarLoadOrders();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: const AppHeader(),
      body: _screens[_selectedIndex],
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.1),
              blurRadius: 10,
              offset: const Offset(0, -5),
            ),
          ],
        ),
        child: NavigationBar(
          selectedIndex: _selectedIndex,
          onDestinationSelected: (index) {
            setState(() => _selectedIndex = index);
          },
          backgroundColor: Colors.white,
          indicatorColor: Colors.blue.shade50,
          labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
          height: 70,
          destinations: [
            NavigationDestination(
              icon: Icon(Icons.calendar_today_outlined, color: Colors.grey.shade600),
              selectedIcon: Icon(Icons.calendar_today, color: Colors.blue.shade700),
              label: 'Mi Día',
            ),
            NavigationDestination(
              icon: Icon(Icons.map_outlined, color: Colors.grey.shade600),
              selectedIcon: Icon(Icons.map, color: Colors.blue.shade700),
              label: 'Ruta',
            ),
          ],
        ),
      ),
    );
  }
}
