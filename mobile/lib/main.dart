import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import 'api/api_client.dart';
import 'config.dart';
import 'state/app_state.dart';
import 'screens/home_screen.dart';
import 'screens/login_screen.dart';

void main() {
  final state = AppState(ApiClient(AppConfig.apiBaseUrl), SecureTokenStore());
  runApp(SkinAiApp(state: state));
  state.init();
}

class SkinAiApp extends StatelessWidget {
  final AppState state;
  const SkinAiApp({super.key, required this.state});

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider.value(
      value: state,
      child: Consumer<AppState>(
        builder: (context, app, _) => MaterialApp(
          title: 'SkinCheck AI',
          debugShowCheckedModeBanner: false,
          locale: Locale(app.lang),
          supportedLocales: const [Locale('ru'), Locale('kk'), Locale('en')],
          localizationsDelegates: GlobalMaterialLocalizations.delegates,
          theme: ThemeData(colorSchemeSeed: const Color(0xFF2E7D7A), useMaterial3: true),
          darkTheme: ThemeData(
              colorSchemeSeed: const Color(0xFF2E7D7A), brightness: Brightness.dark, useMaterial3: true),
          home: !app.initialised
              ? const Scaffold(body: Center(child: CircularProgressIndicator()))
              : app.signedIn
                  ? const HomeScreen()
                  : const LoginScreen(),
        ),
      ),
    );
  }
}
