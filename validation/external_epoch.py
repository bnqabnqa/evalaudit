"""Reads downloaded Epoch Inspect logs, writes normalized rows per benchmark to data/external/epoch_<bench>.jsonl and a per-log summary.
Unmeasured (pre-registered): stop_reason in {max_tokens, model_length} or the sample has an error."""
import json, sys, time, collections, re
from pathlib import Path
from inspect_ai.log import read_eval_log, read_eval_log_samples
S = Path.home() / ".hermes/cache/scratch"; OUT = Path("data/external"); OUT.mkdir(parents=True, exist_ok=True)
files = json.load(open(S / "epoch_files.json")); PASS = {"C", True, 1, 1.0}
summ = []; rows_by = collections.defaultdict(list)
for fn, bench, model in files:
    p = S / fn; t0 = time.time()
    try:
        head = read_eval_log(str(p), header_only=True); mt = getattr(head.eval.model_generate_config, "max_tokens", None) if head.eval.model_generate_config else None
        n = cut = err = 0
        for s in read_eval_log_samples(str(p), all_samples_required=False):
            sc = s.scores or {}; 
            if not sc: continue
            v = next(iter(sc.values())).value
            if isinstance(v, dict): v = next(iter(v.values()), None)
            out = s.output; stop = out.stop_reason if out else None
            u = (out.usage.output_tokens if out and out.usage else None)
            bad = bool(stop in ("max_tokens", "model_length")) or bool(s.error)
            cut += stop in ("max_tokens", "model_length"); err += bool(s.error); n += 1
            rows_by[bench].append({"task": str(s.id), "config": model, "passed": bool(v in PASS or (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 1.0)), "rep": s.epoch, "completion_tokens": u, "max_tokens": mt, "unmeasured": bad, "stop": stop})
        summ.append({"bench": bench, "model": model, "samples": n, "cut": cut, "error": err, "max_tokens_cfg": mt, "sec": round(time.time() - t0, 1)})
        print(bench[:14], model[:34], n, "cut", cut, "err", err, "cfg_max_tokens", mt, f"{time.time()-t0:.0f}s", flush=True)
    except Exception as e:
        summ.append({"bench": bench, "model": model, "error_reading": repr(e)[:150]}); print("READ FAIL", fn, repr(e)[:120], flush=True)
for b, rows in rows_by.items():
    with open(OUT / f"epoch_{re.sub('[^A-Za-z0-9]+','_',b)}.jsonl", "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
json.dump(summ, open(OUT / "epoch_summary.json", "w"), indent=1)
