import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

import 'models.dart';

/// Error returned by the backend: every error body is {"code", "message"}.
class ApiException implements Exception {
  final int status;
  final String code;
  final String message;

  ApiException(this.status, this.code, this.message);

  bool get isUnauthorized => status == 401;

  @override
  String toString() => 'ApiException($status, $code): $message';
}

/// Thin REST client for docs/api/openapi.yaml.
class ApiClient {
  final String baseUrl;
  final http.Client _http;
  String? token;
  String language = 'en';

  ApiClient(this.baseUrl, {http.Client? httpClient}) : _http = httpClient ?? http.Client();

  Uri _u(String path, [Map<String, String>? q]) => Uri.parse('$baseUrl$path').replace(queryParameters: q);

  Map<String, String> get _headers => {
        'Accept': 'application/json',
        'Accept-Language': language,
        if (token != null) 'Authorization': 'Bearer $token',
      };

  Map<String, String> get authHeaders => {if (token != null) 'Authorization': 'Bearer $token'};

  dynamic _decode(http.Response r) {
    final body = r.bodyBytes.isEmpty ? null : jsonDecode(utf8.decode(r.bodyBytes));
    if (r.statusCode >= 200 && r.statusCode < 300) return body;
    if (body is Map && body['code'] != null) {
      throw ApiException(r.statusCode, body['code'] as String, (body['message'] ?? '') as String);
    }
    throw ApiException(r.statusCode, 'http_${r.statusCode}', 'Request failed');
  }

  Future<UserProfile> register(String email, String password, String displayName, bool consent) async {
    final r = await _http.post(_u('/auth/register'),
        headers: {..._headers, 'Content-Type': 'application/json'},
        body: jsonEncode({
          'email': email,
          'password': password,
          'display_name': displayName,
          'consent_data_processing': consent,
        }));
    return UserProfile.fromJson(_decode(r) as Map<String, dynamic>);
  }

  Future<String> login(String email, String password) async {
    final r = await _http.post(_u('/auth/login'),
        headers: {..._headers, 'Content-Type': 'application/json'},
        body: jsonEncode({'email': email, 'password': password}));
    final j = _decode(r) as Map<String, dynamic>;
    token = j['access_token'] as String;
    return token!;
  }

  Future<UserProfile> me() async =>
      UserProfile.fromJson(_decode(await _http.get(_u('/users/me'), headers: _headers)) as Map<String, dynamic>);

  Future<void> deleteAccount() async => _decode(await _http.delete(_u('/users/me'), headers: _headers));

  Future<List<DiseaseClass>> classes() async {
    final list = _decode(await _http.get(_u('/classes'), headers: _headers)) as List<dynamic>;
    return list.map((e) => DiseaseClass.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Diagnosis> analyze(Uint8List bytes, String filename, String mimeType) async {
    final req = http.MultipartRequest('POST', _u('/diagnoses'))
      ..headers.addAll(_headers)
      ..files.add(http.MultipartFile.fromBytes('image', bytes,
          filename: filename, contentType: MediaType.parse(mimeType)));
    final r = await http.Response.fromStream(await _http.send(req));
    return Diagnosis.fromJson(_decode(r) as Map<String, dynamic>);
  }

  Future<List<Diagnosis>> history({int limit = 50, int offset = 0}) async {
    final list = _decode(await _http.get(_u('/diagnoses', {'limit': '$limit', 'offset': '$offset'}),
        headers: _headers)) as List<dynamic>;
    return list.map((e) => Diagnosis.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Diagnosis> diagnosis(String id) async =>
      Diagnosis.fromJson(_decode(await _http.get(_u('/diagnoses/$id'), headers: _headers)) as Map<String, dynamic>);

  Future<void> deleteDiagnosis(String id) async =>
      _decode(await _http.delete(_u('/diagnoses/$id'), headers: _headers));

  String imageUrl(String id) => '$baseUrl/diagnoses/$id/image';
}
