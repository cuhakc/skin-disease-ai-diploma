import 'dart:typed_data';

import 'package:intl/intl.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../api/models.dart';
import '../state/app_state.dart';
import '../widgets/common.dart';
import 'errors.dart';

/// Screen 3 (docs/07): preliminary class, probabilities, recommendation, disclaimer
/// (FR-04, FR-06, FR-07). Also used as the history detail view (FR-05) with delete (FR-11).
class ResultScreen extends StatefulWidget {
  final Diagnosis diagnosis;
  final Uint8List? imageBytes;
  final bool fromHistory;

  const ResultScreen({super.key, required this.diagnosis, this.imageBytes, this.fromHistory = false});

  @override
  State<ResultScreen> createState() => _ResultScreenState();
}

class _ResultScreenState extends State<ResultScreen> {
  bool _deleting = false;

  Future<void> _delete() async {
    final app = context.read<AppState>();
    final s = app.s;
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        content: Text(s.t('deleteResultQ')),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: Text(s.t('cancel'))),
          FilledButton(
              key: const Key('confirmDelete'),
              onPressed: () => Navigator.pop(context, true),
              child: Text(s.t('delete'))),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    setState(() => _deleting = true);
    try {
      await app.api.deleteDiagnosis(widget.diagnosis.id);
      if (mounted) {
        showSnack(context, s.t('deleted'));
        Navigator.of(context).pop(true);
      }
    } catch (e) {
      if (mounted) showSnack(context, '${s.t('deleteFailed')} ${describeError(e, s)}');
    } finally {
      if (mounted) setState(() => _deleting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppState>();
    final s = app.s;
    final d = widget.diagnosis;
    final top = d.predictedClass;
    final scheme = Theme.of(context).colorScheme;

    Widget image;
    if (widget.imageBytes != null) {
      image = Image.memory(widget.imageBytes!, fit: BoxFit.cover);
    } else {
      image = Image.network(app.api.imageUrl(d.id),
          headers: app.api.authHeaders,
          fit: BoxFit.cover,
          errorBuilder: (_, _, _) => const ColoredBox(color: Colors.black12, child: Icon(Icons.image_not_supported)));
    }

    return Scaffold(
      appBar: AppBar(title: Text(s.t('resultTitle')), actions: [
        IconButton(
          key: const Key('deleteResult'),
          tooltip: s.t('delete'),
          onPressed: _deleting ? null : _delete,
          icon: const Icon(Icons.delete_outline),
        ),
      ]),
      body: ListView(padding: const EdgeInsets.all(20), children: [
        DisclaimerBanner(s.t('resultDisclaimer')),
        const SizedBox(height: 16),
        ClipRRect(borderRadius: BorderRadius.circular(12), child: AspectRatio(aspectRatio: 4 / 3, child: image)),
        const SizedBox(height: 8),
        Text(DateFormat.yMMMd(app.lang).add_Hm().format(d.createdAt.toLocal()),
            style: Theme.of(context).textTheme.bodySmall),
        const SizedBox(height: 16),
        Text(s.t('mostLikely'), style: Theme.of(context).textTheme.labelLarge),
        const SizedBox(height: 4),
        Text(top?.name(app.lang) ?? '—', key: const Key('topClass'), style: Theme.of(context).textTheme.headlineSmall),
        const SizedBox(height: 6),
        Wrap(spacing: 8, children: [
          if (top != null)
            Chip(
              avatar: Icon(top.isHighRisk ? Icons.warning_amber_rounded : Icons.check, size: 18),
              label: Text(top.isHighRisk ? s.t('highRisk') : s.t('lowRisk')),
              backgroundColor: top.isHighRisk ? scheme.errorContainer : null,
            ),
          if (d.lowConfidence)
            Chip(key: const Key('lowConfidence'), avatar: const Icon(Icons.help_outline, size: 18), label: Text(s.t('lowConfidence'))),
        ]),
        const SizedBox(height: 16),
        Card(
          color: scheme.secondaryContainer,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                const Icon(Icons.medical_services_outlined),
                const SizedBox(width: 8),
                Text(s.t('recommendation'), style: const TextStyle(fontWeight: FontWeight.bold)),
              ]),
              const SizedBox(height: 8),
              Text(d.recommendation, key: const Key('recommendation')),
            ]),
          ),
        ),
        const SizedBox(height: 16),
        Text(s.t('probabilities'), style: Theme.of(context).textTheme.titleMedium),
        for (final e in d.ranked)
          ProbabilityBar(
            label: app.classByCode(e.key)?.name(app.lang) ?? e.key,
            value: e.value,
            highRisk: app.classByCode(e.key)?.isHighRisk ?? false,
            emphasised: e.key == top?.code,
          ),
        const SizedBox(height: 8),
        Text(s.t('howToRead'), style: Theme.of(context).textTheme.bodySmall),
        const SizedBox(height: 16),
        Text('${s.t('modelVersion')}: ${d.modelVersion} · ${d.disclaimer}',
            key: const Key('apiDisclaimer'), style: Theme.of(context).textTheme.bodySmall),
      ]),
    );
  }
}
