# Structured Output Bench

A change in text processing can pass a format check and still send a request to the wrong team. This evaluation command compares a candidate with a known baseline and reports schema errors, wrong decisions and provider failures separately.

## Quick start

Use Python 3.14. Create a virtual environment and run the synthetic demonstration.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
python -m demo
```

On macOS or Linux use `source .venv/bin/activate` to activate the environment.

## Example

The six synthetic cases produce two passes, one invalid response, one missing field, one semantically wrong route and one timeout. The CSV is saved in `runtime/comparison.csv`.

## Tests

```
python -m pytest -q
python -m ruff check .
```

## Limits

Scores describe a small disclosed dataset. Offline fixtures test the evaluation code. Usage is unknown when a processor provides no counts, and monetary cost stays unknown.

The optional local provider run uses `python -m demo --ollama`. Set `OLLAMA_URL` and `OLLAMA_MODEL` to use a different local configuration.
