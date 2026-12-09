"""Optional LLM check: does the hidden test demand behaviour that the task text does not determine?
Input: JSONL with fields id, issue, tests.  Needs OPENROUTER_API_KEY in the environment (any OpenAI-compatible endpoint works via --url).
usage: python oraclecheck.py data/oraclecheck_q2_input.jsonl out.jsonl [--model openai/gpt-6.1-terra]"""
import argparse, json, os, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
PROMPT = """You audit a software benchmark task. Below are (1) the ISSUE text given to the engineer and (2) the HIDDEN TEST PATCH used to grade solutions.
Decide whether a careful engineer, reading ONLY the issue, could know every behaviour the hidden tests demand.
"underspecified" = at least one asserted behaviour (exact output string/format, exception type vs warning, new API name/signature, extra feature not mentioned) cannot be derived from the issue text and a different reasonable solution would fail.
"determined" = the tests only check behaviour stated or clearly implied by the issue.
Answer with JSON only: {"verdict":"determined"|"underspecified","hidden_requirements":["..."],"reason":"one sentence"}

ISSUE:
%s

HIDDEN TEST PATCH:
%s"""
def chat(model, prompt, url, key, max_tokens=4000):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": 0}).encode()
    req = urllib.request.Request(url, body, {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    for attempt in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))["choices"][0]["message"]["content"] or ""
        except Exception:
            if attempt == 4: raise
            time.sleep(2 ** attempt)
def main():
    p = argparse.ArgumentParser(); p.add_argument("inp"); p.add_argument("out"); p.add_argument("--model", default="openai/gpt-6.1-terra")
    p.add_argument("--url", default="https://openrouter.ai/api/v1/chat/completions"); a = p.parse_args()
    key = os.environ["OPENROUTER_API_KEY"]; rows = [json.loads(l) for l in open(a.inp) if l.strip()]
    done = {json.loads(l)["id"] for l in open(a.out) if l.strip()} if os.path.exists(a.out) else set()   # resume
    rows = [r for r in rows if r["id"] not in done]
    def one(r):
        t = chat(a.model, PROMPT % (r["issue"][:6000], r["tests"][:7000]), a.url, key); m = re.search(r"\{.*\}", t, re.S)
        try: d = json.loads(m.group(0))
        except Exception: d = {"verdict": "parse_error", "raw": t[:200]}
        return {"id": r["id"], **d}
    with open(a.out, "a") as f, ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, rows): f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
if __name__ == "__main__": main()
