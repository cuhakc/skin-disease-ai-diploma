import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../l10n/strings.dart';
import '../state/app_state.dart';
import '../widgets/common.dart';
import 'errors.dart';

/// Profile (FR-10), language (FR-08), sign-out and account deletion (FR-11).
class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  Future<void> _deleteAccount(BuildContext context) async {
    final app = context.read<AppState>();
    final s = app.s;
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        content: Text(s.t('deleteAccountQ')),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(s.t('cancel'))),
          FilledButton(
            key: const Key('confirmDeleteAccount'),
            style: FilledButton.styleFrom(backgroundColor: Theme.of(ctx).colorScheme.error),
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(s.t('delete')),
          ),
        ],
      ),
    );
    if (ok != true) return;
    try {
      await app.deleteAccount();
    } catch (e) {
      if (context.mounted) showSnack(context, describeError(e, s));
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppState>();
    final s = app.s;
    final u = app.user;
    return ListView(padding: const EdgeInsets.all(20), children: [
      Text(s.t('profile'), style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 8),
      ListTile(
        contentPadding: EdgeInsets.zero,
        leading: const CircleAvatar(child: Icon(Icons.person_outline)),
        title: Text(u?.displayName ?? ''),
        subtitle: Text(u?.email ?? ''),
      ),
      const Divider(),
      Text(s.t('language'), style: Theme.of(context).textTheme.titleMedium),
      const SizedBox(height: 8),
      SegmentedButton<String>(
        key: const Key('languageSwitch'),
        segments: [
          for (final l in supportedLanguages) ButtonSegment(value: l, label: Text(languageNames[l]!)),
        ],
        selected: {app.lang},
        onSelectionChanged: (v) => app.setLanguage(v.first),
      ),
      const SizedBox(height: 24),
      OutlinedButton.icon(
        key: const Key('logout'),
        onPressed: app.logout,
        icon: const Icon(Icons.logout),
        label: Text(s.t('logout')),
      ),
      const SizedBox(height: 12),
      TextButton.icon(
        key: const Key('deleteAccount'),
        onPressed: () => _deleteAccount(context),
        icon: Icon(Icons.delete_forever_outlined, color: Theme.of(context).colorScheme.error),
        label: Text(s.t('deleteAccount'), style: TextStyle(color: Theme.of(context).colorScheme.error)),
      ),
    ]);
  }
}
