import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../state/app_state.dart';
import '../widgets/common.dart';

/// Screen 5 (docs/07): what the AI can and cannot do; supported classes from GET /classes (FR-09).
class HelpScreen extends StatelessWidget {
  const HelpScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppState>();
    final s = app.s;
    final t = Theme.of(context).textTheme;
    Widget bullet(String text) => Padding(
          padding: const EdgeInsets.symmetric(vertical: 4),
          child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
            const Text('•  '),
            Expanded(child: Text(text)),
          ]),
        );
    return ListView(padding: const EdgeInsets.all(20), children: [
      Text(s.t('helpTitle'), style: t.titleLarge),
      const SizedBox(height: 12),
      Text(s.t('helpCan')),
      const SizedBox(height: 8),
      Text(s.t('helpCannot'), style: const TextStyle(fontWeight: FontWeight.bold)),
      const SizedBox(height: 20),
      Text(s.t('helpLimits'), style: t.titleMedium),
      for (final k in ['limit1', 'limit2', 'limit3', 'limit4']) bullet(s.t(k)),
      const SizedBox(height: 20),
      Text(s.t('urgentTitle'), style: t.titleMedium?.copyWith(color: Theme.of(context).colorScheme.error)),
      bullet(s.t('urgent1')),
      bullet(s.t('urgent2')),
      const SizedBox(height: 20),
      Text(s.t('supportedClasses'), style: t.titleMedium),
      for (final c in app.classes)
        ListTile(
          contentPadding: EdgeInsets.zero,
          leading: Icon(c.isHighRisk ? Icons.warning_amber_rounded : Icons.circle_outlined,
              color: c.isHighRisk ? Theme.of(context).colorScheme.error : null),
          title: Text(c.name(app.lang)),
          subtitle: Text(c.isHighRisk ? s.t('highRisk') : s.t('lowRisk')),
        ),
      const SizedBox(height: 12),
      DisclaimerBanner(s.t('resultDisclaimer')),
    ]);
  }
}
