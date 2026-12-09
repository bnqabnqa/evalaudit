import argparse, json, sys
from . import core
p = argparse.ArgumentParser(prog="evalaudit", description="Audit whether an eval can be trusted")
p.add_argument("path"); p.add_argument("--max-tokens", type=float, help="token limit used in the run (if no max_tokens column)")
p.add_argument("--map", nargs="*", default=[], help="column mapping, e.g. task=instance_id config=model passed=resolved ct=completion_tokens")
p.add_argument("--json", action="store_true"); p.add_argument("--title", default="Eval audit")
a = p.parse_args()
cols = dict(x.split("=", 1) for x in a.map)
res = core.audit(core.load(a.path, cols), max_tokens=a.max_tokens)
print(json.dumps(res, indent=1, default=str) if a.json else core.report_md(res, a.title))
