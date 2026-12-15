import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';
import 'package:skin_ai/api/api_client.dart';
import 'package:skin_ai/api/models.dart';
import 'package:skin_ai/main.dart';
import 'package:skin_ai/screens/result_screen.dart';
import 'package:skin_ai/state/app_state.dart';

import 'fake_api.dart';

Future<(AppState, FakeBackend)> _boot(WidgetTester tester, {String lang = 'en', bool signedIn = false}) async {
  final backend = FakeBackend();
  final store = MemoryTokenStore()..data['lang'] = lang;
  if (signedIn) store.data['token'] = 'tok';
  final state = AppState(ApiClient('http://api.test', httpClient: backend.client), store);
  await tester.pumpWidget(SkinAiApp(state: state));
  await state.init();
  await tester.pumpAndSettle();
  return (state, backend);
}

/// Result screen is a long scroll view; give the test a tall phone-width surface.
void _tall(WidgetTester tester) {
  tester.view.physicalSize = const Size(420, 2400);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
}

void main() {
  testWidgets('register requires consent, then signs in (FR-01)', (tester) async {
    final (state, backend) = await _boot(tester);
    expect(find.byKey(const Key('disclaimer')), findsOneWidget);
    await tester.tap(find.byKey(const Key('toggleMode')));
    await tester.pumpAndSettle();
    await tester.enterText(find.byKey(const Key('email')), 'a@b.kz');
    await tester.enterText(find.byKey(const Key('password')), 'password123');
    await tester.enterText(find.byKey(const Key('displayName')), 'Tester');
    await tester.pump();
    final submit = find.byKey(const Key('submit'));
    expect(tester.widget<FilledButton>(submit).onPressed, isNull, reason: 'disabled without consent');
    await tester.tap(find.byKey(const Key('consent')));
    await tester.pump();
    expect(tester.widget<FilledButton>(submit).onPressed, isNotNull);
    await tester.tap(submit);
    await tester.pumpAndSettle();
    expect(backend.registered, isTrue);
    expect(state.signedIn, isTrue);
    expect(find.byType(NavigationBar), findsOneWidget);
  });

  testWidgets('wrong password shows localised error', (tester) async {
    await _boot(tester, lang: 'ru');
    await tester.enterText(find.byKey(const Key('email')), 'a@b.kz');
    await tester.enterText(find.byKey(const Key('password')), 'wrongpass1');
    await tester.tap(find.byKey(const Key('submit')));
    await tester.pumpAndSettle();
    expect(find.text('Неверная почта или пароль.'), findsOneWidget);
  });

  testWidgets('client-side validation blocks bad email and short password', (tester) async {
    final (_, backend) = await _boot(tester);
    await tester.enterText(find.byKey(const Key('email')), 'not-email');
    await tester.enterText(find.byKey(const Key('password')), '123');
    await tester.tap(find.byKey(const Key('submit')));
    await tester.pumpAndSettle();
    expect(find.text('Enter a valid email'), findsOneWidget);
    expect(find.text('Password must have at least 8 characters'), findsOneWidget);
    expect(backend.requests, isEmpty);
  });

  testWidgets('result screen shows class, probabilities, recommendation, disclaimer (FR-04, FR-06, FR-07)',
      (tester) async {
    _tall(tester);
    final (state, _) = await _boot(tester, signedIn: true);
    final d = Diagnosis.fromJson(diagnosisJson());
    await tester.pumpWidget(ChangeNotifierProvider.value(
      value: state,
      child: MaterialApp(home: ResultScreen(diagnosis: d, fromHistory: true)),
    ));
    await tester.pump();
    expect(find.byKey(const Key('disclaimer')), findsOneWidget);
    expect(find.byKey(const Key('topClass')), findsOneWidget);
    expect(find.text('Melanoma'), findsWidgets);
    expect(find.text('70.0%'), findsOneWidget);
    expect(find.text('Please see a dermatologist soon.'), findsOneWidget);
    expect(find.textContaining('not a medical diagnosis'), findsOneWidget);
    expect(find.byKey(const Key('lowConfidence')), findsNothing);
  });

  testWidgets('low-confidence result is labelled', (tester) async {
    _tall(tester);
    final (state, _) = await _boot(tester, signedIn: true);
    await tester.pumpWidget(ChangeNotifierProvider.value(
      value: state,
      child: MaterialApp(home: ResultScreen(diagnosis: Diagnosis.fromJson(diagnosisJson(low: true)))),
    ));
    await tester.pump();
    expect(find.byKey(const Key('lowConfidence')), findsOneWidget);
  });

  testWidgets('history empty state, then language switch to Kazakh (FR-05, FR-08)', (tester) async {
    await _boot(tester, signedIn: true);
    await tester.tap(find.text('History'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('historyEmpty')), findsOneWidget);
    await tester.tap(find.text('Profile').last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Қазақша'));
    await tester.pumpAndSettle();
    expect(find.text('Тарих'), findsOneWidget);
  });

  testWidgets('history lists records and deletion removes one (FR-11)', (tester) async {
    final backend = FakeBackend()..history.add(diagnosisJson());
    final store = MemoryTokenStore()
      ..data['lang'] = 'en'
      ..data['token'] = 'tok';
    final state = AppState(ApiClient('http://api.test', httpClient: backend.client), store);
    await tester.pumpWidget(SkinAiApp(state: state));
    await state.init();
    await tester.pumpAndSettle();
    await tester.tap(find.text('History'));
    await tester.pumpAndSettle();
    final tile = find.byKey(const Key('history-11111111-1111-1111-1111-111111111111'));
    expect(tile, findsOneWidget);
    await tester.tap(tile);
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('deleteResult')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('confirmDelete')));
    await tester.pumpAndSettle();
    expect(backend.history, isEmpty);
    expect(find.byKey(const Key('historyEmpty')), findsOneWidget);
  });

  testWidgets('account deletion signs the user out', (tester) async {
    final (state, backend) = await _boot(tester, signedIn: true);
    await tester.tap(find.text('Profile').last);
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('deleteAccount')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('confirmDeleteAccount')));
    await tester.pumpAndSettle();
    expect(backend.deleted, isTrue);
    expect(state.signedIn, isFalse);
    expect(find.byKey(const Key('submit')), findsOneWidget);
  });

  testWidgets('expired token on start falls back to sign-in', (tester) async {
    final backend = FakeBackend();
    final store = MemoryTokenStore()..data['token'] = 'expired';
    final state = AppState(ApiClient('http://api.test', httpClient: backend.client), store);
    await tester.pumpWidget(SkinAiApp(state: state));
    await state.init();
    await tester.pumpAndSettle();
    expect(state.signedIn, isFalse);
    expect(store.data.containsKey('token'), isFalse);
  });
}
