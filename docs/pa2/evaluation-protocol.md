# PA2 — Evaluation protocol (fixed 22 December 2026, before PB-06)

Status: proposed by the team; supervisor approval pending (docs/10). Do not change after the first prediction on clinical photos; record any deviation below.

## 7.2 Evaluation protocol, fixed before the experiment

| **Item**                              | **Fixed value**                                                                                                                                                                                                      |
|---------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Question                              | How much high-risk sensitivity is lost when the model gets clinical photos instead of dermatoscopic images?                                                                                                          |
| Data                                  | Fitzpatrick 17k \[7\] and DDI \[9\], used for testing only in PB-06. HAM10000 test split \[3\] (n = 1,431) is the reference. Labels without a clear match to the seven classes are excluded and counted, not merged. |
| Baseline (done, 15 Dec 2026)          | Frozen MobileNetV3 features + logistic regression: balanced accuracy 0.599, macro F1 0.497, high-risk recall 0.746. Same images for both models.                                                                     |
| System under test                     | mnv3l-ham7-v0.1, temperature 0.890, referral threshold 0.35. No tuning on the new data.                                                                                                                              |
| Primary metric                        | High-risk sensitivity of the referral rule, with specificity next to it                                                                                                                                              |
| Secondary metrics                     | AUROC (high vs low risk), balanced accuracy, macro F1, ECE; all for skin types I–III and IV–VI separately                                                                                                            |
| Uncertainty                           | 95 % bootstrap interval, 1,000 resamples; by lesion or patient where an ID exists, otherwise by image, stated as a limitation                                                                                        |
| If data are used for training (PB-09) | New split by lesion or patient made first; seeds 42, 43, 44; test part opened once per model                                                                                                                         |
| Record                                | Commit, seed, split file, date and number of excluded images in ml/reports/\*.json                                                                                                                                   |

## 7.3 Decision rule after PB-06

Proposed by the team before any clinical-photo result is known; to be approved by the supervisor.

| **Sensitivity on clinical photos** | **Action**                                                                                                                    |
|------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|
| ≥ 0.80                             | Keep model and threshold; report results and limits                                                                           |
| 0.60 – 0.79                        | Do PB-09; until it is finished show a stronger warning for phone photos                                                       |
| \< 0.60                            | Hide the class name for phone photos, show only quality advice and referral; state that the aim is not reached for this input |

## 7.4 How the project aim is demonstrated

| **Aim component**     | **Metric and target**                                                                             | **Baseline or reference**             | **Measurement conditions**                                                  |
|-----------------------|---------------------------------------------------------------------------------------------------|---------------------------------------|-----------------------------------------------------------------------------|
| Useful classification | Balanced accuracy above the baseline; high-risk sensitivity ≥ 0.80                                | 0.599; top-1 recall 0.760             | HAM10000 test split, once per model                                         |
| Works on real photos  | Same metrics, reported with CI                                                                    | HAM10000 result                       | Fitzpatrick 17k, DDI; protocol 7.2                                          |
| Fast enough           | Server p95 ≤ 2 s                                                                                  | No earlier system; target from NFR-01 | ≥ 30 requests, 1–3 MB JPEG, 2 vCPU; then phone on 4G                        |
| Understood by users   | ≥ 4 of 5 finish all tasks without help; 5 of 5 say it is not a diagnosis; SUS reported per person | No earlier version; first measurement | Adults, consent, test images only, no own skin photos; n = 5 is descriptive |
| Private               | Deletion, access and location tests pass                                                          | –                                     | TC-11, TC-17…19, TC-35, TC-37                                               |

## Deviations

| Date | Change | Reason |
|---|---|---|
| | | |
