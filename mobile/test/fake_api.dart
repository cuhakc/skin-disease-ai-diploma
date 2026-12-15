import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

const classesJson = [
  {'id': 1, 'code': 'akiec', 'name_en': 'Actinic keratosis', 'name_ru': 'Актинический кератоз', 'name_kk': 'Актиникалық кератоз', 'risk_level': 'high', 'recommendation_text': 'r'},
  {'id': 5, 'code': 'mel', 'name_en': 'Melanoma', 'name_ru': 'Меланома', 'name_kk': 'Меланома', 'risk_level': 'high', 'recommendation_text': 'r'},
  {'id': 6, 'code': 'nv', 'name_en': 'Melanocytic nevus', 'name_ru': 'Меланоцитарный невус', 'name_kk': 'Меланоцитарлық невус', 'risk_level': 'low', 'recommendation_text': 'r'},
];

Map<String, dynamic> diagnosisJson({String id = '11111111-1111-1111-1111-111111111111', bool low = false}) => {
      'id': id,
      'created_at': '2026-12-15T10:00:00Z',
      'predicted_class': classesJson[1],
      'confidence': low ? 0.4 : 0.7,
      'probabilities': {'mel': low ? 0.4 : 0.7, 'nv': low ? 0.35 : 0.2, 'akiec': low ? 0.25 : 0.1},
      'model_version': 'test-model',
      'low_confidence': low,
      'recommendation': 'Please see a dermatologist soon.',
      'disclaimer': 'preliminary result, not a medical diagnosis',
    };

/// In-memory fake of the backend for widget tests.
class FakeBackend {
  final requests = <http.BaseRequest>[];
  final history = <Map<String, dynamic>>[];
  bool registered = false;
  bool deleted = false;

  http.Response _json(Object body, [int status = 200]) => http.Response(jsonEncode(body), status,
      headers: {'content-type': 'application/json; charset=utf-8'});

  late final MockClient client = MockClient((req) async {
    requests.add(req);
    final p = req.url.path;
    if (p == '/auth/register') {
      final b = jsonDecode(req.body) as Map<String, dynamic>;
      if (b['consent_data_processing'] != true) {
        return _json({'code': 'consent_required', 'message': 'consent'}, 422);
      }
      registered = true;
      return _json({'id': 'u1', 'email': b['email'], 'display_name': b['display_name'], 'is_active': true, 'created_at': '2026-12-15T10:00:00Z'}, 201);
    }
    if (p == '/auth/login') {
      final b = jsonDecode(req.body) as Map<String, dynamic>;
      if (b['password'] != 'password123') return _json({'code': 'invalid_credentials', 'message': 'x'}, 401);
      return _json({'access_token': 'tok', 'token_type': 'Bearer', 'expires_in': 3600});
    }
    if (req.headers['Authorization'] != 'Bearer tok') return _json({'code': 'unauthorized', 'message': 'x'}, 401);
    if (p == '/users/me' && req.method == 'GET') {
      return _json({'id': 'u1', 'email': 'a@b.kz', 'display_name': 'Tester', 'is_active': true, 'created_at': '2026-12-15T10:00:00Z'});
    }
    if (p == '/users/me' && req.method == 'DELETE') {
      deleted = true;
      return http.Response('', 204);
    }
    if (p == '/classes') return _json(classesJson);
    if (p == '/diagnoses' && req.method == 'GET') return _json(history);
    if (p.startsWith('/diagnoses/') && req.method == 'DELETE') {
      history.removeWhere((d) => p.endsWith(d['id'] as String));
      return http.Response('', 204);
    }
    return _json({'code': 'not_found', 'message': 'x'}, 404);
  });
}
