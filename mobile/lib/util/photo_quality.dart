import 'dart:typed_data';

import 'package:image/image.dart' as img;

/// Client-side photo checks shown as warnings on the capture screen (docs/07, Screen 2).
///
/// Thresholds are heuristic starting values, not validated cut-offs:
/// mean luminance < 50 (0..255) is "too dark"; variance of the Laplacian on a
/// 256-px grey copy < 40 is "too blurry". They only warn, never block upload.
class PhotoQuality {
  final double meanLuminance;
  final double sharpness;

  const PhotoQuality(this.meanLuminance, this.sharpness);

  static const darkThreshold = 50.0;
  static const blurThreshold = 40.0;

  bool get tooDark => meanLuminance < darkThreshold;
  bool get tooBlurry => sharpness < blurThreshold;

  static PhotoQuality? analyze(Uint8List bytes) {
    final decoded = img.decodeImage(bytes);
    if (decoded == null) return null;
    final small = img.grayscale(img.copyResize(decoded, width: 256));
    final w = small.width, h = small.height;
    final lum = List<double>.filled(w * h, 0);
    var sum = 0.0;
    for (var y = 0; y < h; y++) {
      for (var x = 0; x < w; x++) {
        final v = small.getPixel(x, y).r.toDouble();
        lum[y * w + x] = v;
        sum += v;
      }
    }
    final mean = sum / (w * h);
    var lapSum = 0.0, lapSq = 0.0, n = 0;
    for (var y = 1; y < h - 1; y++) {
      for (var x = 1; x < w - 1; x++) {
        final c = lum[y * w + x];
        final l = lum[y * w + x - 1] + lum[y * w + x + 1] + lum[(y - 1) * w + x] + lum[(y + 1) * w + x] - 4 * c;
        lapSum += l;
        lapSq += l * l;
        n++;
      }
    }
    final lapMean = lapSum / n;
    return PhotoQuality(mean, lapSq / n - lapMean * lapMean);
  }
}
