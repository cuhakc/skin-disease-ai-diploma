"""Upload validation and sanitisation (FR-02, backend security table in docs/06).

* only JPEG and PNG (checked by declared type AND by decoding the file);
* size limit enforced while reading;
* EXIF/GPS and other metadata removed by re-encoding the pixels.
"""

import io

from PIL import Image, ImageOps, UnidentifiedImageError

from .errors import ApiError

ALLOWED_TYPES = {"image/jpeg": "JPEG", "image/png": "PNG"}
Image.MAX_IMAGE_PIXELS = 40_000_000  # decompression-bomb guard


def check_declared_type(content_type: str | None) -> None:
    if (content_type or "").split(";")[0].strip().lower() not in ALLOWED_TYPES:
        raise ApiError(415, "unsupported_media_type", "Only JPEG and PNG images are accepted")


def decode_and_sanitise(data: bytes, max_side: int) -> tuple[Image.Image, bytes]:
    """Return (RGB image, clean JPEG bytes without metadata)."""
    if not data:
        raise ApiError(422, "invalid_image", "The uploaded file is empty")
    try:
        with Image.open(io.BytesIO(data)) as probe:
            fmt = probe.format
            probe.verify()
        if fmt not in ALLOWED_TYPES.values():
            raise ApiError(415, "unsupported_media_type", "Only JPEG and PNG images are accepted")
        img = Image.open(io.BytesIO(data))
        img.load()
    except ApiError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ApiError(422, "invalid_image", "The file could not be read as an image") from exc

    img = ImageOps.exif_transpose(img)  # keep visual orientation, then drop EXIF
    img = img.convert("RGB")
    if min(img.size) < 32:
        raise ApiError(422, "invalid_image", "The image is too small (minimum 32x32 pixels)")
    if max(img.size) > max_side:
        img.thumbnail((max_side, max_side))

    clean = Image.new("RGB", img.size)
    clean.paste(img)
    buf = io.BytesIO()
    clean.save(buf, format="JPEG", quality=92)  # no exif= argument -> no metadata
    return clean, buf.getvalue()
