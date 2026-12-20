"""FuzzyHeart knowledge base: variables, membership functions and the rule base.

Owner: Knowledge Engineer. This module holds ALL domain knowledge (ranges, terms,
membership functions, rules, output cut-offs). Change numbers here, not in the engine.
Rules are expert-designed from guideline evidence; they are not clinically validated.
"""
from dataclasses import dataclass
import numpy as np
import skfuzzy as fuzz

# ---- Input ranges (also used for validation) --------------------------------
RANGES = {
    "age": (18, 100),    # years
    "sbp": (80, 220),    # systolic blood pressure, mmHg
    "chol": (100, 400),  # total cholesterol, mg/dL
    "bmi": (12, 50),     # kg/m^2
}
UNIVERSE = {k: np.linspace(lo, hi, 501) for k, (lo, hi) in RANGES.items()}
RISK_UNIVERSE = np.linspace(0, 100, 1001)

# ---- Membership functions: (shape, params) ----------------------------------
# Source of ranges: sbp -> ACC/AHA 2017; chol, bmi, age -> WHO CVD risk charts
MF = {
    "age": {
        "young":  ("trap", [18, 18, 35, 50]),
        "middle": ("tri",  [35, 50, 65]),
        "old":    ("trap", [50, 65, 100, 100]),
    },
    "sbp": {
        "normal":   ("trap", [80, 80, 110, 125]),
        "elevated": ("tri",  [115, 130, 145]),
        "high":     ("trap", [130, 145, 220, 220]),
        "crisis":   ("trap", [165, 185, 220, 220]),
    },
    "chol": {
        "normal":     ("trap", [100, 100, 170, 200]),
        "borderline": ("tri",  [185, 220, 255]),
        "high":       ("trap", [220, 250, 400, 400]),
    },
    "bmi": {
        "normal":     ("trap", [12, 12, 22, 25]),
        "overweight": ("tri",  [23, 27.5, 31]),
        "obese":      ("trap", [28, 32, 50, 50]),
    },
}
RISK_MF = {
    "low":    ("trap", [0, 0, 15, 35]),
    "medium": ("tri",  [25, 45, 65]),
    "high":   ("trap", [55, 85, 100, 100]),
}


def membership(shape, params, x):
    return fuzz.trapmf(x, params) if shape == "trap" else fuzz.trimf(x, params)


# ---- Rule base: 9 rules ------------------------------------------------------
# antecedent = tuple of groups. Terms inside a group are OR-ed (max);
# groups are AND-ed (min).
@dataclass(frozen=True)
class Rule:
    rid: str
    text: str
    groups: tuple
    out: str
    source: str   # supporting evidence (not a quotation of the guideline)


RULES = [
    Rule("R1", "IF BP is high AND cholesterol is high THEN risk is high",
         ((("sbp", "high"),), (("chol", "high"),)), "high", "Whelton 2018; NCEP 2002; D'Agostino 2008"),
    Rule("R2", "IF BP is high AND age is old THEN risk is high",
         ((("sbp", "high"),), (("age", "old"),)), "high", "Whelton 2018; D'Agostino 2008; WHO 2019"),
    Rule("R3", "IF BP is high AND BMI is obese THEN risk is high",
         ((("sbp", "high"),), (("bmi", "obese"),)), "high", "Whelton 2018; WHO 2000; WHO 2019"),
    Rule("R4", "IF cholesterol is high AND age is old THEN risk is high",
         ((("chol", "high"),), (("age", "old"),)), "high", "NCEP 2002; D'Agostino 2008"),
    Rule("R5", "IF BP is in the crisis range THEN risk is high",
         ((("sbp", "crisis"),),), "high", "Whelton 2018"),
    Rule("R6", "IF BP is elevated OR high THEN risk is medium",
         ((("sbp", "elevated"), ("sbp", "high")),), "medium", "Whelton 2018"),
    Rule("R7", "IF cholesterol is borderline/high OR BMI is overweight/obese THEN risk is medium",
         ((("chol", "borderline"), ("chol", "high"), ("bmi", "overweight"), ("bmi", "obese")),),
         "medium", "NCEP 2002; WHO 2000"),
    Rule("R8", "IF age is old THEN risk is medium",
         ((("age", "old"),),), "medium", "NCEP 2002; D'Agostino 2008; WHO 2019"),
    Rule("R9", "IF BP, cholesterol and BMI are normal AND age is young or middle THEN risk is low",
         ((("sbp", "normal"),), (("chol", "normal"),), (("bmi", "normal"),),
          (("age", "young"), ("age", "middle"))), "low", "Whelton 2018; NCEP 2002; WHO 2000"),
]

LOW_MAX, MEDIUM_MAX = 35, 60  # score cut-offs for the label


# Healthy reference profile used by the explanation module
REFERENCE = {"age": 30.0, "sbp": 110.0, "chol": 170.0, "bmi": 22.0}   # healthy reference
