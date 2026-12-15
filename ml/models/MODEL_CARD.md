# Model card — `skin_mnv3.onnx` (mnv3l-ham7-v0.1)

Owner: Arman Myrzakeldy Uly. Format follows the "model card" idea (intended use, data, metrics, limitations).

| Item | Value |
|------|-------|
| Task | 7-class classification of a skin-lesion image: akiec, bcc, bkl, df, mel, nv, vasc (`config/classes.json`) |
| Intended use | Preliminary **decision support** inside the diploma app: show class probabilities and encourage a specialist visit. Academic, non-commercial. |
| Not intended for | Diagnosis, triage, treatment decisions, use without a clinician, commercial use, children, non-skin images |
| Architecture | MobileNetV3-Large 1.0 (timm `mobilenetv3_large_100.ra_in1k`, ImageNet-pretrained) [4], fine-tuned end to end |
| Input | RGB image resized to 192×192 (bilinear, whole image, no crop), ImageNet mean/std normalisation; tensor name `image`, shape [N, 3, 192, 192] |
| Output | `logits` [N, 7], already divided by temperature 0.890; apply softmax |
| File | `ml/models/skin_mnv3.onnx` (16.83 MB, opset 17), metadata `skin_mnv3.json`, SHA-256 `9ec764d4d197012031af5df1247d00c175502af300e7e28c256c4b8911bbe6ef` |
| Training data | HAM10000 [3], dermatoscopic images, lesion-level split (train 7,153 images) — licence CC BY-NC 4.0 |
| Selection / calibration | Epoch 4 of 10 by validation balanced accuracy; temperature scaling on validation [15] |

## Test results (HAM10000 test split, 1,431 images)

| Metric | Value (95 % CI, bootstrap over lesions) |
|--------|------------------------------------------|
| Balanced accuracy | 0.666 (0.601–0.731) |
| Macro F1 | 0.599 (0.537–0.646) |
| Macro AUROC | 0.897 (0.858–0.930) |
| High-risk recall, top-1 rule | 0.760 (0.693–0.826) |
| High-risk sensitivity / specificity, referral rule t = 0.35 (t chosen on validation) | 0.839 / 0.749 |
| Melanoma recall / precision | 0.566 / 0.337 |
| ECE (top-1) after temperature scaling | 0.017 |
| CPU latency, model only, batch 1 (2-vCPU VM) | median 5.5 ms |

Full tables: `ml/reports/REPORT.md`.

## Limitations and risks

- **Domain shift:** trained and tested only on dermatoscopic images; phone photos are different and are not evaluated (DIP-25). Expect lower performance [14].
- **Skin tone:** no skin-tone labels in HAM10000; few dark-skin images; possible disparity [7], [9].
- **Closed set:** every input is mapped to one of 7 classes, including non-lesion images or other diseases.
- **Melanoma** recall 0.57 with precision 0.34 on the benchmark — the app therefore uses the referral rule and always recommends a specialist.
- Small minority classes (df n=17, vasc n=20, akiec n=46 in test) → wide uncertainty.
- One training run, one seed.

## Ethical notes

Public, de-identified dataset; no user photos were used for training. User photos uploaded to the app are not used for training. Output wording is non-diagnostic in RU/KK/EN (NFR-05).
