import 'package:flutter_test/flutter_test.dart';
import 'package:skin_ai/api/models.dart';

import 'fake_api.dart';

void main() {
  test('Diagnosis parses API JSON and ranks probabilities', () {
    final d = Diagnosis.fromJson(diagnosisJson());
    expect(d.predictedClass!.code, 'mel');
    expect(d.predictedClass!.isHighRisk, isTrue);
    expect(d.ranked.first.key, 'mel');
    expect(d.ranked.map((e) => e.key), ['mel', 'nv', 'akiec']);
    expect(d.disclaimer, 'preliminary result, not a medical diagnosis');
  });

  test('DiseaseClass returns localised name', () {
    final c = DiseaseClass.fromJson(classesJson[2]);
    expect(c.name('ru'), 'Меланоцитарный невус');
    expect(c.name('kk'), 'Меланоцитарлық невус');
    expect(c.name('en'), 'Melanocytic nevus');
  });
}
