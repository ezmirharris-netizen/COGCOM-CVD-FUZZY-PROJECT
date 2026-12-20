import math, os, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fuzzy_engine import assess, crisp_baseline, InvalidInput, RULES, MF, cholesterol_to_mgdl

OK = dict(age=45, sbp=125, chol=200, bmi=25)

# ---- Normal cases -----------------------------------------------------------
def test_healthy_is_low():
    assert assess(dict(age=25, sbp=110, chol=170, bmi=22)).level == "Low"

def test_high_risk_profile_is_high():
    assert assess(dict(age=70, sbp=165, chol=280, bmi=34)).level == "High"

def test_mixed_profile_is_medium():
    assert assess(dict(age=50, sbp=135, chol=225, bmi=28)).level == "Medium"

def test_score_in_range():
    assert 0 <= assess(OK).score <= 100

# ---- Design properties ------------------------------------------------------
def test_design_has_9_rules_and_at_least_3_terms_per_input():
    assert len(RULES) == 9
    assert all(len(t) >= 3 for t in MF.values())

def test_smoothness_SC5():
    a = assess(dict(age=45, sbp=129, chol=190, bmi=24)).score
    b = assess(dict(age=45, sbp=131, chol=190, bmi=24)).score
    assert abs(a - b) <= 10

def test_crisp_baseline_jumps_but_fuzzy_does_not():
    lo = dict(age=56, sbp=129, chol=190, bmi=24)
    hi = dict(age=56, sbp=131, chol=190, bmi=24)
    assert crisp_baseline(lo) != crisp_baseline(hi)
    assert abs(assess(lo).score - assess(hi).score) <= 10

def test_monotonic_in_bp():
    scores = [assess(dict(age=55, sbp=s, chol=220, bmi=27)).score for s in range(100, 201, 20)]
    assert scores == sorted(scores)

def test_explainability_SC3():
    r = assess(OK)
    assert r.fired and r.contributions and r.disclaimer

# ---- Edge cases (boundaries of the valid range) -----------------------------
@pytest.mark.parametrize("x", [
    dict(age=18, sbp=80, chol=100, bmi=12),
    dict(age=100, sbp=220, chol=400, bmi=50),
    dict(age=60, sbp=130, chol=240, bmi=30),
])
def test_edge_values_work(x):
    assert 0 <= assess(x).score <= 100

# ---- Invalid inputs ---------------------------------------------------------
@pytest.mark.parametrize("bad", [
    dict(age=10, sbp=120, chol=200, bmi=25),
    dict(age=45, sbp=500, chol=200, bmi=25),
    dict(age=45, sbp=120, chol=-1, bmi=25),
    dict(age=45, sbp=120, chol=200, bmi=0),
    dict(age=45, sbp=120, chol=200, bmi=float("nan")),
    dict(age=45, sbp=120, chol=200, bmi=float("inf")),
    dict(age="45", sbp=120, chol=200, bmi=25),
    dict(age=None, sbp=120, chol=200, bmi=25),
    dict(age=True, sbp=120, chol=200, bmi=25),
    dict(age=45, sbp=120, chol=200),
    {},
])
def test_invalid_inputs_rejected(bad):
    with pytest.raises(InvalidInput):
        assess(bad)

# ---- Responsible AI ---------------------------------------------------------
def test_high_result_advises_doctor_SC7():
    r = assess(dict(age=70, sbp=165, chol=280, bmi=34))
    assert any("doctor" in t.lower() for t in r.tips)
    assert "not a medical diagnosis" in r.disclaimer


# ---- Regression tests for flaws found during stress testing -----------------
def test_extreme_cholesterol_alone_not_low():
    assert assess(dict(age=30, sbp=110, chol=350, bmi=22)).level in ("Medium", "High")

def test_severe_obesity_alone_not_low():
    assert assess(dict(age=30, sbp=110, chol=170, bmi=45)).level in ("Medium", "High")

def test_hypertensive_crisis_alone_is_high():
    assert assess(dict(age=30, sbp=200, chol=170, bmi=22)).level == "High"

def test_crisis_scores_higher_than_stage1():
    lo = assess(dict(age=30, sbp=135, chol=170, bmi=22)).score
    hi = assess(dict(age=30, sbp=200, chol=170, bmi=22)).score
    assert hi > lo

def test_worst_case_clear_of_high_cutoff():
    assert assess(dict(age=100, sbp=220, chol=400, bmi=50)).score >= 65

def test_no_rule_gap_across_grid():
    for age in (20, 40, 60, 80):
        for sbp in (90, 120, 135, 160, 200):
            for chol in (120, 195, 230, 300):
                for bmi in (18, 24, 27, 35):
                    r = assess(dict(age=age, sbp=sbp, chol=chol, bmi=bmi))
                    assert not r.warnings, (age, sbp, chol, bmi)

# ---- Units ------------------------------------------------------------------
def test_mmol_conversion():
    assert abs(cholesterol_to_mgdl(5.2, "mmol/L") - 201.1) < 0.5
    assert cholesterol_to_mgdl(200, "mg/dL") == 200

def test_mmol_input_gives_same_result_as_mgdl():
    a = assess(dict(age=45, sbp=125, chol=cholesterol_to_mgdl(5.2, "mmol/L"), bmi=25))
    b = assess(dict(age=45, sbp=125, chol=5.2 * 38.67, bmi=25))
    assert a.score == b.score
