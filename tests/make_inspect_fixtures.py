"""Generates REAL Inspect logs (.eval and .json) with the mockllm provider. Needs `pip install inspect-ai`. Fixed outputs, no network."""
import sys, shutil
from pathlib import Path
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.model import get_model, ModelOutput
from inspect_ai.scorer import match
from inspect_ai.solver import generate
out = Path(__file__).parent / "fixtures"; (out / "inspect").mkdir(parents=True, exist_ok=True)
samples = [Sample(input=f"q{i}", target=str(i), id=f"s{i}") for i in range(6)]
def run(name, answers, fmt):
    outs = []
    for a, stop in answers:
        o = ModelOutput.from_content("mockllm/model", a, stop_reason=stop); outs.append(o)
    model = get_model("mockllm/model", custom_outputs=outs)
    eval(Task(dataset=samples, solver=generate(), scorer=match(), name=name), model=model, log_dir=str(out / "inspect"), log_format=fmt, display="none", max_tokens=100)
# model A: 5/6 correct; model B: 2 cut by max_tokens, 2 correct
run("mock_task", [("0", "stop"), ("1", "stop"), ("2", "stop"), ("3", "stop"), ("4", "stop"), ("x", "stop")], "json")
run("mock_task_cut", [("0", "stop"), ("1", "stop"), ("2", "max_tokens"), ("3", "max_tokens"), ("x", "stop"), ("y", "stop")], "eval")
print(sorted(p.name for p in (out / "inspect").iterdir()))
