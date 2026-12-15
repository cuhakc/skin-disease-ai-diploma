/// Build-time configuration.
///
/// Pass the backend URL with
/// `flutter run --dart-define=API_BASE_URL=http://192.168.1.10:8000`.
/// The default targets the host machine from the Android emulator.
class AppConfig {
  static const apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  /// FR-02: 10 MB = 10,000,000 bytes, same limit as the backend.
  static const maxUploadBytes = 10000000;
}
