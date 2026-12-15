import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../state/app_state.dart';
import 'capture_screen.dart';
import 'help_screen.dart';
import 'history_screen.dart';
import 'profile_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _tab = 0;
  final _historyKey = GlobalKey<HistoryScreenState>();

  @override
  Widget build(BuildContext context) {
    final s = context.watch<AppState>().s;
    final pages = [
      const CaptureScreen(),
      HistoryScreen(key: _historyKey),
      const HelpScreen(),
      const ProfileScreen(),
    ];
    return Scaffold(
      appBar: AppBar(title: Text(s.t('appTitle'))),
      body: SafeArea(child: IndexedStack(index: _tab, children: pages)),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) {
          setState(() => _tab = i);
          if (i == 1) _historyKey.currentState?.reload();
        },
        destinations: [
          NavigationDestination(icon: const Icon(Icons.photo_camera_outlined), label: s.t('tabAnalyze')),
          NavigationDestination(icon: const Icon(Icons.history), label: s.t('tabHistory')),
          NavigationDestination(icon: const Icon(Icons.help_outline), label: s.t('tabHelp')),
          NavigationDestination(icon: const Icon(Icons.person_outline), label: s.t('tabProfile')),
        ],
      ),
    );
  }
}
