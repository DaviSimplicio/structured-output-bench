import csv
import json
import re

from provider import ProviderFailure

DOMAINS = ["logistics", "billing", "support"]
PRIORITIES = ["normal", "urgent"]
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["department", "priority"], "properties": {
    "department": {"type": "string", "enum": DOMAINS}, "priority": {"type": "string", "enum": PRIORITIES},
}}


def valid(value):
    return (isinstance(value, dict) and set(value) == {"department", "priority"}
            and value["department"] in DOMAINS and value["priority"] in PRIORITIES)


def fixture(case):
    if case["fixture"] is None:
        raise ProviderFailure("provider_timeout")
    return case["fixture"], case.get("usage", {})


def evaluate(cases, adapter):
    evidence, identifiers = [], set()
    for case in cases:
        identifier = case["id"]
        if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,39}", identifier) or identifier in identifiers:
            raise ValueError("Invalid or duplicate case identifier")
        if not valid(case["expected"]) or not 0 < len(case["text"]) <= 1000:
            raise ValueError("Invalid input fixture")
        identifiers.add(identifier)
        actual, usage = None, {}
        try:
            raw, usage = adapter(case)
            actual = json.loads(raw)
            if not valid(actual):
                status = "schema_failure"
            elif actual != case["expected"]:
                status = "semantic_mismatch"
            else:
                status = "pass"
        except ProviderFailure as exc:
            status = str(exc)
        except (ValueError, TypeError):
            status = "invalid_json"
        counts = {key: value for key, value in usage.items()
                  if key in {"prompt_eval_count", "eval_count"} and type(value) is int and value >= 0}
        evidence.append({"id": identifier, "status": status, "observed": actual,
                         "usage": counts or None, "cost": None})
    return evidence


def comparison(path, baseline, candidate):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["case", "baseline", "candidate", "disagrees", "usage", "monetary_cost"])
        for old, new in zip(baseline, candidate, strict=True):
            writer.writerow([old["id"], old["status"], new["status"],
                             old["status"] != new["status"], json.dumps(new["usage"]), "unknown"])
