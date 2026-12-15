import 'dart:typed_data';

import 'package:image_picker/image_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:provider/provider.dart';

import '../api/api_client.dart';
import '../config.dart';
import '../state/app_state.dart';
import '../util/photo_quality.dart';
import '../widgets/common.dart';
import 'errors.dart';
import 'result_screen.dart';

/// Screen 2 (docs/07): capture or pick a photo, check quality, upload (FR-02, FR-03).
class CaptureScreen extends StatefulWidget {
  final ImagePicker? picker;
  const CaptureScreen({super.key, this.picker});

  @override
  State<CaptureScreen> createState() => _CaptureScreenState();
}

class _CaptureScreenState extends State<CaptureScreen> {
  late final ImagePicker _picker = widget.picker ?? ImagePicker();
  Uint8List? _bytes;
  String _name = 'photo.jpg';
  String _mime = 'image/jpeg';
  PhotoQuality? _quality;
  bool _busy = false;
  String? _error;

  Future<void> _pick(ImageSource source) async {
    final file = await _picker.pickImage(source: source, maxWidth: 2048, maxHeight: 2048, imageQuality: 90);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    final lower = file.name.toLowerCase();
    setState(() {
      _bytes = bytes;
      _name = file.name;
      _mime = lower.endsWith('.png') ? 'image/png' : 'image/jpeg';
      _quality = PhotoQuality.analyze(bytes);
      _error = bytes.length > AppConfig.maxUploadBytes ? context.read<AppState>().s.t('tooLarge') : null;
    });
  }

  Future<void> _analyze() async {
    final app = context.read<AppState>();
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final result = await app.api.analyze(_bytes!, _name, _mime);
      if (!mounted) return;
      await Navigator.of(context).push(MaterialPageRoute<bool>(
        builder: (_) => ResultScreen(diagnosis: result, imageBytes: _bytes),
      ));
      if (mounted) setState(() => _bytes = null);
    } catch (e) {
      if (e is ApiException && e.isUnauthorized) {
        await app.handleUnauthorized();
        return;
      }
      if (mounted) setState(() => _error = describeError(e, app.s));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = context.watch<AppState>().s;
    final tooLarge = (_bytes?.length ?? 0) > AppConfig.maxUploadBytes;
    return ListView(padding: const EdgeInsets.all(20), children: [
      Text(s.t('captureTitle'), style: Theme.of(context).textTheme.titleLarge),
      const SizedBox(height: 12),
      if (_bytes == null)
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(s.t('tipsTitle'), style: const TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              for (final k in ['tip1', 'tip2', 'tip3'])
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 3),
                  child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    const Icon(Icons.check_circle_outline, size: 18),
                    const SizedBox(width: 8),
                    Expanded(child: Text(s.t(k))),
                  ]),
                ),
            ]),
          ),
        )
      else
        ClipRRect(
          borderRadius: BorderRadius.circular(12),
          child: AspectRatio(aspectRatio: 4 / 3, child: Image.memory(_bytes!, key: const Key('preview'), fit: BoxFit.cover)),
        ),
      if (_quality != null && _quality!.tooDark) _Warning(s.t('tooDark')),
      if (_quality != null && !_quality!.tooDark && _quality!.tooBlurry) _Warning(s.t('tooBlurry')),
      const SizedBox(height: 16),
      Row(children: [
        Expanded(
          child: OutlinedButton.icon(
            key: const Key('camera'),
            onPressed: _busy ? null : () => _pick(ImageSource.camera),
            icon: const Icon(Icons.photo_camera_outlined),
            label: Text(s.t('takePhoto')),
            style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(48)),
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: OutlinedButton.icon(
            key: const Key('gallery'),
            onPressed: _busy ? null : () => _pick(ImageSource.gallery),
            icon: const Icon(Icons.photo_library_outlined),
            label: Text(s.t('pickGallery')),
            style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(48)),
          ),
        ),
      ]),
      const SizedBox(height: 12),
      Row(children: [
        const Icon(Icons.lock_outline, size: 16),
        const SizedBox(width: 6),
        Expanded(child: Text(s.t('uploadReminder'), style: Theme.of(context).textTheme.bodySmall)),
      ]),
      if (_error != null) ...[
        const SizedBox(height: 8),
        Text(_error!, key: const Key('captureError'), style: TextStyle(color: Theme.of(context).colorScheme.error)),
      ],
      const SizedBox(height: 16),
      FilledButton(
        key: const Key('analyze'),
        onPressed: _bytes == null || _busy || tooLarge ? null : _analyze,
        style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(52)),
        child: _busy
            ? Row(mainAxisSize: MainAxisSize.min, children: [
                const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2)),
                const SizedBox(width: 12),
                Text(s.t('analyzing')),
              ])
            : Text(s.t('continue')),
      ),
      const SizedBox(height: 16),
      DisclaimerBanner(s.t('shortDisclaimer')),
    ]);
  }
}

class _Warning extends StatelessWidget {
  final String text;
  const _Warning(this.text);

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 10),
        child: Row(children: [
          Icon(Icons.warning_amber_rounded, color: Theme.of(context).colorScheme.error),
          const SizedBox(width: 8),
          Expanded(child: Text(text, key: const Key('qualityWarning'))),
        ]),
      );
}
