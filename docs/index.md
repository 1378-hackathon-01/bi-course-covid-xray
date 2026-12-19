# Documentation index

| Document | Content |
|---|---|
| [`course_syllabus.md`](course_syllabus.md) | Short description of the practical cycle and the scope of this repository. |
| [`reproduction_guide.md`](reproduction_guide.md) | Step-by-step reproduction instructions (English + Russian summary). |
| [`../README.md`](../README.md) | Repository overview (English), structure, key results, roadmap. |
| [`../README.ru.md`](../README.ru.md) | То же на русском языке. |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Version history. |

## How the documentation is organised

The repository documents five completed stages of the practical cycle: the preliminary
stage (methodology §1), Practical Work №1 (methodology §2), Practical Work №2
(methodology §3), Practical Work №3 (methodology §4) and Practical Work №4
(methodology §5). Every claim in the documentation is backed by a machine-readable
artifact: configuration (`configs/`), metrics (`results/`), reports (`reports/`) or
figures (`figures/`). This layout means a reader can verify a number without re-running
any code, and a reviewer can reproduce it end-to-end using the programs in `scripts/`.

## Where to start

1. Read the top-level `README.md` for context and key results.
2. Open `reports/БИИ_preliminary.pdf` for the full Russian-language report (a single
   cumulative document that starts with the preliminary stage and is extended as each
   practical work is completed). The standalone reports for practical works 1–4 are
   `reports/БИИ_PR1.pdf`, `reports/БИИ_PR2.pdf`, `reports/БИИ_PR3.pdf` and
   `reports/БИИ_PR4.pdf`.
3. Follow `reproduction_guide.md` to rebuild the numbers locally.
4. Inspect `results/` for the exact values with confidence intervals.

## Conventions

- Reports and configuration comments are written in Russian (the course language);
  code, docstrings and this documentation are in English.
- All confidence intervals are 95%: Wilson for proportions, percentile bootstrap
  (B = 2000) for means and non-linear metrics, permutation p-values for MMD.
  For R-AUC both percentile and BCa bootstrap intervals are reported (PR2); for
  R-AUC_ε the percentile bootstrap rebuilds the whole ε curve on every resample (PR3);
  for MIA the ROC-AUC interval is a stratified percentile bootstrap with a BCa check,
  and TPR@FPR intervals rebuild the ROC curve on every stratified resample (PR4).
- The baseline checkpoint is frozen: no script in this repository ever trains it.
