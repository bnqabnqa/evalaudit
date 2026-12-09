"""Readers for common evaluation log formats -> normalized rows (task, config, passed, rep, ct, max_tokens, cost, unmeasured).
Formats: generic (jsonl/csv), inspect (Inspect AI .eval/.json), swebench (harness results.json or SWE-bench/experiments results.json),
openai-evals (events jsonl), lm-eval (lm-evaluation-harness samples_*.jsonl). Only documented fields are read; see README for each format's limits."""
import json, os, re
from pathlib import Path
from . import core

PASS_VALUES = {"C", "CORRECT", True, 1, 1.0}
CUT_REASONS = {"max_tokens", "model_length"}

def _row(task, config, passed, rep=0, ct=None, max_tokens=None, cost=None, unmeasured=None):
    return {"task": str(task), "config": str(config), "passed": bool(passed), "rep": rep, "ct": ct, "max_tokens": max_tokens, "cost": cost, "unmeasured": unmeasured}

def detect(path):
    p = str(path)
    if p.endswith(".eval"): return "inspect"
    try:
        with open(p) as f: head = f.read(4096)
    except UnicodeDecodeError: return "inspect"
    h = head.lstrip()
    if h.startswith("{"):
        first = h.split("\n", 1)[0]
        try: d = json.loads(first)
        except Exception: d = None
        if d is not None and isinstance(d, dict):
            if "spec" in d or ("type" in d and "sample_id" in d and "data" in d): return "openai-evals"
            if "doc_id" in d and ("filtered_resps" in d or "resps" in d): return "lm-eval"
            if "task" in d and "passed" in d and "config" in d: return "generic"
        if '"samples"' in head and '"eval"' in head: return "inspect"
        if '"resolved_ids"' in head or '"resolved"' in head or '"submitted_ids"' in head or '"completed_ids"' in head: return "swebench"
        try:
            d = json.load(open(p))
            if isinstance(d, dict) and ("resolved_ids" in d or "resolved" in d): return "swebench"
            if isinstance(d, dict) and "samples" in d and "eval" in d: return "inspect"
        except Exception: pass
    return "generic"

# ---------- SWE-bench ----------
def read_swebench(path, config=None, tasks=None):
    d = json.load(open(path)); name = config or (Path(path).parent.name if Path(path).name in ("results.json", "report.json") else Path(path).stem)
    resolved = set(d.get("resolved_ids") or d.get("resolved") or [])
    universe = set(tasks or [])
    for k in ("submitted_ids", "completed_ids", "unresolved_ids", "empty_patch_ids", "error_ids", "incomplete_ids", "no_generation", "no_logs", "generated", "applied", "unresolved"):
        universe |= set(d.get(k) or [])
    universe |= resolved
    has_infra = "infra_failure_ids" in d; infra = set(d.get("infra_failure_ids") or [])
    return [_row(t, name, t in resolved, unmeasured=((t in infra) if has_infra else None)) for t in sorted(universe)]

# ---------- Inspect ----------
def _inspect_samples(path):
    if str(path).endswith(".eval"):
        try: from inspect_ai.log import read_eval_log
        except ImportError: raise SystemExit("Reading .eval files needs `pip install inspect-ai`; or write logs as .json (--log-format json).")
        log = read_eval_log(str(path)); d = log.model_dump(mode="json")
    else: d = json.load(open(path))
    return d

def read_inspect(path, scorer=None, config=None):
    d = _inspect_samples(path); ev = d.get("eval", {}); model = config or ev.get("model", "unknown"); task = ev.get("task", "task")
    rows = []; partial = 0
    for s in d.get("samples") or []:
        scores = s.get("scores") or {}
        if not scores: continue
        sc = scores.get(scorer) if scorer else next(iter(scores.values()))
        if sc is None: continue
        v = sc.get("value")
        if isinstance(v, dict): raise SystemExit("Multi-valued scores are not supported; choose a scorer with a single value (--scorer).")
        if v == "P": partial += 1
        out = s.get("output") or {}; ch = (out.get("choices") or [{}]); stop = ch[0].get("stop_reason") if ch else None
        usage = out.get("usage") or {}; err = s.get("error")
        rows.append(_row(f"{task}/{s['id']}", model, v in PASS_VALUES or (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 1.0),
                         rep=s.get("epoch", 1), ct=usage.get("output_tokens"), unmeasured=bool(stop in CUT_REASONS or err)))
    return rows

# ---------- OpenAI evals ----------
def read_openai_evals(path, config=None):
    cfg = config; rows = []; seen = {}
    for line in open(path):
        if not line.strip(): continue
        d = json.loads(line)
        if "spec" in d:
            sp = d["spec"]; fns = sp.get("completion_fns") or []
            cfg = cfg or (",".join(map(str, fns)) if fns else Path(path).stem)
            continue
        if d.get("type") == "match" and d.get("sample_id") is not None:
            sid = d["sample_id"]; seen[sid] = seen.get(sid, -1) + 1
            rows.append(_row(sid, cfg or Path(path).stem, bool(d["data"].get("correct")), rep=seen[sid]))
    return rows

# ---------- lm-evaluation-harness ----------
METRIC_PREF = ["acc", "exact_match", "pass@1", "acc_norm", "f1"]
def read_lm_eval(path, metric=None, config=None):
    m = re.match(r"samples_(.+?)_\d{4}-\d{2}-\d{2}T", Path(path).name); task = m.group(1) if m else Path(path).stem
    rows = []; chosen = metric
    for line in open(path):
        if not line.strip(): continue
        d = json.loads(line)
        if chosen is None:
            names = d.get("metrics") or []
            chosen = next((x for x in METRIC_PREF if x in names), (names[0] if names else None))
            if chosen is None: raise SystemExit("No metric found in samples; pass --metric")
        key = chosen if chosen in d else None
        if key is None: continue
        v = d[key]; rows.append(_row(f"{task}/{d['doc_id']}", config or Path(path).parent.name or Path(path).stem, bool(v) and float(v) >= 1.0))
    return rows

def read(paths, fmt="auto", config=None, metric=None, scorer=None, tasks=None, cols=None):
    rows = []
    for p in paths:
        f = detect(p) if fmt == "auto" else fmt
        if f == "swebench": rows += read_swebench(p, config if len(paths) == 1 else None, tasks)
        elif f == "inspect": rows += read_inspect(p, scorer, config if len(paths) == 1 else None)
        elif f == "openai-evals": rows += read_openai_evals(p, config if len(paths) == 1 else None)
        elif f == "lm-eval": rows += read_lm_eval(p, metric, config if len(paths) == 1 else None)
        else: rows += core.load(p, cols)
    return rows
