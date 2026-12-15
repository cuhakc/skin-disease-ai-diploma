# ML module

Owner: **Arman Myrzakeldy Uly**.

Training and evaluation pipeline for preliminary classification of skin lesions into 7 categories. The product is decision support, **not a diagnosis**. Every number in `reports/` is produced by the scripts below; nothing is written by hand.

Related documents: `docs/04` (Decisions 1 and 5), `docs/08` (evaluation plan), `docs/05` (FR-03, FR-04, NFR-04). Results: [`reports/REPORT.md`](reports/REPORT.md). Model card: [`models/MODEL_CARD.md`](models/MODEL_CARD.md).

## Layout

```
ml/
├── skinai/
│   ├── config.py            # paths, seed, class list from config/classes.json
│   ├── prepare_ham10000.py  # dataset preparation and de-duplication
│   ├── split.py             # lesion-level stratified split
│   ├── data.py              # Dataset + train/eval transforms
│   ├── model.py             # MobileNetV3-Large (timm)
│   ├── metrics.py           # per-class, high-risk, ECE, bootstrap CI, threshold table
│   ├── baseline.py          # frozen features + logistic regression
│   ├── train.py             # fine-tuning, model selection, temperature scaling, test evaluation
│   └── export.py            # ONNX export, parity check, CPU latency
├── splits/                  # committed split files (image_id, lesion_id, label)
├── reports/                 # committed metrics (JSON) and REPORT.md
├── models/                  # exported ONNX model + metadata + model card (committed)
├── tests/                   # pytest
├── notebooks/01_baseline.ipynb   # October skeleton (historical)
├── data/                    # NOT committed: images
└── checkpoints/             # NOT committed: PyTorch checkpoints
```

## Data

| Ref | Dataset | Use now | Licence / terms |
|-----|---------|---------|-----------------|
| [3] | HAM10000: 10,015 dermatoscopic images, 7 categories, 7,470 lesions | Training, validation, test | CC BY-NC 4.0 (Harvard Dataverse doi:10.7910/DVN/DBW86T) — non-commercial |
| [7] | Fitzpatrick 17k | Not used yet; planned for skin-tone evaluation (DIP-25) | CC BY-NC-SA 3.0 |
| [9] | DDI | Not used yet; planned (DIP-25) | access on request |

Source of the files used: Hugging Face mirror `marmal88/skin_cancer` (parquet with original images and metadata). The mirror has 13,354 rows; de-duplication by `image_id` against the original `HAM10000_metadata.csv` leaves exactly the 10,015 original images. The mirror's own split is **not** used because it is not lesion-level.

## Reproduce

```bash
pip install -r ml/requirements.txt
cd ml
# 1. download the parquet files and HAM10000_metadata.csv from the mirror into <dir>, then
python -m skinai.prepare_ham10000 --parquet-dir <dir> --metadata <dir>/HAM10000_metadata.csv
python -m skinai.split                 # reproduces splits/*.csv (seed 42)
python -m skinai.baseline              # ~5 min on 2 CPU cores
python -m skinai.train --epochs 10 --size 192   # ~70 min on 2 CPU cores
python -m skinai.export                # writes models/skin_mnv3.onnx + .json
pytest
```

## Protocol (from docs/08)

- **Split:** lesion-level (`StratifiedGroupKFold` by `lesion_id`, seed 42): train 7,153 / val 1,431 / test 1,431 images. HAM10000 has no patient ID, so two lesions of one patient can be in different subsets (limitation).
- **Selection:** hyper-parameters (baseline C) and the training epoch are chosen on validation; the test split is used once per reported experiment.
- **Imbalance:** class-weighted cross-entropy (weights ∝ 1/√frequency) with label smoothing 0.05; baseline uses `class_weight="balanced"`.
- **Calibration:** temperature scaling fitted on validation logits [15]; the temperature is folded into the exported model.
- **Metrics:** per-class precision, recall, F1, specificity, AUROC; confusion matrix; balanced accuracy; macro F1/AUROC; ECE; high-risk (mel + bcc + akiec) recall and specificity; bootstrap 95 % CI (1,000 resamples of lesions); sensitivity/specificity of the "sum of high-risk probabilities ≥ t" rule.

## Rules

- No fabricated results, metrics or screenshots.
- Each reported number records code commit, seed, split file and date (`reports/*.json`).
- Do not commit images or personal data. The exported model is committed (≈17 MB) so the demo is reproducible; PyTorch checkpoints are not.
