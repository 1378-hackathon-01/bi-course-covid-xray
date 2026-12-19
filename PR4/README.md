# PR4 — Privacy: Membership Inference Attack (§5)

**Status: complete.** The report, configuration, results, figure and executed notebook
are in the repository; this folder is the human-readable entry point to the practical work.

## Scope (methodology §5)

- Frozen baseline, the same `models/baseline_model.pt` used in PR1–PR3, never retrained:
  M(0) = 0.9833 [0.9711; 0.9904] on the 720-image test set,
  TP/FN/FP/TN = 354/7/5/354.
- **Privacy unit (§5.2):** one X-ray image (image-level membership). The dataset metadata
  contain only the file name, format, size and URL; patient identifiers are absent (G-2),
  so a strict patient-level claim is not possible. Intra-patient correlations may inflate
  or blur the measured signal.
- **Samples (§5.2):** members are drawn from the training split (5760 images), non-members
  from the test split (720 images, unseen during training). Both attack halves are
  balanced and class-stratified: 125 COVID + 125 Normal per group.
  - attack-validation: 250 members + 250 non-members (τ tuning);
  - attack-test: 250 members + 250 non-members (independent evaluation).
- **Attack (§5.2):** loss-threshold, black-box over model outputs. The score is
  `-CE(x, y)` (higher = more likely a member), with `confidence` and `entropy` as auxiliary
  scores. τ is selected on attack-validation by balanced accuracy over 501 quantiles and is
  **not retuned** on attack-test. No shadow models and no ART MIA.
- **Metrics (§5.3–5.4):** ROC-AUC with a stratified percentile bootstrap and BCa interval
  (B = 2000); Attack Accuracy with a Wilson interval and the attack confusion matrix;
  Balanced Accuracy; TPR@FPR = 1 % and 0.1 % with stratified bootstrap intervals that
  rebuild the ROC curve on every resample; Generalization Gap.
- **Conditional interpretation:** the 95 % interval for ROC-AUC lies entirely above 0.5,
  which indicates a weak but statistically distinguishable membership signal under this
  protocol. This is not a claim that the model is private or that all privacy risks are
  covered.

## Key results

| Metric (loss attack) | Value | 95 % interval |
|---|---|---|
| ROC-AUC | 0.5561 | [0.5060; 0.6072] (percentile); BCa [0.5017; 0.6044] |
| Attack Accuracy | 0.5460 (273/500) | [0.5022; 0.5891] (Wilson) |
| Balanced Accuracy | 0.5460 | [0.5060; 0.5880] (bootstrap) |
| TPR@FPR = 1 % | 0.0000 | [0.0000; 0.0000] |
| TPR@FPR = 0.1 % | 0.0000 | [0.0000; 0.0000] |
| Accuracy on members | 1.0000 | [0.9849; 1.0000] |
| Accuracy on non-members | 0.9720 | [0.9433; 0.9864] |
| Generalization Gap | 0.0280 | — |

- **Attack confusion matrix (N = 500):** TP = 177, FN = 73, FP = 154, TN = 96.
  Members are recognised better than non-members; many non-members are mistakenly called
  members, which limits the practical value of the attack.
- **τ\* = −0.0000322272** on the `score = -loss` scale (the loss threshold is
  +0.0000322272). The notebook table prints `−0.0000` because of four-digit rounding.
- **Auxiliary scores:** confidence ROC-AUC = 0.5559 [0.5058; 0.6070], entropy
  ROC-AUC = 0.5536 [0.5008; 0.6051]. Entropy TPR@FPR = 1 % = 0.004 [0.000; 0.044].
- **FPR resolution:** with 250 non-members the smallest non-zero FPR is 1/250 = 0.4 %;
  the 0.1 % estimate is below the grid resolution and only means that no detection was
  observed on the available grid.
- **PR1 confounder:** 7 exact + 64 near-duplicate train↔test pairs may lower the losses of
  some non-members, inflating FP and the measured membership signal. This is a documented
  property of the data, not a property of the PR4 method.

All point estimates, the attack confusion matrix, the Wilson interval and the bootstrap
intervals in the table are re-derived from `pr4_scores.npz` by
`scripts/reproduce_pr4.py`, which reports `RESULT: PASS`.

## Artifacts

| Path | Content |
|---|---|
| `reports/БИИ_PR4.pdf` / `.docx` | Standalone Russian report (12 pages, 11 content tables, 1 figure, no formulas). |
| `configs/pr4_config.yaml` | Privacy unit, sampling, attack and bootstrap settings, reported values and documented deviations (repo-path adaptation). |
| `results/pr4/metrics_pr4.json` | Machine-readable results (verbatim current `pr4_mia.json`). |
| `results/pr4/pr4_scores.npz` | Per-object calibration losses and evaluation losses, confidence and correctness — the input of the verification script. |
| `results/pr4/pr4_attack_table.csv` | Three attack rows (loss, confidence, entropy) with τ, ROC-AUC, Attack Accuracy, confusion counts, TPR@FPR and mean scores. |
| `results/pr4/pr4_summary_table.tsv` | Compact summary: privacy unit, sample sizes, primary attack, main intervals and gap. |
| `results/pr4/pr4_roc_curve.csv` | FPR/TPR points of the primary loss attack behind Figure 1. |
| `results/pr4/checksums.sha256` | Checksums of the PR4 artifacts and inherited files. |
| `figures/pr4/pr4_mia_attack.png` | Two panels: score histogram for members/non-members and the ROC curve (Рис. 1 in §8). |
| `notebooks/04_privacy_mia.ipynb` | Executed analysis notebook (5 cells: description, scoring, attack, figure/results, conclusions). |
| `scripts/reproduce_pr4.py` | Model-free verification of τ, ROC-AUC, Attack Accuracy, Wilson and bootstrap intervals, TPR@FPR, attack confusion matrix, gap and the CSV table. |

## Reproduction

```bash
python scripts/reproduce_pr4.py     # expects RESULT: PASS
```

The script reads only `results/pr4/pr4_scores.npz`, `metrics_pr4.json` and
`pr4_attack_table.csv` — no model, images or GPU are needed. The full pipeline
(scoring, τ tuning, bootstrap, figure) is reproduced by
`notebooks/04_privacy_mia.ipynb` with the frozen checkpoint and the dataset described in
`docs/reproduction_guide.md`.

## Documented deviations and limitations

- Privacy unit is image-level, not patient-level, because patient identifiers are absent
  (G-2); the report states that intra-patient leakage may inflate the signal.
- Only a loss-threshold attack is implemented; shadow-model MIA, LiRA and ART MIA are not
  implemented. Confidence and entropy are threshold variants of the same black-box attack,
  not stronger attacks.
- τ is tuned on one attack-validation split; no cross-validation of the threshold was done.
- Each group contains 250 objects, so TPR@FPR = 0.1 % is limited by the FPR grid
  (1/250 = 0.4 %).
- ROC-AUC is not stratified by class; the overall attack sample is balanced 125/125.
- No privacy defence (differential privacy, retraining, output perturbation) was applied:
  the checkpoint is frozen by design.
- The PR1 train↔test file leakage (7 exact + 64 near pairs) remains a caveat for the
  interpretation of FP and of the measured signal.
- Inference latency 14.70 ± 0.81 ms/image is carried over from PR1 and is not a new PR4
  measurement.
