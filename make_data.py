"""Build input files for evalaudit demos from our runs and from public SWE-bench result lists."""
import json, re, sys
from pathlib import Path
S = Path.home() / ".hermes/cache/scratch"; A = Path.home() / "Desktop/Ideas/species-agents/arena"
# 1. our arena: final_test (8 models, 6000-token cap)
def jl(p): return [json.loads(l) for l in open(p) if l.strip()]
with open("data/arena_final_test.jsonl", "w") as f:
    for r in jl(A / "runs/final_test/results.jsonl"):
        if r.get("phase") == "final": f.write(json.dumps({"task": r["task"], "config": r["model"], "passed": r["passed"], "rep": r["rep"], "completion_tokens": r["ct"], "max_tokens": 6000, "cost": r["cost"]}) + "\n")
with open("data/arena_pre_final.jsonl", "w") as f:
    for r in jl(A / "runs/pre_final/results.jsonl"):
        f.write(json.dumps({"task": r["task"], "config": r["model"], "passed": r["passed"], "rep": r["rep"], "completion_tokens": r["ct"], "max_tokens": 6000, "cost": r["cost"]}) + "\n")
# 2. Q2 SWE-bench patches by 4 models (16000-token cap)
sys.path.insert(0, str(A / "q2")); import os; os.chdir(A / "q2")
src = open("analyze.py").read().replace("\nmain()\n", "\n"); ns = {"__file__": str(A / "q2/analyze.py")}; exec(compile(src, "analyze.py", "exec"), ns)
os.chdir(Path.home() / "Desktop/Ideas/species-agents/evalaudit")
n = 0
with open("data/q2_swebench_patches.jsonl", "w") as f:
    for iid in json.load(open(A / "q2/picked.json")):
        r = ns["load"](iid)
        if not r or not r["c"]["gold"]["applied"]: continue
        g = r["c"]["gold"]; f2p = r["meta"]["f2p"]; p2p = r["meta"]["p2p"]
        if not f2p or not all(g["eval"].get(x) for x in f2p): continue
        p2p_ok = [x for x in p2p if g["eval"].get(x)]
        if len(p2p_ok) < 3: continue
        for m in ["terra", "sol", "kimi", "qwen"]:
            x = r["c"][m]; meta = json.load(open(A / f"q2/inst/{iid}/patch_{m}.meta"))
            passed = bool(x["applied"] and all(x["eval"].get(t) for t in f2p) and all(x["eval"].get(t) for t in p2p_ok))
            f.write(json.dumps({"task": iid, "config": m, "passed": passed, "rep": 0, "completion_tokens": meta["ct"], "max_tokens": 16000, "cost": meta["cost"]}) + "\n"); n += 1
print("q2 rows", n)
# 3. public SWE-bench Lite / Verified: per-submission resolved lists (no tokens)
for name, rf, idf in (("lite", "lite_resolved.json", "lite_ids.json"), ("verified", "verified_resolved.json", "verified_ids.json")):
    R = json.load(open(S / rf)); ids = json.load(open(S / idf)); k = 0
    with open(f"data/swebench_{name}_public.jsonl", "w") as f:
        for sub, res in R.items():
            rs = set(res)
            for t in ids: f.write(json.dumps({"task": t, "config": sub, "passed": t in rs, "rep": 0}) + "\n"); k += 1
    print(name, k)
