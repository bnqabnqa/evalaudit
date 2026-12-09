"""LLM check: does the hidden test demand behaviour that the task text does not determine? (optional module; uses the arena's llm.chat for caching/budget)
usage: python oraclecheck.py   -> data/oraclecheck_q2.jsonl"""
import json, sys, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
A = Path.home() / "Desktop/Ideas/species-agents/arena"; sys.path.insert(0, str(A))
import llm
JUDGE = "openai/gpt-6.1-terra"
PROMPT = """You audit a software benchmark task. Below are (1) the ISSUE text given to the engineer and (2) the HIDDEN TEST PATCH used to grade solutions.
Decide whether a careful engineer, reading ONLY the issue, could know every behaviour the hidden tests demand.
"underspecified" = at least one asserted behaviour (exact output string/format, exception type vs warning, new API name/signature, extra feature not mentioned) cannot be derived from the issue text and a different reasonable solution would fail.
"determined" = the tests only check behaviour stated or clearly implied by the issue.
Answer with JSON only: {"verdict":"determined"|"underspecified","hidden_requirements":["..."],"reason":"one sentence"}

ISSUE:
%s

HIDDEN TEST PATCH:
%s"""
def run():
    import pandas as pd  # run with the scratch venv python that has pandas
    l = pd.read_parquet(Path.home() / ".hermes/cache/scratch/lite.parquet").set_index("instance_id")
    ids = [d.name for d in (A / "q2/inst").iterdir() if d.is_dir()]
    llm.set_budget(2.0, tag="oraclecheck")
    out = Path("data/oraclecheck_q2.jsonl"); done = set()
    if out.exists(): done = {json.loads(x)["id"] for x in out.read_text().splitlines()}
    def one(i):
        r = l.loc[i]
        t = llm.chat(JUDGE, [{"role": "user", "content": PROMPT % (r.problem_statement[:6000], r.test_patch[:7000])}], max_tokens=4000, temperature=0.0, tag="oraclecheck", extra={"seed": 5})["text"]
        m = re.search(r"\{.*\}", t, re.S)
        try: d = json.loads(m.group(0))
        except Exception: d = {"verdict": "parse_error", "raw": t[:200]}
        return {"id": i, **d}
    todo = [i for i in ids if i not in done]
    with open(out, "a") as f, ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, todo): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
    print("spent", round(llm.spent("oraclecheck"), 3))
if __name__ == "__main__": run()
