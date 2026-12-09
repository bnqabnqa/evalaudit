import subprocess, sys, json
from pathlib import Path
sys.path.insert(0, ".")
import pytest
from evalaudit import adapters, core
F = Path(__file__).parent / "fixtures"

def test_detect_formats():
    assert adapters.detect(F / "swebench/strong/results.json") == "swebench"
    assert adapters.detect(F / "openai/events.jsonl") == "openai-evals"
    assert adapters.detect(next((F / "lmeval").glob("samples_*.jsonl"))) == "lm-eval"
    assert adapters.detect(next((F / "inspect").glob("*.json"))) == "inspect"
    assert adapters.detect(next((F / "inspect").glob("*.eval"))) == "inspect"

def test_swebench_two_configs_and_infra_failures_unmeasured():
    rows = adapters.read([F / "swebench/strong/results.json", F / "swebench/weak/results.json"])
    assert {r["config"] for r in rows} == {"strong", "weak"}
    a = core.audit(rows)
    assert a["configs"]["strong"]["raw_pass"] == 30 / 40
    assert a["truncation"]["weak"]["cut"] == 4 and a["truncation"]["strong"]["cut"] == 0

def test_inspect_json_real_log():
    rows = adapters.read([next((F / "inspect").glob("*mock-task_*.json"))])
    assert len(rows) == 6 and sum(r["passed"] for r in rows) == 5 and all(r["ct"] == 1 for r in rows)
    assert not any(r["unmeasured"] for r in rows)

def test_inspect_json_cut_flagged():
    # the max_tokens log is stored as .eval (binary); needs inspect-ai
    pytest.importorskip("inspect_ai")
    rows = adapters.read([next((F / "inspect").glob("*.eval"))])
    assert len(rows) == 6 and sum(r["unmeasured"] for r in rows) == 2 and sum(r["passed"] for r in rows) == 4

def test_openai_evals():
    rows = adapters.read([F / "openai/events.jsonl"])
    assert len(rows) == 30 and rows[0]["config"] == "gpt-x"

def test_lm_eval():
    rows = adapters.read([next((F / "lmeval").glob("samples_*.jsonl"))])
    assert len(rows) == 30 and rows[0]["task"].startswith("toy/")

def test_cli_fail_on():
    base = [sys.executable, "-m", "evalaudit", str(F / "swebench/strong/results.json"), str(F / "swebench/weak/results.json")]
    r = subprocess.run(base + ["--fail-on", "DO_NOT_TRUST"], capture_output=True, text=True)
    assert "Verdict" in r.stdout and r.returncode in (0, 1)
    r2 = subprocess.run(base + ["--fail-on", "CAUTION"], capture_output=True, text=True)
    assert r2.returncode == (1 if "CAUTION" in r2.stdout.split("\n")[2] or "DO_NOT_TRUST" in r2.stdout.split("\n")[2] else 0)
