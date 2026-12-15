import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../l10n/strings.dart';

/// Abstraction over secure storage so widget tests can use memory.
abstract class TokenStore {
  Future<String?> read(String key);
  Future<void> write(String key, String value);
  Future<void> delete(String key);
}

class SecureTokenStore implements TokenStore {
  final _s = const FlutterSecureStorage();
  @override
  Future<String?> read(String key) => _s.read(key: key);
  @override
  Future<void> write(String key, String value) => _s.write(key: key, value: value);
  @override
  Future<void> delete(String key) => _s.delete(key: key);
}

class MemoryTokenStore implements TokenStore {
  final Map<String, String> data = {};
  @override
  Future<String?> read(String key) async => data[key];
  @override
  Future<void> write(String key, String value) async => data[key] = value;
  @override
  Future<void> delete(String key) async => data.remove(key);
}

class AppState extends ChangeNotifier {
  final ApiClient api;
  final TokenStore store;

  AppState(this.api, this.store);

  UserProfile? user;
  List<DiseaseClass> classes = [];
  String lang = 'ru';
  bool initialised = false;

  S get s => S(lang);
  bool get signedIn => user != null;

  Future<void> init() async {
    final savedLang = await store.read('lang');
    if (savedLang != null && supportedLanguages.contains(savedLang)) lang = savedLang;
    api.language = lang;
    final token = await store.read('token');
    if (token != null) {
      api.token = token;
      try {
        await _loadSession();
      } on ApiException catch (e) {
        if (e.isUnauthorized) await _clearSession();
      } catch (_) {
        // offline: stay signed out until the user retries
        api.token = null;
      }
    }
    initialised = true;
    notifyListeners();
  }

  Future<void> _loadSession() async {
    user = await api.me();
    classes = await api.classes();
  }

  Future<void> setLanguage(String code) async {
    lang = code;
    api.language = code;
    await store.write('lang', code);
    notifyListeners();
  }

  Future<void> register(String email, String password, String name, bool consent) async {
    await api.register(email, password, name, consent);
    await login(email, password);
  }

  Future<void> login(String email, String password) async {
    final token = await api.login(email, password);
    await store.write('token', token);
    await _loadSession();
    notifyListeners();
  }

  Future<void> logout() async {
    await _clearSession();
    notifyListeners();
  }

  Future<void> deleteAccount() async {
    await api.deleteAccount();
    await _clearSession();
    notifyListeners();
  }

  Future<void> _clearSession() async {
    api.token = null;
    user = null;
    classes = [];
    await store.delete('token');
  }

  /// Called by screens when any request returns 401 (expired token).
  Future<void> handleUnauthorized() => logout();

  DiseaseClass? classByCode(String code) {
    for (final c in classes) {
      if (c.code == code) return c;
    }
    return null;
  }
}
