import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "evaluation"))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from evaluate_cleveland import confusion_metrics, evaluate, load_cleveland


def test_confusion_metrics():
    m = confusion_metrics([True, True, False, False], [True, False, False, True])
    assert (m["tp"], m["fn"], m["tn"], m["fp"]) == (1, 1, 1, 1)
    assert m["accuracy"] == 0.5 and m["sensitivity"] == 0.5 and m["specificity"] == 0.5


def test_loader_skips_missing_and_reads_label(tmp_path):
    f = tmp_path / "c.data"
    f.write_text("63,1,1,145,233,1,2,150,0,2.3,3,0,6,0\n"
                 "67,1,4,160,286,0,2,108,1,1.5,2,3,3,2\n"
                 "50,0,3,?,200,0,0,150,0,0,1,0,3,0\n")
    rows, skipped = load_cleveland(str(f))
    assert len(rows) == 2 and skipped == 1
    assert rows[0]["label"] is False and rows[1]["label"] is True


def test_evaluate_runs_and_clips_out_of_range():
    rows = [{"age": 60, "sbp": 170, "chol": 564, "label": True},    # chol above valid range
            {"age": 30, "sbp": 110, "chol": 170, "label": False}]
    res = evaluate(rows)
    assert res["n"] == 2 and res["values_clipped"] == 1
    assert res["fuzzy"]["tp"] == 1 and res["fuzzy"]["tn"] == 1
