"""Prepare HAM10000 [3] for training.

Source used: the Hugging Face mirror `marmal88/skin_cancer` (parquet files with
image bytes and the original HAM10000 metadata). The mirror contains more rows
than the 10,015 original images, so rows are de-duplicated by `image_id` and
checked against the original `HAM10000_metadata.csv`. The mirror's own
train/validation/test split is NOT used, because it is not lesion-level.

Output (git-ignored):
  ml/data/ham10000/images/<image_id>.jpg   resized to 320x240 (aspect kept, JPEG q95)
  ml/data/ham10000/metadata.csv            image_id, lesion_id, label, dx_type, age, sex, localization

Usage:
  python -m skinai.prepare_ham10000 --parquet-dir /path/to/parquet --metadata /path/to/HAM10000_metadata.csv
"""

import argparse
import io
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from PIL import Image

from .config import CLASSES, DATA_DIR

OUT_SIZE = (320, 240)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet-dir", type=Path, required=True)
    ap.add_argument("--metadata", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=DATA_DIR / "ham10000")
    args = ap.parse_args()

    img_dir = args.out / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    original = pd.read_csv(args.metadata)
    known = set(original["image_id"])

    seen: set[str] = set()
    rows_total = 0
    for f in sorted(args.parquet_dir.glob("*.parquet")):
        pf = pq.ParquetFile(f)
        for batch in pf.iter_batches(batch_size=256, columns=["image", "image_id"]):
            for rec in batch.to_pylist():
                rows_total += 1
                iid = rec["image_id"]
                if iid in seen or iid not in known:
                    continue
                seen.add(iid)
                target = img_dir / f"{iid}.jpg"
                if not target.exists():
                    img = Image.open(io.BytesIO(rec["image"]["bytes"])).convert("RGB")
                    img = img.resize(OUT_SIZE, Image.BILINEAR) if img.size != OUT_SIZE else img
                    img.save(target, quality=95)

    meta = original[original["image_id"].isin(seen)].copy()
    meta = meta.rename(columns={"dx": "label"})
    assert set(meta["label"]) <= set(CLASSES), set(meta["label"]) - set(CLASSES)
    meta = meta[["image_id", "lesion_id", "label", "dx_type", "age", "sex", "localization"]]
    meta.to_csv(args.out / "metadata.csv", index=False)
    print(f"parquet rows read: {rows_total}; unique images kept: {len(seen)}; "
          f"original metadata rows: {len(original)}; lesions: {meta['lesion_id'].nunique()}")
    print(meta["label"].value_counts().to_string())


if __name__ == "__main__":
    main()
