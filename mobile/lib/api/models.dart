class UserProfile {
  final String id;
  final String email;
  final String displayName;
  final DateTime createdAt;

  UserProfile({required this.id, required this.email, required this.displayName, required this.createdAt});

  factory UserProfile.fromJson(Map<String, dynamic> j) => UserProfile(
        id: j['id'] as String,
        email: j['email'] as String,
        displayName: j['display_name'] as String,
        createdAt: DateTime.parse(j['created_at'] as String),
      );
}

class DiseaseClass {
  final int id;
  final String code;
  final String nameEn;
  final String nameRu;
  final String nameKk;
  final String riskLevel;
  final String recommendationText;

  DiseaseClass({
    required this.id,
    required this.code,
    required this.nameEn,
    required this.nameRu,
    required this.nameKk,
    required this.riskLevel,
    required this.recommendationText,
  });

  bool get isHighRisk => riskLevel == 'high';

  String name(String lang) => switch (lang) { 'ru' => nameRu, 'kk' => nameKk, _ => nameEn };

  factory DiseaseClass.fromJson(Map<String, dynamic> j) => DiseaseClass(
        id: j['id'] as int,
        code: j['code'] as String,
        nameEn: j['name_en'] as String,
        nameRu: j['name_ru'] as String,
        nameKk: j['name_kk'] as String,
        riskLevel: j['risk_level'] as String,
        recommendationText: j['recommendation_text'] as String,
      );
}

class Diagnosis {
  final String id;
  final DateTime createdAt;
  final DiseaseClass? predictedClass;
  final double confidence;
  final Map<String, double> probabilities;
  final String modelVersion;
  final bool lowConfidence;
  final String recommendation;
  final String disclaimer;

  Diagnosis({
    required this.id,
    required this.createdAt,
    required this.predictedClass,
    required this.confidence,
    required this.probabilities,
    required this.modelVersion,
    required this.lowConfidence,
    required this.recommendation,
    required this.disclaimer,
  });

  /// Class codes sorted by probability, highest first.
  List<MapEntry<String, double>> get ranked =>
      probabilities.entries.toList()..sort((a, b) => b.value.compareTo(a.value));

  factory Diagnosis.fromJson(Map<String, dynamic> j) => Diagnosis(
        id: j['id'] as String,
        createdAt: DateTime.parse(j['created_at'] as String),
        predictedClass: j['predicted_class'] == null
            ? null
            : DiseaseClass.fromJson(j['predicted_class'] as Map<String, dynamic>),
        confidence: (j['confidence'] as num).toDouble(),
        probabilities: (j['probabilities'] as Map<String, dynamic>)
            .map((k, v) => MapEntry(k, (v as num).toDouble())),
        modelVersion: j['model_version'] as String,
        lowConfidence: (j['low_confidence'] as bool?) ?? false,
        recommendation: j['recommendation'] as String,
        disclaimer: j['disclaimer'] as String,
      );
}
