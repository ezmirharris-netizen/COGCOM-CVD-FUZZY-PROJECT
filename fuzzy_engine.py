"""FuzzyHeart proof of concept: Mamdani fuzzy CVD risk estimator.

Inputs : age, systolic BP, total cholesterol, BMI
Output : risk score 0-100 -> Low / Medium / High (screening estimate, NOT a diagnosis)
Method : Mamdani inference. AND = min, OR = max, implication = min,
         aggregation = max, defuzzification = centroid.
"""
from dataclasses import dataclass, field
import math
import numpy as np
import skfuzzy as fuzz

from knowledge_base import (RANGES, RISK_UNIVERSE, MF, RISK_MF, RULES, REFERENCE,
                            LOW_MAX, MEDIUM_MAX, membership)

DISCLAIMER = ("This is a screening estimate, not a medical diagnosis. "
              "Please consult a doctor for any health decision.")



@dataclass
class Result:
    score: float
    level: str
    memberships: dict
    fired: list                      # (rule, strength) with strength > 0
    contributions: dict              # input -> points of score it adds
    tips: list
    warnings: list = field(default_factory=list)
    disclaimer: str = DISCLAIMER


class InvalidInput(ValueError):
    pass


def validate(inputs: dict) -> dict:
    clean = {}
    for k, (lo, hi) in RANGES.items():
        if k not in inputs:
            raise InvalidInput(f"Missing value for '{k}'.")
        v = inputs[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise InvalidInput(f"'{k}' must be a number.")
        if math.isnan(v) or math.isinf(v):
            raise InvalidInput(f"'{k}' must be a finite number.")
        if not lo <= v <= hi:
            raise InvalidInput(f"'{k}' must be between {lo} and {hi}.")
        clean[k] = float(v)
    return clean


def fuzzify(clean: dict) -> dict:
    out = {}
    for var, terms in MF.items():
        out[var] = {t: float(membership(s, p, np.array([clean[var]]))[0]) for t, (s, p) in terms.items()}
    return out


def _fire(mem: dict):
    fired = []
    for r in RULES:
        strength = min(max(mem[v][t] for v, t in group) for group in r.groups)
        fired.append((r, strength))
    return fired


def _score(mem: dict):
    fired = _fire(mem)
    agg = np.zeros_like(RISK_UNIVERSE)
    for r, w in fired:
        shape, p = RISK_MF[r.out]
        agg = np.fmax(agg, np.fmin(w, membership(shape, p, RISK_UNIVERSE)))   # min implication, max aggregation
    if agg.sum() == 0:                       # safety fallback: no rule fired
        return None, fired
    return float(fuzz.defuzz(RISK_UNIVERSE, agg, "centroid")), fired


def level_of(score: float) -> str:
    return "Low" if score < LOW_MAX else "Medium" if score < MEDIUM_MAX else "High"




def _contributions(clean: dict, base: float) -> dict:
    """Points each input contributes: average of (a) adding it alone to a healthy
    reference and (b) removing it from the actual profile, so inputs that only
    matter in combination (e.g. age with high BP) are still credited."""
    ref_score, _ = _score(fuzzify(dict(REFERENCE)))
    contrib = {}
    for var in clean:
        add, _ = _score(fuzzify(dict(REFERENCE, **{var: clean[var]})))
        rem, _ = _score(fuzzify(dict(clean, **{var: REFERENCE[var]})))
        add_eff = (add if add is not None else ref_score) - ref_score
        rem_eff = base - (rem if rem is not None else base)
        contrib[var] = round((add_eff + rem_eff) / 2, 1)
    return contrib


def _tips(level: str, clean: dict, mem: dict) -> list:
    tips = []
    if mem["sbp"]["elevated"] > 0.3 or mem["sbp"]["high"] > 0.3:
        tips.append("Reduce salt intake and have your blood pressure rechecked regularly.")
    if mem["chol"]["borderline"] > 0.3 or mem["chol"]["high"] > 0.3:
        tips.append("Cut back on saturated fat and discuss a cholesterol check with a doctor.")
    if mem["bmi"]["overweight"] > 0.3 or mem["bmi"]["obese"] > 0.3:
        tips.append("Aim for gradual weight loss with regular physical activity.")
    if level == "High":
        tips.append("Please consult a doctor soon. If you have chest pain or breathlessness, seek urgent help.")
    if not tips:
        tips.append("Keep up a healthy lifestyle and continue routine check-ups.")
    return tips


def assess(inputs: dict) -> Result:
    clean = validate(inputs)
    mem = fuzzify(clean)
    score, fired = _score(mem)
    warnings = []
    if score is None:
        score = 50.0
        warnings.append("No rule fired strongly; a neutral Medium estimate is shown. Please see a doctor.")
    level = level_of(score)
    active = sorted([(r, w) for r, w in fired if w > 0], key=lambda x: -x[1])
    return Result(round(score, 1), level, mem, active, _contributions(clean, score), _tips(level, clean, mem), warnings)


def crisp_baseline(inputs: dict) -> str:
    """Crisp-threshold baseline: count risk flags with hard cut-offs."""
    c = validate(inputs)
    flags = (c["age"] >= 55) + (c["sbp"] >= 130) + (c["chol"] >= 240) + (c["bmi"] >= 30)
    return "Low" if flags == 0 else "Medium" if flags == 1 else "High"


MMOL_TO_MGDL = 38.67   # total cholesterol: 1 mmol/L = 38.67 mg/dL


def cholesterol_to_mgdl(value, unit: str = "mg/dL"):
    """Convert a cholesterol entry to mg/dL. Non-numeric values are returned unchanged
    so that validate() can reject them with a clear message."""
    if unit == "mmol/L" and isinstance(value, (int, float)) and not isinstance(value, bool):
        return value * MMOL_TO_MGDL
    return value
