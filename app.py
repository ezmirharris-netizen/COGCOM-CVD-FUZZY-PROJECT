"""FuzzyHeart - Streamlit interface (proof of concept). Run: streamlit run app.py"""
import streamlit as st
from fuzzy_engine import assess, crisp_baseline, InvalidInput, cholesterol_to_mgdl

st.set_page_config(page_title="FuzzyHeart", page_icon="❤️")
st.title("FuzzyHeart")
st.caption("Mamdani fuzzy system for cardiovascular risk estimation. Screening estimate only, not a diagnosis.")

with st.form("inputs"):
    c1, c2 = st.columns(2)
    age = c1.number_input("Age (years)", value=None, step=1.0, placeholder="e.g. 45")
    sbp = c2.number_input("Systolic blood pressure (mmHg)", value=None, step=1.0, placeholder="e.g. 125")
    chol = c1.number_input("Total cholesterol", value=None, step=0.1, placeholder="e.g. 200 or 5.2")
    unit = c1.radio("Cholesterol unit", ["mg/dL", "mmol/L"], horizontal=True)
    bmi = c2.number_input("BMI (kg/m²)", value=None, step=0.1, placeholder="e.g. 25")
    go = st.form_submit_button("Estimate risk")
st.caption("Not for people already diagnosed with heart disease, pregnant women, or anyone under 18. "
           "If you take blood pressure medication, your reading may understate your risk.")

if go:
    if None in (age, sbp, chol, bmi):
        st.error("Please fill in all four fields.")
        st.stop()
    x = dict(age=age, sbp=sbp, chol=cholesterol_to_mgdl(chol, unit), bmi=bmi)
    try:
        r = assess(x)
    except InvalidInput as e:
        st.error(f"Invalid input: {e}")
        st.stop()
    colour = {"Low": "green", "Medium": "orange", "High": "red"}[r.level]
    st.markdown(f"### Risk level: :{colour}[{r.level}]  (score {r.score}/100)")
    st.progress(int(r.score))
    for w in r.warnings:
        st.warning(w)
    st.subheader("Why this result?")
    st.write("**Rules that fired**")
    for rule, w in r.fired:
        st.write(f"- {rule.rid} (strength {w:.2f}): {rule.text}  \n  *Supporting evidence: {rule.source}*")
    st.write("**Top contributing inputs** (points added vs a healthy reference)")
    st.bar_chart(r.contributions)
    st.subheader("Preventive tips")
    for t in r.tips:
        st.write(f"- {t}")
    st.caption(f"Crisp-threshold baseline would say: {crisp_baseline(x)}")
    st.info(r.disclaimer)
