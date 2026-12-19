# Programs (`scripts/`)

| Program | Purpose | Inputs | Outputs |
|---|---|---|---|
| `reproduce_preliminary.py` | Loads the frozen checkpoint, evaluates the test split and verifies M(0), its Wilson interval and the confusion matrix against the stored metrics. | `data/raw/`, `models/baseline_model.pt`, `results/preliminary/` | console PASS/FAIL |
| `reproduce_pr1.py` | Re-computes the deterministic PR1 checks: readability, colour modes, MD5 duplicates and pixel-verified near duplicates (phash <= 6 with pixel verification). | `data/raw/`, `results/pr1/quality_profile.csv` | console PASS/FAIL |
| `reproduce_pr2.py` | Rebuilds R(s), ΔM(s), R_rel(s) and R-AUC from the stored per-object correctness and compares them with the stored PR2 tables. Model-free and deterministic; bootstrap intervals are not recomputed. | `results/pr2/correctness.pkl`, `summary_table.tsv`, `rauc.csv` | console PASS/FAIL |
| `reproduce_pr3.py` | Rebuilds FR (= ASR), Robust Accuracy, their Wilson intervals and R-AUC_ε from the stored per-object correctness masks and compares them with the stored PR3 tables; also checks validity, the multi-seed series and the APGD-CE result. Model-free and deterministic. | `results/pr3/pr3_masks.pkl`, `pr3_adv_attacks.csv`, `pr3_rauc.csv`, `pr3_validity_l2.csv`, `pr3_multiseed_pgd.csv`, `pr3_autoattack.json`, `metrics_pr3.json` | console PASS/FAIL |
| `reproduce_pr4.py` | Rebuilds the loss-threshold attack from the per-object losses (501-quantile τ search on attack-validation, evaluation on the independent half) and checks τ, ROC-AUC, its stratified percentile interval, Attack Accuracy, the Wilson interval, the attack confusion matrix, Balanced Accuracy, TPR@FPR = 1 %/0.1 %, the Generalization Gap, mean scores and the CSV table. Model-free; B = 2000, seed 42. | `results/pr4/pr4_scores.npz`, `metrics_pr4.json`, `pr4_attack_table.csv` | console PASS/FAIL |
| `measure_inference_latency.py` | Measures CPU inference latency of the frozen checkpoint (G-1 supplementary evidence). | dataset, checkpoint, splits | `results/pr1/inference_latency.json` |

## Notes

- The programs are plain Python (no CLI framework) and resolve all paths relative to the
  repository root.
- `reproduce_pr1.py` intentionally covers only the deterministic, model-free part of the
  analysis. Embedding-based tests (MMD, C2ST) and label-quality analysis require the
  frozen model and are reproduced by the executed notebook `notebooks/01_data_quality.ipynb`.
- `reproduce_pr2.py` follows the same philosophy for PR2: the point estimates are checked
  without the model, images or GPU, while the curves with bootstrap intervals are reproduced
  by `notebooks/02_corruption_robustness.ipynb`.
- `reproduce_pr3.py` uses the same model-free approach for PR3: FR/RA, their Wilson
  intervals and R-AUC_ε are recomputed exactly from `results/pr3/pr3_masks.pkl`; the
  percentile bootstrap bands and the figures are reproduced by
  `notebooks/03_adversarial_robustness.ipynb`, which needs the checkpoint, the dataset and
  a GPU.
- `reproduce_pr4.py` extends the same approach to PR4: the attack, τ, ROC-AUC, Attack
  Accuracy and the TPR@FPR values are recomputed from `results/pr4/pr4_scores.npz`,
  including the stratified bootstrap intervals for ROC-AUC, Balanced Accuracy and TPR@FPR;
  the BCa interval and the figure are reproduced by `notebooks/04_privacy_mia.ipynb`, which
  needs the checkpoint and the dataset.
- `measure_inference_latency.py` overwrites `results/pr1/inference_latency.json` with a
  fresh measurement; the committed file records the original run.

## Examples

```bash
python scripts/reproduce_preliminary.py
python scripts/reproduce_pr1.py --skip-phash     # faster, skips near-duplicate scan
python scripts/reproduce_pr2.py                  # verifies 20 R(s)/ΔM/R_rel + 4 R-AUC values
python scripts/reproduce_pr3.py                  # verifies 10 FR/RA rows + both R-AUC_ε values
python scripts/reproduce_pr4.py                  # verifies τ, ROC-AUC, Attack Accuracy, TPR@FPR, gap
python scripts/measure_inference_latency.py --n-images 100
```
