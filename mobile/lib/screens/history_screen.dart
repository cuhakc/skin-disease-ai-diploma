import 'package:intl/intl.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../state/app_state.dart';
import 'errors.dart';
import 'result_screen.dart';

/// Screen 4 (docs/07): the user's own history (FR-05).
class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => HistoryScreenState();
}

class HistoryScreenState extends State<HistoryScreen> {
  List<Diagnosis>? _items;
  String? _error;

  @override
  void initState() {
    super.initState();
    reload();
  }

  Future<void> reload() async {
    final app = context.read<AppState>();
    try {
      final items = await app.api.history();
      if (mounted) {
        setState(() {
          _items = items;
          _error = null;
        });
      }
    } catch (e) {
      if (e is ApiException && e.isUnauthorized) {
        await app.handleUnauthorized();
        return;
      }
      if (mounted) setState(() => _error = describeError(e, app.s));
    }
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppState>();
    final s = app.s;
    if (_error != null) {
      return Center(
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Text(_error!, textAlign: TextAlign.center),
          const SizedBox(height: 12),
          FilledButton(onPressed: reload, child: Text(s.t('retry'))),
        ]),
      );
    }
    if (_items == null) return const Center(child: CircularProgressIndicator());
    return RefreshIndicator(
      onRefresh: reload,
      child: _items!.isEmpty
          ? ListView(children: [
              const SizedBox(height: 120),
              Center(child: Text(s.t('historyEmpty'), key: const Key('historyEmpty'))),
            ])
          : ListView.separated(
              itemCount: _items!.length,
              separatorBuilder: (_, _) => const Divider(height: 1),
              itemBuilder: (_, i) {
                final d = _items![i];
                final cls = d.predictedClass;
                return ListTile(
                  key: Key('history-${d.id}'),
                  leading: ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: SizedBox(
                      width: 56,
                      height: 56,
                      child: Image.network(app.api.imageUrl(d.id),
                          headers: app.api.authHeaders,
                          fit: BoxFit.cover,
                          errorBuilder: (_, _, _) => const Icon(Icons.image_outlined)),
                    ),
                  ),
                  title: Text(cls?.name(app.lang) ?? '—', maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Text(
                      '${DateFormat.yMMMd(app.lang).add_Hm().format(d.createdAt.toLocal())} · '
                      '${(d.confidence * 100).toStringAsFixed(0)}%'),
                  trailing: cls != null && cls.isHighRisk
                      ? Icon(Icons.warning_amber_rounded, color: Theme.of(context).colorScheme.error)
                      : const Icon(Icons.chevron_right),
                  onTap: () async {
                    final deleted = await Navigator.of(context).push<bool>(MaterialPageRoute(
                      builder: (_) => ResultScreen(diagnosis: d, fromHistory: true),
                    ));
                    if (deleted == true) reload();
                  },
                );
              },
            ),
    );
  }
}
