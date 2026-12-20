import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from knowledge_base import MF, RISK_MF, RULES, RANGES, RISK_UNIVERSE, LOW_MAX, MEDIUM_MAX, membership


def test_membership_params_are_ordered_and_inside_universe():
    for var, terms in MF.items():
        lo, hi = RANGES[var]
        for name, (shape, p) in terms.items():
            assert p == sorted(p), (var, name)
            assert lo <= p[0] and p[-1] <= hi, (var, name)
            assert len(p) == (4 if shape == "trap" else 3)


def test_every_input_value_belongs_to_some_term():
    """No gaps: at least one term has membership > 0 across each universe."""
    for var, terms in MF.items():
        lo, hi = RANGES[var]
        x = np.linspace(lo, hi, 400)
        cover = np.max([membership(s, p, x) for s, p in terms.values()], axis=0)
        assert cover.min() > 0, var


def test_every_output_value_has_a_term():
    cover = np.max([membership(s, p, RISK_UNIVERSE) for s, p in RISK_MF.values()], axis=0)
    assert cover.min() > 0


def test_rules_reference_existing_terms_and_outputs():
    for r in RULES:
        assert r.out in RISK_MF
        for group in r.groups:
            for var, term in group:
                assert term in MF[var], (r.rid, var, term)


def test_rule_ids_unique_and_have_evidence():
    ids = [r.rid for r in RULES]
    assert len(ids) == len(set(ids))
    assert all(r.source for r in RULES)


def test_cutoffs_ordered():
    assert 0 < LOW_MAX < MEDIUM_MAX < 100
