# FuzzyHeart (proof of concept)
Mamdani fuzzy system estimating cardiovascular risk (Low / Medium / High) from age, systolic BP, cholesterol and BMI.
Screening estimate only, not a diagnosis. Inputs are processed in memory and never stored.
See HOW_TO_SETUP.md for installation.

## Run
    python demo.py                   # command-line demo
    python -m streamlit run app.py   # web interface
    python -m pytest -q              # 41 automated tests

## Files
- `knowledge_base.py` variables, membership functions, 9-rule base, cut-offs
- `fuzzy_engine.py` validation, fuzzification, Mamdani inference, explanation, crisp baseline
- `app.py` Streamlit interface
- `demo.py` command-line demo
- `evaluation/evaluate_cleveland.py` Cleveland evaluation script (Phase 3, not yet run on real data)
- `tests/` knowledge base, engine and evaluation tests

Rules are expert-designed from guideline evidence and are not clinically validated.
