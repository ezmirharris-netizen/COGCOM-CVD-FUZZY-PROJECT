"""Command-line demo of the FuzzyHeart proof of concept."""
from fuzzy_engine import assess, crisp_baseline, InvalidInput

CASES = {
    "Healthy young adult":      dict(age=25, sbp=110, chol=170, bmi=22),
    "Borderline BP (129)":      dict(age=45, sbp=129, chol=190, bmi=24),
    "Borderline BP (131)":      dict(age=45, sbp=131, chol=190, bmi=24),
    "Mild factors combined":    dict(age=50, sbp=135, chol=230, bmi=28),
    "Older, high BP + chol":    dict(age=68, sbp=160, chol=270, bmi=32),
}

for name, x in CASES.items():
    r = assess(x)
    print(f"\n== {name}: {x}")
    print(f"   Fuzzy score {r.score} -> {r.level} | Crisp baseline -> {crisp_baseline(x)}")
    for rule, w in r.fired[:3]:
        print(f"   fired {rule.rid} (strength {w:.2f}): {rule.text}")
    print(f"   top contributors: {dict(sorted(r.contributions.items(), key=lambda kv: -kv[1]))}")

print("\n== Invalid input test")
try:
    assess(dict(age=25, sbp=-5, chol=170, bmi=22))
except InvalidInput as e:
    print("   rejected:", e)
