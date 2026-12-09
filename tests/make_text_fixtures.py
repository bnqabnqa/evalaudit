"""Schema-derived fixtures (not captured from real runs): field names follow SWE-bench harness reporting.py, openai/evals record.py, lm-eval evaluator.py."""
import json, random
from pathlib import Path
f = Path(__file__).parent / "fixtures"; (f / "swebench").mkdir(parents=True, exist_ok=True); (f / "openai").mkdir(exist_ok=True); (f / "lmeval").mkdir(exist_ok=True)
ids = [f"repo__proj-{i}" for i in range(1, 41)]
def sb(name, res, infra=()):
    d = {"total_instances": 40, "submitted_instances": 40, "resolved_ids": sorted(res), "unresolved_ids": sorted(set(ids) - set(res) - set(infra)),
         "infra_failure_ids": sorted(infra), "submitted_ids": ids, "completed_ids": ids, "empty_patch_ids": [], "error_ids": [], "schema_version": 2}
    (f / "swebench" / name).mkdir(exist_ok=True); json.dump(d, open(f / "swebench" / name / "results.json", "w"), indent=1)
sb("strong", ids[:30]); sb("weak", ids[:12] + ids[30:34], infra=ids[36:40])
r = random.Random(2); fns = ["gpt-x"]
with open(f / "openai" / "events.jsonl", "w") as o:
    o.write(json.dumps({"spec": {"run_id": "r1", "completion_fns": fns, "eval_name": "demo.dev.v0"}}) + "\n")
    for i in range(30):
        o.write(json.dumps({"run_id": "r1", "event_id": i, "sample_id": f"demo.dev.{i}", "type": "match", "data": {"correct": r.random() < .7, "expected": "a", "picked": "a"}, "created_by": "", "created_at": "2026-12-09"}) + "\n")
    o.write(json.dumps({"final_report": {"accuracy": .7}, "run_id": "r1"}) + "\n")
with open(f / "lmeval" / "samples_toy_2026-12-09T10-00-00.jsonl", "w") as o:
    for i in range(30):
        ok = r.random() < .6
        o.write(json.dumps({"doc_id": i, "doc": {"q": i}, "target": "a", "arguments": [], "resps": [[["a"]]], "filtered_resps": [["a"]], "filter": "none", "metrics": ["acc"], "acc": 1.0 if ok else 0.0, "doc_hash": "x"}) + "\n")
print("ok")
