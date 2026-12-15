import 'package:flutter_test/flutter_test.dart';
import 'package:skin_ai/l10n/strings.dart';

void main() {
  test('every UI string exists in RU, KK and EN (FR-08)', () {
    final en = strings['en']!.keys.toSet();
    for (final lang in supportedLanguages) {
      final keys = strings[lang]!.keys.toSet();
      expect(keys.difference(en), isEmpty, reason: 'extra keys in $lang');
      expect(en.difference(keys), isEmpty, reason: 'missing keys in $lang');
      for (final v in strings[lang]!.values) {
        expect(v.trim(), isNotEmpty);
      }
    }
  });

  test('disclaimer wording is non-diagnostic in every language (NFR-05)', () {
    expect(const S('en').t('resultDisclaimer'), contains('not a diagnosis'));
    expect(const S('ru').t('resultDisclaimer'), contains('не диагноз'));
    expect(const S('kk').t('resultDisclaimer'), contains('диагноз емес'));
  });
}
