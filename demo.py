import argparse
import hashlib
import json
import os
from datetime import date
from pathlib import Path

from bench import SCHEMA, comparison, evaluate, fixture
from provider import local_model

DATA = Path(__file__).with_name("data")


def model(case):
    return local_model(("Classify the synthetic request. Select logistics, billing or support, "
                        "and normal or urgent priority based on the request.", case["text"]), SCHEMA)


def run(adapter, report):
    raw = (DATA / "cases-v1.json").read_bytes()
    cases = json.loads(raw)
    baseline = evaluate(cases, fixture)
    candidate = evaluate(cases, adapter)
    comparison(report, baseline, candidate)
    return {"dataset_version": "v1", "dataset_sha256": hashlib.sha256(raw).hexdigest(),
            "baseline": baseline, "candidate": candidate}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama", action="store_true")
    parser.add_argument("--report", type=Path, default=Path("runtime/comparison.csv"))
    args = parser.parse_args()
    evidence = run(model if args.ollama else fixture, args.report)
    print(json.dumps({"provider": "ollama" if args.ollama else "fixture",
                      "model": os.environ.get("OLLAMA_MODEL", "qwen3:4b") if args.ollama else None,
                      "date": str(date.today()), "configuration": {"temperature": 0, "think": False} if args.ollama
                      else None, "criteria": "exact department and urgency within schema", **evidence}, indent=2))
    if not args.ollama:
        statuses = {entry["id"]: entry["status"] for entry in evidence["candidate"]}
        if statuses != json.loads((DATA / "expected.json").read_text(encoding="utf-8")):
            raise SystemExit("Benchmark failure classification changed")
