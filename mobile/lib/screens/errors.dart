import '../api/api_client.dart';
import '../l10n/strings.dart';

/// Maps any exception to a short user-facing message in the current language.
String describeError(Object e, S s) {
  if (e is ApiException) {
    if (e.code == 'payload_too_large') return s.t('tooLarge');
    final key = 'err_${e.code}';
    final localised = s.t(key);
    if (localised != key) return localised;
    return e.message.isNotEmpty ? e.message : s.t('error');
  }
  return s.t('networkError');
}
