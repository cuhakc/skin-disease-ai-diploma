import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../l10n/strings.dart';
import '../state/app_state.dart';
import '../widgets/common.dart';
import 'errors.dart';

/// Screen 1 (docs/07): sign in / register with explicit consent (FR-01).
class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _name = TextEditingController();
  bool _register = false;
  bool _consent = false;
  bool _busy = false;
  String? _error;

  static final _emailRe = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
    _name.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_form.currentState!.validate()) return;
    final app = context.read<AppState>();
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (_register) {
        await app.register(_email.text.trim(), _password.text, _name.text.trim(), _consent);
      } else {
        await app.login(_email.text.trim(), _password.text);
      }
    } catch (e) {
      if (mounted) setState(() => _error = describeError(e, app.s));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _showPrivacy(S s) {
    showDialog<void>(
      context: context,
      builder: (_) => AlertDialog(
        title: Text(s.t('privacyNotice')),
        content: Text(s.t('privacyBody')),
        actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('OK'))],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppState>();
    final s = app.s;
    final canSubmit = !_busy && (!_register || _consent);
    return Scaffold(
      appBar: AppBar(
        title: Text(s.t('appTitle')),
        actions: [_LanguageMenu(current: app.lang, onSelected: app.setLanguage)],
      ),
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(padding: const EdgeInsets.all(20), children: [
            DisclaimerBanner(s.t('shortDisclaimer')),
            const SizedBox(height: 20),
            TextFormField(
              key: const Key('email'),
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              autofillHints: const [AutofillHints.email],
              decoration: InputDecoration(labelText: s.t('email'), border: const OutlineInputBorder()),
              validator: (v) => _emailRe.hasMatch((v ?? '').trim()) ? null : s.t('invalidEmail'),
            ),
            const SizedBox(height: 12),
            TextFormField(
              key: const Key('password'),
              controller: _password,
              obscureText: true,
              decoration: InputDecoration(labelText: s.t('password'), border: const OutlineInputBorder()),
              validator: (v) => (v ?? '').length >= 8 ? null : s.t('shortPassword'),
            ),
            if (_register) ...[
              const SizedBox(height: 12),
              TextFormField(
                key: const Key('displayName'),
                controller: _name,
                decoration: InputDecoration(labelText: s.t('displayName'), border: const OutlineInputBorder()),
                validator: (v) => (v ?? '').trim().isEmpty ? s.t('required') : null,
              ),
              const SizedBox(height: 12),
              CheckboxListTile(
                key: const Key('consent'),
                value: _consent,
                onChanged: (v) => setState(() => _consent = v ?? false),
                controlAffinity: ListTileControlAffinity.leading,
                contentPadding: EdgeInsets.zero,
                title: Text(s.t('consentText')),
              ),
              Align(
                alignment: Alignment.centerLeft,
                child: TextButton(onPressed: () => _showPrivacy(s), child: Text(s.t('privacyNotice'))),
              ),
            ],
            if (_error != null) ...[
              const SizedBox(height: 8),
              Text(_error!, key: const Key('formError'), style: TextStyle(color: Theme.of(context).colorScheme.error)),
            ],
            const SizedBox(height: 16),
            FilledButton(
              key: const Key('submit'),
              onPressed: canSubmit ? _submit : null,
              style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
              child: _busy
                  ? const SizedBox(height: 22, width: 22, child: CircularProgressIndicator(strokeWidth: 2))
                  : Text(_register ? s.t('createAccount') : s.t('signIn')),
            ),
            const SizedBox(height: 8),
            TextButton(
              key: const Key('toggleMode'),
              onPressed: _busy ? null : () => setState(() {
                _register = !_register;
                _error = null;
              }),
              child: Text(_register ? s.t('haveAccount') : s.t('noAccount')),
            ),
          ]),
        ),
      ),
    );
  }
}

class _LanguageMenu extends StatelessWidget {
  final String current;
  final ValueChanged<String> onSelected;
  const _LanguageMenu({required this.current, required this.onSelected});

  @override
  Widget build(BuildContext context) => PopupMenuButton<String>(
        key: const Key('languageMenu'),
        icon: const Icon(Icons.language),
        initialValue: current,
        onSelected: onSelected,
        itemBuilder: (_) => [
          for (final l in supportedLanguages) PopupMenuItem(value: l, child: Text(languageNames[l]!)),
        ],
      );
}
