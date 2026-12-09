"""evalaudit: checks whether an agent/model evaluation can be trusted. Stdlib only.
Input: rows (dict) with task, config, passed; optional rep, completion_tokens, max_tokens, cost.
Rules for verdicts are fixed here (see VERDICT_RULES) and printed in every report."""
import math, random, json, csv, collections

VERDICT_RULES = {
    "DO_NOT_TRUST": "any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs",
    "CAUTION": "any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)",
    "OK": "none of the above",
}

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return ((c - r) / d, (c + r) / d)

def sign_test_p(b, c):
    """two-sided exact binomial (sign) test on discordant counts"""
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)

def load(path, cols=None):
    cols = {"task": "task", "config": "config", "passed": "passed", "rep": "rep", "ct": "completion_tokens",
            "max_tokens": "max_tokens", "cost": "cost", "unmeasured": "unmeasured", **(cols or {})}
    rows = []
    op = open(path)
    it = (json.loads(l) for l in op if l.strip()) if str(path).endswith((".jsonl", ".json")) else csv.DictReader(op)
    for r in it:
        g = lambda k: r.get(cols[k])
        passed = g("passed")
        if isinstance(passed, str): passed = passed.strip().lower() in ("1", "true", "yes", "pass", "passed")
        rows.append({"task": str(g("task")), "config": str(g("config")), "passed": bool(passed), "rep": g("rep") or 0,
                     "ct": _num(g("ct")), "max_tokens": _num(g("max_tokens")), "cost": _num(g("cost")),
                     "unmeasured": _bool(g("unmeasured"))})
    return rows

def _bool(x):
    if x is None or x == "": return None
    if isinstance(x, str): return x.strip().lower() in ("1", "true", "yes")
    return bool(x)

def _num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def audit(rows, max_tokens=None, boot=2000, seed=0):
    rnd = random.Random(seed)
    out = {"n_rows": len(rows), "findings": [], "configs": {}}
    cfgs = sorted({r["config"] for r in rows}); tasks = sorted({r["task"] for r in rows})
    out["n_configs"] = len(cfgs); out["n_tasks"] = len(tasks)
    # 0. coverage: configs evaluated on different task sets are compared on the common tasks only
    task_sets = {c: {r["task"] for r in rows if r["config"] == c} for c in cfgs}
    common_set = set.intersection(*task_sets.values()) if cfgs else set()
    out["coverage"] = {"n_common": len(common_set), "per_config_tasks": {c: len(v) for c, v in task_sets.items()},
                       "dropped_from_comparison": len(tasks) - len(common_set)}
    # 1. truncation / unmeasured (on the common tasks, so every number in the table has the same basis)
    trunc = {}
    for c in cfgs:
        rs = [r for r in rows if r["config"] == c and r["task"] in common_set]
        def is_cut(r):
            if r.get("unmeasured") is not None and r["unmeasured"]: return True
            lim = r["max_tokens"] or max_tokens
            return r["ct"] is not None and lim is not None and r["ct"] >= lim
        cut = [r for r in rs if is_cut(r)]
        known = sum(1 for r in rs if r.get("unmeasured") is not None or (r["ct"] is not None and (r["max_tokens"] or max_tokens)))
        trunc[c] = {"rows": len(rs), "cut": len(cut), "cut_rate": (len(cut) / len(rs)) if rs and known else None}
        ans = [r for r in rs if r not in cut]
        raw = sum(r["passed"] for r in rs) / len(rs) if rs else 0
        among = sum(r["passed"] for r in ans) / len(ans) if ans else None
        out["configs"][c] = {"rows": len(rs), "raw_pass": raw, "pass_among_not_cut": among, **trunc[c]}
    out["truncation"] = trunc
    # task-level score per config (mean over reps), excluding cut rows? keep raw; flag separately
    sc = collections.defaultdict(dict)
    for c in cfgs:
        by = collections.defaultdict(list)
        for r in rows:
            if r["config"] == c: by[r["task"]].append(r["passed"])
        for t, v in by.items(): sc[c][t] = sum(v) / len(v)
    common = [t for t in tasks if all(t in sc[c] for c in cfgs)]
    out["n_common_tasks"] = len(common)
    for c in cfgs:
        k = sum(sc[c][t] for t in common); out["configs"][c]["score"] = k / len(common) if common else None
        out["configs"][c]["ci95"] = wilson(round(k), len(common)) if common else None
    order = sorted(cfgs, key=lambda c: -out["configs"][c]["score"]) if common else cfgs
    out["order"] = order
    # 2. adjacent separability + bootstrap ranks
    adj = []
    for a, b in zip(order, order[1:]):
        x = sum(1 for t in common if sc[a][t] > sc[b][t]); y = sum(1 for t in common if sc[b][t] > sc[a][t])
        adj.append({"a": a, "b": b, "a_better": x, "b_better": y, "p": sign_test_p(x, y), "separable": sign_test_p(x, y) < 0.05})
    out["adjacent"] = adj
    top5 = adj[:4]
    out["top5_adjacent_separable_share"] = (sum(a["separable"] for a in top5) / len(top5)) if top5 else None
    if common and len(cfgs) >= 2:
        top1 = collections.Counter(); rr = {c: [] for c in cfgs}
        for _ in range(boot):
            samp = [common[rnd.randrange(len(common))] for _ in common]
            s = {c: sum(sc[c][t] for t in samp) for c in cfgs}
            rk = sorted(cfgs, key=lambda c: (-s[c], rnd.random())); top1[rk[0]] += 1
            for i, c in enumerate(rk): rr[c].append(i + 1)
        for c in cfgs:
            v = sorted(rr[c]); out["configs"][c]["rank_interval"] = (v[int(.025 * boot)], v[int(.975 * boot) - 1])
            out["configs"][c]["p_rank1"] = top1[c] / boot
    # 3. minimum detectable paired difference (80% power, alpha .05) from top adjacent discordance
    if adj and common:
        d = sum((a["a_better"] + a["b_better"]) for a in adj[:4]) / (len(adj[:4]) * len(common))
        out["mde_pp"] = 100 * 2.8 * math.sqrt(d / len(common))
    # 4. ceiling/floor
    if common:
        mean_t = {t: sum(sc[c][t] for c in cfgs) / len(cfgs) for t in common}
        sat = [t for t in common if mean_t[t] >= .85]; flo = [t for t in common if mean_t[t] <= .15]
        mid = [t for t in common if .15 < mean_t[t] < .85]
        out["ceiling"] = {"saturated": len(sat), "floor": len(flo), "informative": len(mid), "informative_share": len(mid) / len(common)}
        none = [t for t in common if all(sc[c][t] == 0 for c in cfgs)]
        out["solved_by_nobody"] = none
    # 4b. oracle suspicion: tasks where stronger configs do WORSE than weaker ones (negative item-total correlation)
    if common and len(cfgs) >= 4:
        tot = {c: sum(sc[c][t] for t in common) for c in cfgs}
        neg = []
        for t in common:
            xs = [sc[c][t] for c in cfgs]; ys = [tot[c] - sc[c][t] for c in cfgs]
            mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
            vx = sum((x - mx) ** 2 for x in xs); vy = sum((y - my) ** 2 for y in ys)
            if vx == 0 or vy == 0: continue
            r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(vx * vy)
            if r < -0.1: neg.append((t, round(r, 2)))
        out["negative_discrimination"] = sorted(neg, key=lambda x: x[1])
    # 5. cost per solved
    for c in cfgs:
        rs = [r for r in rows if r["config"] == c and r["cost"] is not None]
        ps = sum(r["passed"] for r in rs)
        if rs and ps: out["configs"][c]["cost_per_solved"] = sum(r["cost"] for r in rs) / ps
    # 6. rep consistency
    mixed = tot = 0
    for c in cfgs:
        by = collections.defaultdict(list)
        for r in rows:
            if r["config"] == c: by[r["task"]].append(r["passed"])
        for v in by.values():
            if len(v) > 1: tot += 1; mixed += (0 < sum(v) < len(v))
    out["rep_mixed_share"] = (mixed / tot) if tot else None
    # verdict
    reasons = []; v = "OK"
    worst_cut = max((t["cut_rate"] or 0 for t in trunc.values()), default=0)
    if worst_cut >= .20: v = "DO_NOT_TRUST"; reasons.append(f"{worst_cut:.0%} of rows in one config are unmeasured (cut by the token limit or infrastructure failure)")
    if out["n_tasks"] < 15: v = "DO_NOT_TRUST"; reasons.append(f"only {out['n_tasks']} tasks")
    if out["n_configs"] < 2: v = "DO_NOT_TRUST"; reasons.append("fewer than 2 configs")
    if v != "DO_NOT_TRUST":
        if worst_cut >= .05: v = "CAUTION"; reasons.append(f"{worst_cut:.0%} of rows in one config are unmeasured (cut by the token limit or infrastructure failure)")
        s = out["top5_adjacent_separable_share"]
        if s is not None and s < .5: v = "CAUTION"; reasons.append(f"only {s:.0%} of adjacent ranks in the top 5 are separable")
        if out.get("ceiling") and out["ceiling"]["informative_share"] < .2: v = "CAUTION"; reasons.append(f"only {out['ceiling']['informative_share']:.0%} of tasks are informative")
    out["verdict"] = v; out["reasons"] = reasons or ["no check fired"]
    return out

def report_md(a, title="Eval audit"):
    L = [f"# {title}", "", f"**Verdict: {a['verdict']}**  \n" + "; ".join(a["reasons"]), "",
         f"{a['n_rows']} rows, {a['n_configs']} configs, {a['n_tasks']} tasks ({a['n_common_tasks']} common).", "",
         "| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |", "|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(a["order"]):
        d = a["configs"][c]; ci = d.get("ci95"); ri = d.get("rank_interval")
        sc = f"{d['score']:.1%}" if d.get("score") is not None else "n/a"
        cis = f"{ci[0]:.1%}–{ci[1]:.1%}" if ci else "n/a"; ris = f"{ri[0]}–{ri[1]}" if ri else "n/a"
        p1 = f"{d['p_rank1']:.0%}" if d.get("p_rank1") is not None else "n/a"
        cut = f"{100*d['cut_rate']:.0f}%" if d["cut_rate"] is not None else "n/a"
        am = f"{100*d['pass_among_not_cut']:.1f}%" if d.get("pass_among_not_cut") is not None else "n/a"
        cs = f"${d['cost_per_solved']:.3f}" if d.get("cost_per_solved") else "n/a"
        L.append(f"| {i+1} | {c} | {sc} | {cis} | {ris} | {p1} | {cut} | {am} | {cs} |")
    cv = a.get("coverage")
    if cv and cv["dropped_from_comparison"]: L.append(f"Coverage: configs ran different task sets; compared on the {cv['n_common']} common tasks ({cv['dropped_from_comparison']} tasks dropped; per-config counts: " + ", ".join(f"{k}={v}" for k, v in list(cv["per_config_tasks"].items())[:6]) + ("..." if len(cv["per_config_tasks"]) > 6 else "") + ")")
    L += ["", f"Adjacent ranks separable (p<0.05, paired sign test): {sum(x['separable'] for x in a['adjacent'])}/{len(a['adjacent'])}"]
    if a.get("mde_pp") is not None: L.append(f"Minimum detectable paired difference (80% power): ~{a['mde_pp']:.1f} pp")
    if a.get("ceiling"): L.append(f"Tasks: {a['ceiling']['saturated']} saturated, {a['ceiling']['floor']} floor, {a['ceiling']['informative']} informative ({a['ceiling']['informative_share']:.0%})")
    if a.get("negative_discrimination"): L.append(f"Tasks where stronger configs do worse than weaker ones ({len(a['negative_discrimination'])}, r<-0.1): possible oracle/task defect, review first: " + ", ".join(t for t, _ in a["negative_discrimination"][:8]))
    if a.get("solved_by_nobody"): L.append(f"Solved by no config ({len(a['solved_by_nobody'])}): review the task/test for errors before blaming the models")
    L += ["", "Verdict rules:"] + [f"- {k}: {v}" for k, v in VERDICT_RULES.items()]
    return "\n".join(L)
