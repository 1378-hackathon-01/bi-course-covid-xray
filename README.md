# Trusted AI Practical Cycle — COVID-19 X-ray Classifier (БИИ Course)

Binary chest X-ray classification (COVID / Normal) with a **frozen ResNet-18 baseline**,
studied through the practical cycle of the course
«Безопасность и доверенность систем искусственного интеллекта»
(*Security and Trustworthiness of Artificial Intelligence Systems*).

This repository contains the **completed preliminary stage** (methodology §1),
**Practical Work №1 — Data Quality Investigation** (methodology §2),
**Practical Work №2 — Corruption Robustness** (methodology §3),
**Practical Work №3 — Adversarial Robustness** (methodology §4) and
**Practical Work №4 — Privacy: Membership Inference** (methodology §5).

---

## 1. Project title

**Trusted AI Practical Cycle — COVID-19 X-ray Classifier**:
a reproducible audit of a medical imaging model — from the baseline experiment
to a quantitative data-quality profile.

## 2. Course information

| Item | Value |
|---|---|
| Course | «Безопасность и доверенность систем искусственного интеллекта» (БИИ), master's programme |
| Instructor | Новикова Е.С. |
| Group | 1378 |
| Students | Панов А. Ю., Семенов М. Д., Ханна М. Н. |

## 3. Overview

The practical cycle studies the trustworthiness of one model on one dataset:
data quality (PR1), robustness to natural corruptions (PR2), adversarial robustness (PR3)
and privacy (PR4). The baseline is trained once and then **frozen** — every subsequent
experiment loads the same checkpoint, so all differences in measured properties are
attributable to the studied effect rather than to retraining.

**What is included now**

1. **Preliminary stage (§1)** — seven foundation steps: analytical task and application
   context, dataset description, input/output modalities, train/validation/test splits,
   architecture and baseline training, primary quality metric, and full fixation of the
   experimental parameters (seed, splits, library versions, checkpoint).
2. **PR1 (§2)** — a quantitative, multidimensional data-quality profile: completeness,
   validity, uniqueness, train↔test leakage, balance, label quality (Confident Learning),
   representativeness (MMD + C2ST) and image anomalies (BRISQUE, NIQE, blur, borders).
3. **PR2 (§3)** — corruption robustness of the frozen model: four corruption types
   (Gaussian noise, Poisson noise, Gaussian blur, JPEG) at five non-zero severity
   levels, robustness curves R(s) with 95 % intervals, ΔM(s), R_rel(s) and R-AUC
   with percentile/BCa bootstrap intervals.
4. **PR3 (§4)** — adversarial robustness under an explicit white-box threat model:
   FGSM and PGD-10 on the ε grid {1, 2, 4, 8, 16}/255, ASR computed over clean-correct
   objects, Robust Accuracy, Validity Rate, L₂/L∞ magnitudes, R-AUC_ε, a multi-seed
   check and an independent APGD-CE sanity check.
5. **PR4 (§5)** — privacy leakage via a membership inference attack: image-level privacy
   unit (patient identifiers absent, G-2), balanced and class-stratified member/non-member
   samples (250 + 250 for τ tuning, 250 + 250 for evaluation), a loss-threshold attack with
   τ fixed on a separate validation half, ROC-AUC with stratified bootstrap and BCa
   intervals, Attack Accuracy with a Wilson interval and confusion matrix, TPR@FPR = 1 %
   and 0.1 %, and the Generalization Gap.

**What is not included (yet):** the final consolidated report. Its folder exists as a
placeholder so that future work does not require renaming or moving any file. The dataset
itself, the course PDFs and the original demo application are **not** redistributed here.

## 4. Repository structure

```
BI-COURSE-REPO/
├── .github/workflows/ci.yml        # GitHub Actions: smoke tests on push/PR
├── .gitattributes                  # Git LFS rules (*.pth, *.pt, ...)
├── .gitignore                      # Python / Jupyter / OS / internal notes
├── LICENSE                         # MIT (code only; dataset has its own terms)
├── README.md                       # this file (English)
├── README.ru.md                    # Russian mirror
├── CITATION.cff                    # machine-readable citation metadata
├── CHANGELOG.md                    # version history (Keep a Changelog)
├── requirements.txt                # pinned library versions
├── environment.yml                 # conda environment (Python 3.13)
├── Makefile                        # install / reproduce / test / clean
├── docs/                           # documentation index, syllabus, reproduction guide
├── data/                           # dataset instructions (data itself is NOT committed)
├── models/                         # baseline_model.pt (Git LFS) + model card
├── src/                            # reusable code: data, models, utilities
│   ├── data/                       # dataset listing/loading + transforms
│   ├── models/                     # ResNet-18 architecture + frozen loader
│   └── utils/                      # seed, metrics (Wilson/bootstrap), I/O helpers
├── notebooks/                      # 00_train_baseline.ipynb, 01_data_quality.ipynb,
│                                   # 02_corruption_robustness.ipynb, 03_adversarial_robustness.ipynb,
│                                   # 04_privacy_mia.ipynb
├── configs/                        # preliminary_config.yaml, pr1_config.yaml, pr2_config.yaml,
│                                   # pr3_config.yaml, pr4_config.yaml
├── results/
│   ├── preliminary/                # metrics.json, training_history.json, split_indices.json, latency
│   ├── pr1/                        # metrics_pr1.json, quality_profile.csv, label_inspection.csv, ...
│   ├── pr2/                        # metrics_pr2.json, summary_table.tsv, rauc.csv, correctness.pkl
│   ├── pr3/                        # metrics_pr3.json, attack table, R-AUC, validity, masks
│   └── pr4/                        # metrics_pr4.json, scores, attack table, ROC curve, summary
├── reports/                        # БИИ_preliminary (+ simple), БИИ_PR1, БИИ_PR2, БИИ_PR3 and БИИ_PR4 (pdf|docx)
├── figures/                        # preliminary/ (empty), pr1/, pr2/, pr3/ and pr4/ (300-dpi PNGs)
├── scripts/                        # reproduce_preliminary.py, reproduce_pr1/2/3/4.py, latency tool
├── tests/                          # pytest smoke tests (data, model, metrics)
├── PR2/                            # PR2 description (complete)
├── PR3/                            # PR3 description (complete)
├── PR4/                            # PR4 description (complete)
└── final_report/                   # placeholder: consolidated report (TODO after PR4)
```

## 5. Key results

**Baseline (preliminary stage).** ResNet-18 with ImageNet initialisation, all layers
frozen except `layer4` and the head (`Dropout(0.5) + Linear(512→2)`); 20 training epochs,
best epoch 15 (validation accuracy 0.9917). On the unmodified test set (720 images,
361 COVID / 359 Normal):

| Metric | Value |
|---|---|
| Accuracy **M(0)** | **0.9833** |
| 95% CI (Wilson) | **[0.9711; 0.9904]** |
| Confusion matrix | **TP 354 / FN 7 / FP 5 / TN 354** |
| Inference latency (CPU, batch 1) | 14.70 ± 0.81 ms per image |

**PR1 (data quality).** Main findings with 95% confidence intervals:

| Property | Result |
|---|---|
| Completeness | 0 unreadable files out of 7200 (0.0000% [0.0000; 0.0005]) |
| Validity | 100% grayscale, no image below 128 px on the short side |
| Exact duplicates (MD5) | 46 files = 0.6389% [0.0048; 0.0085] (34 groups) |
| Near duplicates (phash + pixel verification) | 262 files = 3.6389% [0.0323; 0.0410] (199 clusters) |
| Train↔test leakage | **7 exact + 64 near pairs** (0.12% and 1.11% of |train|) |
| Balance (test) | 361 / 359, imbalance ratio 0.9945, entropy 0.6931 |
| Label errors (cleanlab, 5-fold CV) | train 0/5760; test 3/720 = 0.4167% [0.0014; 0.0122] |
| Distribution shift | MMD² = −0.000392, permutation p = 0.705; C2ST AUC = 0.4885 [0.4640; 0.5139] → **no shift** |
| Image quality means | NIQE COVID 6.52 [6.31; 6.76] / Normal 5.91 [5.80; 6.02]; BRISQUE 29.06 / 29.73 |
| Anomalies | NIQE outliers 2.22% [0.61; 7.74]%; excessively blurred 2.50% [2.16; 2.89]% |

**PR2 (corruption robustness).** R-AUC of the frozen model per corruption
(4 types × 5 non-zero severity levels, `0 = s0 < s1 < … < s5`):

| Corruption | R-AUC | 95% CI (percentile) | 95% CI (BCa) | Rank |
|---|---|---|---|---|
| JPEG compression | 0.8218 | [0.8017; 0.8404] | [0.8012; 0.8381] | 1 |
| Gaussian blur | 0.7876 | [0.7699; 0.8036] | [0.7698; 0.8039] | 2 |
| Gaussian noise | 0.6252 | [0.5958; 0.6527] | [0.5959; 0.6515] | 3 |
| Poisson noise | 0.5600 | [0.5266; 0.5913] | [0.5269; 0.5920] | 4 |

The first statistically significant drop (paired-bootstrap 95 % CI of ΔM excludes 0)
occurs at the lowest level for Gaussian noise (σ = 0.005, R = 0.8181,
ΔM = 0.1653 [0.1375; 0.1944]), Poisson noise (λ = 2048, R = 0.5472,
ΔM = 0.4361 [0.4014; 0.4750]), blur (σ_px = 1, R = 0.9611, ΔM = 0.0222
[0.0083; 0.0375]) and JPEG (q = 90, R = 0.9694, ΔM = 0.0139 [0.0027; 0.0278]).
Collapse (R(s) < 0.55) is reached at σ ≥ 0.02, λ ≤ 2048, σ_px ≥ 3.5 and q = 15.

**PR3 (adversarial robustness, white-box L∞).** The same frozen model on a deterministic
200-image subset (100 COVID / 100 Normal, 197 clean-correct):

| Attack | ε, /255 | FR = ASR [95 % CI] | Robust accuracy [95 % CI] | R-AUC_ε [95 % CI] |
|---|---:|---|---|---|
| PGD-10 | 1–8 | 1.000 [0.981; 1.000] | 0.000 [0.000; 0.019] | 0.0320 [0.0303; 0.0348] |
| PGD-10 | 16 | 0.995 [0.972; 0.999] | 0.005 [0.001; 0.028] | — |
| FGSM | 1 | 0.558 [0.489; 0.626] | 0.435 [0.368; 0.504] | 0.5111 [0.4497; 0.5798] |
| FGSM | 2–16 | 0.503 [0.433; 0.572] | 0.500 [0.431; 0.569] | — |

PGD-10 already breaks all 197 clean-correct images at ε = 1/255. FGSM saturates at
ε ≥ 2/255; its plateau RA = 0.500 is the random-guessing level on a balanced subset, not
evidence of robustness. The ★ next to FGSM in the report marks the higher measured R-AUC_ε
only. The multi-seed PGD series (42/43/44) gives FR = 1.000 with zero variance, and the
independent APGD-CE check (20 images, ε = 8/255) gives FR = 1.000 [0.839; 1.000] and
RA = 0.000 [0.000; 0.161] — no sign of gradient masking. All 2000 generated adversarial
examples are valid (Validity Rate = 1.000; maximum L∞ = 0.06275).

**PR4 (privacy, membership inference).** The same frozen model; members from train,
non-members from test; 250 + 250 objects for τ tuning and 250 + 250 for evaluation,
125 COVID / 125 Normal in every group:

| Metric (loss attack) | Value | 95% CI |
|---|---|---|
| ROC-AUC | 0.5561 | [0.5060; 0.6072]; BCa [0.5017; 0.6044] |
| Attack Accuracy | 0.5460 (273/500) | [0.5022; 0.5891] (Wilson) |
| TPR@FPR = 1 % / 0.1 % | 0.0000 / 0.0000 | [0.0000; 0.0000] / [0.0000; 0.0000] |
| Generalization Gap | 0.0280 | — |

The attack confusion matrix is TP = 177, FN = 73, FP = 154, TN = 96. The ROC-AUC
interval lies entirely above 0.5, so a weak but statistically distinguishable membership
signal is observed; the point estimate is only slightly above chance. At FPR = 1 % and
0.1 % no members are detected, and the 0.1 % estimate is below the FPR grid resolution
(1/250 = 0.4 %). τ\* = −0.0000322272 on the `score = -loss` scale. The confidence and
entropy variants give ROC-AUC 0.5559 [0.5058; 0.6070] and 0.5536 [0.5008; 0.6051].
Image-level membership is a documented limitation: patient identifiers are absent, so
intra-patient leakage may inflate the signal; the 7 + 64 train↔test pairs from PR1 are an
additional confounder for FP and for the measured effect.

**What these results mean.** The dataset is balanced and representative (no distribution
shift, negligible label noise), which makes Accuracy a valid primary metric and justifies
measuring robustness curves on this test set. Within the fixed white-box threat model,
PR3 shows that the model does not retain correct predictions under small L∞ perturbations:
the smallest budget ε = 1/255 is sufficient for a complete PGD failure on the subset.
This is a conditional statement about the measured attacks, not a claim about clinical
safety or about other threat models. At the same time, 3.64% pixel-confirmed near
duplicates and 7 + 64 train↔test pairs constitute a real file-level leakage: some test
images have near-identical twins in the training set. This property is documented and
carried into the interpretation of PR2–PR4 (it may slightly inflate robustness and
membership-inference signals); it is **not** claimed to be solved here. PR4 adds a
complementary privacy result: the measured membership signal is weak (ROC-AUC 0.5561
[0.5060; 0.6072]) and the attack does not detect members at FPR = 1 % or 0.1 %, but the
interval excludes 0.5. This conclusion is limited to image-level membership, the
loss-threshold attack and the fixed 250/250 samples; it does not cover patient-level
privacy or stronger attacks.

## 6. Quickstart

```bash
git clone https://github.com/minaNabil96/bi-course-covid-xray.git
cd bi-course-covid-xray
git lfs pull                       # fetch models/baseline_model.pt

python -m pip install -r requirements.txt

# Put the dataset into data/raw/{COVID,Normal} (see data/README.md), then:
python scripts/reproduce_preliminary.py   # reproduces M(0) = 0.9833
python scripts/reproduce_pr1.py           # reproduces PR1 core metrics
python scripts/reproduce_pr2.py           # reproduces PR2 R(s), ΔM and R-AUC (no model needed)
python scripts/reproduce_pr3.py           # reproduces PR3 FR/RA, Wilson CIs and R-AUC_ε (no model needed)
python scripts/reproduce_pr4.py           # reproduces PR4 AUC, Attack Accuracy, TPR@FPR and gap (no model needed)
```

Requirements: Python 3.13, Git LFS, ~50 MB of disk for the checkpoint (plus the dataset).
All reported numbers were obtained on CPU/GPU as documented; inference also works on CPU
(≈14.7 ms per image).

## 7. Reproduction guide

See [`docs/reproduction_guide.md`](docs/reproduction_guide.md) for the full step-by-step
procedure: prerequisites, LFS clone, dataset acquisition, checkpoint SHA-256 verification,
reproduction of the baseline metric, of the PR1 analysis, of the PR2 robustness
metrics, of the PR3 adversarial-robustness metrics and of the PR4 privacy metrics, and
verification against the stored `results/` artifacts. A condensed version:

1. Install dependencies from `requirements.txt`.
2. Download the dataset and build `data/raw/{COVID,Normal}` (3600 images per class).
3. Apply the exact splits from `results/preliminary/split_indices.json`.
4. Load `models/baseline_model.pt` and confirm M(0) = 0.9833 [0.9711; 0.9904].
5. Run `scripts/reproduce_pr1.py` and compare with `results/pr1/metrics_pr1.json`.
6. Run `scripts/reproduce_pr2.py` and compare with `results/pr2/summary_table.tsv`
   and `results/pr2/rauc.csv`; the full curve with bootstrap intervals is reproduced
   by `notebooks/02_corruption_robustness.ipynb` (needs the checkpoint and the dataset).
7. Run `scripts/reproduce_pr3.py` and compare with `results/pr3/`; the attack pipeline,
   bootstrap bands and figures are reproduced by
   `notebooks/03_adversarial_robustness.ipynb` (needs the checkpoint, the dataset and a GPU).
8. Run `scripts/reproduce_pr4.py` and compare with `results/pr4/`; the scoring, τ tuning,
   bootstrap and figure are reproduced by `notebooks/04_privacy_mia.ipynb` (needs the
   checkpoint and the dataset).

## 8. Datasets

The dataset is **not** committed to this repository. Source, version, license and
download instructions are in [`data/README.md`](data/README.md):
Kaggle *COVID-19 Radiography Database* v4 (with a mirror used for byte-level
reproducibility), binary subset of 2 × 3600 chest X-ray images. The dataset is distributed
under its own terms (license label «Data files © Original Authors»); users must comply with
them. The MIT license of this repository applies to the code only.

## 9. License

- **Code and documentation:** MIT — see [`LICENSE`](LICENSE).
- **Dataset:** separate terms; not redistributed here (see `data/README.md`).
- **Reports and figures:** produced by the authors and distributed with the repository
  under the same MIT terms unless stated otherwise.

## 10. Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). GitHub renders a
«Cite this repository» button from it. Replace the placeholder URL with your repository
address after publishing.

## 11. Changelog

Version history follows *Keep a Changelog* — see [`CHANGELOG.md`](CHANGELOG.md).
Current version: **1.3.0** (preliminary stage + PR1 + PR2 + PR3 + PR4).

## 12. Roadmap

| Stage | Topic | Status |
|---|---|---|
| Preliminary | Baseline model, dataset, splits, primary metric, fixation | **done** |
| PR1 | Data quality investigation (§2) | **done** |
| PR2 | Robustness to natural corruptions (noise, blur, JPEG), R(s), R-AUC | **done** — `PR2/` |
| PR3 | Adversarial robustness (white-box FGSM/PGD + sanity attack), ASR, R-AUC_ε | **done** — `PR3/` |
| PR4 | Privacy: Membership Inference Attack (ROC-AUC, TPR@FPR, gap) | **done** — `PR4/` |
| Final | Consolidated report across PR1–PR4 | planned — `final_report/` |

Completed work reuses the same frozen checkpoint, the same splits and the same primary
metric, so all results are directly comparable across stages.
