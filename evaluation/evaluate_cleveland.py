"""Evaluate FuzzyHeart against a crisp-threshold baseline on the UCI Heart Disease
(Cleveland) data. STATUS: skeleton for Phase 3 - not yet run on the real dataset.

Owner: Data and Evaluation Lead.

Usage:
    python evaluation/evaluate_cleveland.py --data processed.cleveland.data

Design decisions (document and justify in the final report):
  * Cleveland has no BMI, so BMI is fixed at a neutral value (--bmi, default 22).
  * Label: num > 0 means heart disease present. This is diagnosis in patients referred
    for testing, not 10-year risk, so results are a partial sanity check only.
  * A prediction is 'positive' if the level is at or above --positive-from (Medium|High).
  * Values outside the system's valid range are clipped and counted, not silently dropped.
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fuzzy_engine import assess, crisp_baseline            # noqa: E402
from knowledge_base import RANGES                          # noqa: E402

ORDER = {"Low": 0, "Medium": 1, "High": 2}


def load_cleveland(path):
    """Read processed.cleveland.data (14 columns, no header, '?' = missing)."""
    rows, skipped = [], 0
    with open(path, newline="") as f:
        for r in csv.reader(f):
            if len(r) < 14:
                continue
            try:
                rows.append({"age": float(r[0]), "sex": int(float(r[1])), "sbp": float(r[3]),
                             "chol": float(r[4]), "label": int(float(r[13])) > 0})
            except ValueError:
                skipped += 1
    return rows, skipped


def _clip(row, bmi):
    clipped = 0
    x = {"age": row["age"], "sbp": row["sbp"], "chol": row["chol"], "bmi": bmi}
    for k, (lo, hi) in RANGES.items():
        if not lo <= x[k] <= hi:
            x[k] = min(max(x[k], lo), hi)
            clipped += 1
    return x, clipped


def confusion_metrics(y_true, y_pred):
    tp = sum(t and p for t, p in zip(y_true, y_pred))
    tn = sum((not t) and (not p) for t, p in zip(y_true, y_pred))
    fp = sum((not t) and p for t, p in zip(y_true, y_pred))
    fn = sum(t and (not p) for t, p in zip(y_true, y_pred))
    div = lambda a, b: a / b if b else 0.0
    prec, sens = div(tp, tp + fp), div(tp, tp + fn)
    return {"accuracy": div(tp + tn, len(y_true)), "sensitivity": sens,
            "specificity": div(tn, tn + fp), "f1": div(2 * prec * sens, prec + sens),
            "tp": tp, "tn": tn, "fp": fp, "fn": fn}


def evaluate(rows, bmi=22.0, positive_from="Medium"):
    cut = ORDER[positive_from]
    y, fuzzy_pred, crisp_pred, clipped = [], [], [], 0
    for row in rows:
        x, c = _clip(row, bmi)
        clipped += c
        y.append(row["label"])
        fuzzy_pred.append(ORDER[assess(x).level] >= cut)
        crisp_pred.append(ORDER[crisp_baseline(x)] >= cut)
    return {"n": len(y), "positives": sum(y), "values_clipped": clipped,
            "fuzzy": confusion_metrics(y, fuzzy_pred), "crisp": confusion_metrics(y, crisp_pred)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--bmi", type=float, default=22.0)
    ap.add_argument("--positive-from", choices=["Medium", "High"], default="Medium")
    a = ap.parse_args()
    rows, skipped = load_cleveland(a.data)
    res = evaluate(rows, a.bmi, a.positive_from)
    print(f"Records used: {res['n']} (skipped {skipped} with missing values), "
          f"positives: {res['positives']}, values clipped to range: {res['values_clipped']}")
    for name in ("fuzzy", "crisp"):
        m = res[name]
        print(f"{name:6s} acc {m['accuracy']:.3f}  sens {m['sensitivity']:.3f}  "
              f"spec {m['specificity']:.3f}  F1 {m['f1']:.3f}  (TP {m['tp']} TN {m['tn']} FP {m['fp']} FN {m['fn']})")


if __name__ == "__main__":
    main()
