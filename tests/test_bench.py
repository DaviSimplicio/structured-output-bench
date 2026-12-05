import csv
import json

from bench import fixture
from demo import DATA, run


def test_case_results_and_repeated_fixture_output(tmp_path):
    report = tmp_path / "comparison.csv"
    first = run(fixture, report)
    assert first == run(fixture, report)
    statuses = {row["id"]: row["status"] for row in first["candidate"]}
    assert statuses == json.loads((DATA / "expected.json").read_text(encoding="utf-8"))
    with report.open(newline="", encoding="utf-8") as stream:
        assert len(list(csv.DictReader(stream))) == 6


def test_no_usage_information_stays_unknown(tmp_path):
    result = run(fixture, tmp_path / "comparison.csv")
    normal, *_, unknown = result["candidate"]
    assert normal["usage"] == {"eval_count": 12}
    assert unknown["usage"] is None
    assert all(row["cost"] is None for row in result["candidate"])


def test_regression_comparison_uses_candidate_results(tmp_path):
    result = run(lambda _: ('{"department":"support","priority":"normal"}', {}), tmp_path / "comparison.csv")
    assert result["baseline"][0]["status"] == "pass"
    assert result["candidate"][0]["status"] == "semantic_mismatch"
