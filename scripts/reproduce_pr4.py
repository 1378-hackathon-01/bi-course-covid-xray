"""Reproduce the core PR4 membership-inference metrics from stored artifacts.

Bounded, deterministic re-computation: the loss-threshold attack is rebuilt from
the per-object losses in `results/pr4/pr4_scores.npz`, starting with the same
501-quantile threshold search on the attack-validation half. ROC-AUC, Attack
Accuracy, its Wilson interval, TPR@FPR = 1 % and 0.1 %, the attack confusion
matrix and the generalization gap are checked against
`results/pr4/metrics_pr4.json` and `results/pr4/pr4_attack_table.csv`.
The stratified percentile bootstrap intervals for ROC-AUC, Balanced Accuracy and
TPR@FPR are recomputed with B = 2000 and seed 42.

No model, images or GPU are required, so the check runs in CI.

What is not recomputed here:
  * the BCa interval for ROC-AUC (the percentile interval is checked);
  * the auxiliary confidence and entropy attacks (only their stored values are
    cross-checked against the table; the NPZ stores calibration losses only);
  * the figure (its source curve is stored in `pr4_roc_curve.csv`).

Usage:
    python scripts/reproduce_pr4.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import balanced_accuracy_score, roc_auc_score, roc_curve

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.utils.metrics import wilson_ci  # noqa: E402

RESULTS = REPO_ROOT / "results" / "pr4"
SEED = 42
B_BOOT = 2000
TOL = 1e-9


def close(a: float, b: float, tol: float = TOL) -> bool:
    return abs(float(a) - float(b)) <= tol


def tune_tau(score_mem: np.ndarray, score_nm: np.ndarray):
    """Threshold by balanced accuracy on the validation half; higher score = member."""
    cand = np.quantile(np.concatenate([score_mem, score_nm]), np.linspace(0, 1, 501))
    y = np.concatenate([np.ones_like(score_mem), np.zeros_like(score_nm)])
    best_t, best_ba = None, -1.0
    for t in cand:
        ba = balanced_accuracy_score(y, (np.concatenate([score_mem, score_nm]) >= t).astype(int))
        if ba > best_ba:
            best_ba, best_t = ba, t
    return float(best_t), float(best_ba)


def tpr_at_fpr(score_mem: np.ndarray, score_nm: np.ndarray, target: float) -> float:
    fpr, tpr, _ = roc_curve(
        np.concatenate([np.ones_like(score_mem), np.zeros_like(score_nm)]),
        np.concatenate([score_mem, score_nm]),
    )
    k = np.searchsorted(fpr, target, side="right") - 1
    return float(tpr[max(k, 0)])


def boot_auc(score_mem: np.ndarray, score_nm: np.ndarray):
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(B_BOOT):
        i_m = rng.integers(0, len(score_mem), len(score_mem))
        i_n = rng.integers(0, len(score_nm), len(score_nm))
        vals.append(
            roc_auc_score(
                np.concatenate([np.ones(len(i_m)), np.zeros(len(i_n))]),
                np.concatenate([score_mem[i_m], score_nm[i_n]]),
            )
        )
    return np.percentile(vals, [2.5, 97.5])


def boot_ba(score_mem: np.ndarray, score_nm: np.ndarray, tau: float):
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(B_BOOT):
        i_m = rng.integers(0, len(score_mem), len(score_mem))
        i_n = rng.integers(0, len(score_nm), len(score_nm))
        vals.append(
            0.5
            * (
                (score_mem[i_m] >= tau).mean()
                + (1.0 - (score_nm[i_n] >= tau).mean())
            )
        )
    return np.percentile(vals, [2.5, 97.5])


def boot_tpr(score_mem: np.ndarray, score_nm: np.ndarray, target: float):
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(B_BOOT):
        i_m = rng.integers(0, len(score_mem), len(score_mem))
        i_n = rng.integers(0, len(score_nm), len(score_nm))
        vals.append(tpr_at_fpr(score_mem[i_m], score_nm[i_n], target))
    return np.percentile(vals, [2.5, 97.5])


def read_table() -> list[dict[str, str]]:
    with open(RESULTS / "pr4_attack_table.csv", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    metrics = json.loads((RESULTS / "metrics_pr4.json").read_text(encoding="utf-8"))
    scores = np.load(RESULTS / "pr4_scores.npz")
    attacks = {row["attack"]: row for row in metrics["attacks"]}
    stored = attacks["loss"]
    table = {row["attack"]: row for row in read_table()}

    # Primary score is -loss; the raw NPZ stores the loss values.
    m_cal = -scores["m_cal_loss"].astype(np.float64)
    n_cal = -scores["n_cal_loss"].astype(np.float64)
    m_ev = -scores["m_ev_loss"].astype(np.float64)
    n_ev = -scores["n_ev_loss"].astype(np.float64)

    ok = True
    ok &= all(arr.size == 250 for arr in (m_cal, n_cal, m_ev, n_ev))
    print(f"members/non-members: calib {m_cal.size}/{n_cal.size}, "
          f"eval {m_ev.size}/{n_ev.size}")

    tau, ba_cal = tune_tau(m_cal, n_cal)
    tau_ok = close(tau, stored["tau"])
    ba_cal_ok = close(ba_cal, stored["BA_calib"])
    ok &= tau_ok and ba_cal_ok
    print(f"tau* = {tau:.12g}  BA_calib = {ba_cal:.4f}  "
          f"{'OK' if tau_ok and ba_cal_ok else 'MISMATCH'}")

    auc = float(roc_auc_score(
        np.concatenate([np.ones_like(m_ev), np.zeros_like(n_ev)]),
        np.concatenate([m_ev, n_ev]),
    ))
    auc_ci = boot_auc(m_ev, n_ev)
    auc_ok = (close(auc, stored["ROC_AUC"])
              and close(auc_ci[0], stored["AUC_low"])
              and close(auc_ci[1], stored["AUC_high"]))
    ok &= auc_ok
    print(f"ROC-AUC = {auc:.6f} [{auc_ci[0]:.7f}; {auc_ci[1]:.7f}]  "
          f"{'OK' if auc_ok else 'MISMATCH'}")

    pred_m = m_ev >= tau
    pred_n = n_ev >= tau
    tp = int(pred_m.sum())
    fn = int(m_ev.size - tp)
    fp = int(pred_n.sum())
    tn = int(n_ev.size - fp)
    n_all = tp + fn + fp + tn
    acc = (tp + tn) / n_all
    acc_ci = wilson_ci(tp + tn, n_all)
    cm_ok = all((
        tp == int(stored["n_TP"]),
        fn == int(stored["n_FN"]),
        fp == int(stored["n_FP"]),
        tn == int(stored["n_TN"]),
        close(acc, stored["AttackAcc"]),
        close(acc_ci[0], stored["AA_low"]),
        close(acc_ci[1], stored["AA_high"]),
    ))
    ok &= cm_ok
    print(f"attack confusion: TP={tp} FN={fn} FP={fp} TN={tn} (N={n_all})  "
          f"{'OK' if cm_ok else 'MISMATCH'}")
    print(f"Attack Accuracy = {acc:.6f} [Wilson {acc_ci[0]:.7f}; {acc_ci[1]:.7f}]  "
          f"{'OK' if cm_ok else 'MISMATCH'}")

    ba = 0.5 * (pred_m.mean() + (1.0 - pred_n.mean()))
    ba_ci = boot_ba(m_ev, n_ev, tau)
    ba_ok = (close(ba, stored["BA_eval"])
             and close(ba_ci[0], stored["BA_low"])
             and close(ba_ci[1], stored["BA_high"]))
    ok &= ba_ok
    print(f"Balanced Accuracy = {ba:.6f} [{ba_ci[0]:.6f}; {ba_ci[1]:.6f}]  "
          f"{'OK' if ba_ok else 'MISMATCH'}")

    for target, lo_key, hi_key, label in (
        (0.01, "TPR1_low", "TPR1_high", "1%"),
        (0.001, "TPR01_low", "TPR01_high", "0.1%"),
    ):
        point = tpr_at_fpr(m_ev, n_ev, target)
        ci = boot_tpr(m_ev, n_ev, target)
        key = "TPR@FPR1%" if target == 0.01 else "TPR@FPR0.1%"
        good = (close(point, stored[key])
                and close(ci[0], stored[lo_key])
                and close(ci[1], stored[hi_key]))
        ok &= good
        print(f"TPR@FPR = {label:>4s}: {point:.6f} "
              f"[{ci[0]:.6f}; {ci[1]:.6f}]  {'OK' if good else 'MISMATCH'}")

    acc_m = float(np.asarray(scores["m_ev_correct"], dtype=bool).mean())
    acc_n = float(np.asarray(scores["n_ev_correct"], dtype=bool).mean())
    acc_m_ci = wilson_ci(int(scores["m_ev_correct"].sum()), m_ev.size)
    acc_n_ci = wilson_ci(int(scores["n_ev_correct"].sum()), n_ev.size)
    gap = acc_m - acc_n
    gap_json = metrics["generalization_gap"]
    gap_ok = all((
        close(acc_m, gap_json["acc_members_eval"]),
        close(acc_m_ci[0], gap_json["acc_members_ci"][0]),
        close(acc_m_ci[1], gap_json["acc_members_ci"][1]),
        close(acc_n, gap_json["acc_nonmembers_eval"]),
        close(acc_n_ci[0], gap_json["acc_nonmembers_ci"][0]),
        close(acc_n_ci[1], gap_json["acc_nonmembers_ci"][1]),
        close(gap, gap_json["gap"]),
    ))
    ok &= gap_ok
    print(f"accuracy: members {acc_m:.4f} [{acc_m_ci[0]:.4f}; {acc_m_ci[1]:.4f}], "
          f"non-members {acc_n:.4f} [{acc_n_ci[0]:.4f}; {acc_n_ci[1]:.4f}], "
          f"gap {gap:.4f}  {'OK' if gap_ok else 'MISMATCH'}")

    mean_loss_ok = (
        close(float(scores["m_ev_loss"].mean()), metrics["mean_loss"]["members"])
        and close(float(scores["n_ev_loss"].mean()), metrics["mean_loss"]["nonmembers"])
        and close(float(scores["m_ev_conf"].mean()), metrics["mean_conf"]["members"])
        and close(float(scores["n_ev_conf"].mean()), metrics["mean_conf"]["nonmembers"])
    )
    ok &= mean_loss_ok
    print(f"mean loss/confidence: {'OK' if mean_loss_ok else 'MISMATCH'}")

    # Cross-check the CSV table against the JSON bundle.
    table_ok = len(table) == 3
    for name, row in attacks.items():
        src = table.get(name)
        if src is None:
            table_ok = False
            continue
        table_ok &= all((
            close(src["ROC_AUC"], row["ROC_AUC"]),
            close(src["AUC_low"], row["AUC_low"]),
            close(src["AUC_high"], row["AUC_high"]),
            close(src["AttackAcc"], row["AttackAcc"]),
            close(src["AA_low"], row["AA_low"]),
            close(src["AA_high"], row["AA_high"]),
            int(src["n_TP"]) == int(row["n_TP"]),
            int(src["n_FN"]) == int(row["n_FN"]),
            int(src["n_FP"]) == int(row["n_FP"]),
            int(src["n_TN"]) == int(row["n_TN"]),
            close(src["TPR@FPR1%"], row["TPR@FPR1%"]),
            close(src["TPR@FPR0.1%"], row["TPR@FPR0.1%"]),
        ))
    ok &= table_ok
    print(f"pr4_attack_table.csv (loss/confidence/entropy): "
          f"{'OK' if table_ok else 'MISMATCH'}")

    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
