import 'dart:math';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:image/image.dart' as img;
import 'package:skin_ai/util/photo_quality.dart';

Uint8List _jpeg(img.Image i) => Uint8List.fromList(img.encodeJpg(i, quality: 95));

void main() {
  test('dark photo is flagged', () {
    final dark = img.Image(width: 300, height: 200)..clear(img.ColorRgb8(15, 12, 10));
    expect(PhotoQuality.analyze(_jpeg(dark))!.tooDark, isTrue);
  });

  test('textured, bright photo passes; flat photo is flagged as blurry', () {
    final rnd = Random(1);
    final sharp = img.Image(width: 300, height: 200);
    for (final p in sharp) {
      final v = 100 + rnd.nextInt(120);
      p
        ..r = v
        ..g = v
        ..b = v;
    }
    final q = PhotoQuality.analyze(_jpeg(sharp))!;
    expect(q.tooDark, isFalse);
    expect(q.tooBlurry, isFalse);

    final flat = img.Image(width: 300, height: 200)..clear(img.ColorRgb8(180, 150, 140));
    expect(PhotoQuality.analyze(_jpeg(flat))!.tooBlurry, isTrue);
  });

  test('non-image bytes return null', () {
    expect(PhotoQuality.analyze(Uint8List.fromList([1, 2, 3])), isNull);
  });
}
