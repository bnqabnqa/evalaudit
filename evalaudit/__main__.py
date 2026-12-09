import argparse, json, sys
from . import core, adapters
p = argparse.ArgumentParser(prog="evalaudit", description="Audit whether an evaluation can be trusted. Formats: generic, inspect, swebench, openai-evals, lm-eval (auto-detected).")
p.add_argument("paths", nargs="+"); p.add_argument("--format", default="auto", choices=["auto", "generic", "inspect", "swebench", "openai-evals", "lm-eval"])
p.add_argument("--config", help="name for the configuration (single file only)"); p.add_argument("--metric", help="lm-eval metric (default: first of acc, exact_match, ...)")
p.add_argument("--scorer", help="Inspect scorer name (default: first)"); p.add_argument("--tasks", help="JSON list of task ids (swebench: full task universe)")
p.add_argument("--max-tokens", type=float, help="token limit used in the run (if rows have no max_tokens)")
p.add_argument("--map", nargs="*", default=[], help="generic column mapping, e.g. task=instance_id config=model passed=resolved ct=completion_tokens")
p.add_argument("--json", action="store_true"); p.add_argument("--title", default="Eval audit")
p.add_argument("--fail-on", choices=["CAUTION", "DO_NOT_TRUST"], help="exit with code 1 if the verdict is at least this bad (for CI)")
def main():
    a = p.parse_args()
    tasks = json.load(open(a.tasks)) if a.tasks else None
    rows = adapters.read(a.paths, a.format, a.config, a.metric, a.scorer, tasks, dict(x.split("=", 1) for x in a.map))
    if not rows: sys.exit("no rows read; check --format")
    res = core.audit(rows, max_tokens=a.max_tokens)
    print(json.dumps(res, indent=1, default=str) if a.json else core.report_md(res, a.title))
    rank = {"OK": 0, "CAUTION": 1, "DO_NOT_TRUST": 2}
    if a.fail_on and rank[res["verdict"]] >= rank[a.fail_on]: sys.exit(1)


if __name__ == "__main__":
    main()
