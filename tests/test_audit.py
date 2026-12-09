import random, sys
sys.path.insert(0, ".")
from evalaudit import core

def synth(n_tasks=60, p=None, cut=None, seed=1, max_tokens=6000, reps=1):
    r = random.Random(seed); rows = []
    p = p or {"A": .6, "B": .6, "C": .3}
    cut = cut or {}
    diff = {t: r.random() for t in range(n_tasks)}
    for c, pc in p.items():
        for t in range(n_tasks):
            for k in range(reps):
                ok = diff[t] < pc
                is_cut = r.random() < cut.get(c, 0)
                rows.append({"task": f"t{t}", "config": c, "passed": ok and not is_cut, "rep": k, "ct": max_tokens if is_cut else 1000, "max_tokens": max_tokens, "cost": .01})
    return rows

def test_clean_run_ok_or_caution_not_trust():
    a = core.audit(synth(p={"A": .8, "B": .5, "C": .2}))
    assert a["verdict"] in ("OK", "CAUTION") and a["order"][0] == "A"

def test_truncation_detected_and_flagged():
    a = core.audit(synth(cut={"B": .5}))
    assert a["verdict"] == "DO_NOT_TRUST" and a["truncation"]["B"]["cut_rate"] > .3 and a["truncation"]["A"]["cut_rate"] == 0

def test_cut_makes_good_config_look_bad_and_we_show_pass_among_not_cut():
    a = core.audit(synth(p={"A": .7, "B": .7}, cut={"B": .6}))
    assert a["configs"]["B"]["raw_pass"] < a["configs"]["A"]["raw_pass"] - .2
    assert abs(a["configs"]["B"]["pass_among_not_cut"] - a["configs"]["A"]["raw_pass"]) < .12

def test_equal_configs_not_separable():
    a = core.audit(synth(p={"A": .6, "B": .6, "C": .6}, seed=3))
    assert a["top5_adjacent_separable_share"] <= .5

def test_clearly_different_separable():
    a = core.audit(synth(n_tasks=100, p={"A": .9, "B": .3}))
    assert a["adjacent"][0]["separable"]

def test_too_few_tasks():
    assert core.audit(synth(n_tasks=8))["verdict"] == "DO_NOT_TRUST"

def test_ceiling_flagged():
    a = core.audit(synth(n_tasks=80, p={"A": .99, "B": .98, "C": .99}))
    assert a["ceiling"]["informative_share"] < .2

def test_unsolved_tasks_listed():
    rows = synth(n_tasks=40, p={"A": .5, "B": .5})
    for r in rows:
        if r["task"] in ("t0", "t1"): r["passed"] = False
    a = core.audit(rows); assert {"t0", "t1"} <= set(a["solved_by_nobody"])

def test_negative_discrimination_flags_inverted_task():
    rows = synth(n_tasks=40, p={"A": .9, "B": .7, "C": .5, "D": .3, "E": .1})
    rank = {"A": 5, "B": 4, "C": 3, "D": 2, "E": 1}
    for r in rows:
        if r["task"] == "t3": r["passed"] = rank[r["config"]] <= 2   # only weak configs pass: inverted
    a = core.audit(rows); assert "t3" in {t for t, _ in a["negative_discrimination"]}

def test_coverage_reports_dropped_tasks_and_common_basis():
    rows = synth(n_tasks=30, p={"A": .8, "B": .5})
    rows = [r for r in rows if not (r["config"] == "B" and r["task"] in ("t0", "t1", "t2"))]
    a = core.audit(rows)
    assert a["coverage"]["n_common"] == 27 and a["coverage"]["dropped_from_comparison"] == 3
    assert a["configs"]["B"]["rows"] == 27
