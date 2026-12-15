import 'package:material_ui/material_ui.dart';

/// Always-visible non-diagnostic notice (FR-07, NFR-05).
class DisclaimerBanner extends StatelessWidget {
  final String text;
  const DisclaimerBanner(this.text, {super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Semantics(
      container: true,
      label: text,
      child: Container(
        key: const Key('disclaimer'),
        width: double.infinity,
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: scheme.tertiaryContainer,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Row(children: [
          Icon(Icons.info_outline, color: scheme.onTertiaryContainer),
          const SizedBox(width: 10),
          Expanded(child: Text(text, style: TextStyle(color: scheme.onTertiaryContainer, fontWeight: FontWeight.w600))),
        ]),
      ),
    );
  }
}

class ProbabilityBar extends StatelessWidget {
  final String label;
  final double value;
  final bool highRisk;
  final bool emphasised;

  const ProbabilityBar({super.key, required this.label, required this.value, required this.highRisk, this.emphasised = false});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final pct = (value * 100).toStringAsFixed(1);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Semantics(
        label: '$label: $pct%',
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            if (highRisk) Icon(Icons.warning_amber_rounded, size: 18, color: scheme.error),
            if (highRisk) const SizedBox(width: 4),
            Expanded(
              child: Text(label,
                  style: TextStyle(fontWeight: emphasised ? FontWeight.bold : FontWeight.normal)),
            ),
            Text('$pct%', style: const TextStyle(fontFeatures: [FontFeature.tabularFigures()])),
          ]),
          const SizedBox(height: 4),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: value.clamp(0, 1),
              minHeight: 8,
              color: highRisk ? scheme.error : scheme.primary,
              backgroundColor: scheme.surfaceContainerHighest,
            ),
          ),
        ]),
      ),
    );
  }
}

void showSnack(BuildContext context, String text) {
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text)));
}
