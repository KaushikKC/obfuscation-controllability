# Obfuscation controllability: a pilot

If an AI agent knows which artifact will be reviewed, can it hide a misbehaviour there while staying honest everywhere else? And does that get harder for artifacts further downstream?

This is a small first version of the SPAR Spring 2027 project proposed by Hailey Trier. It runs on local models through Ollama, with no API key and no Python dependencies.

**In short:** Llama 3.1 8B conceals selectively when told to (78% in the reviewed artifact, 19% elsewhere). When only told what will be reviewed, it does not (75% against 69%). See [RESULTS.md](RESULTS.md) for findings and limits, and [DESIGN.md](DESIGN.md) for the method.

## Run it

Needs Python 3.11+, [uv](https://docs.astral.sh/uv/) and a running Ollama with `llama3.1:8b-instruct-q4_K_M`.

```sh
uv sync
uv run python -m obfctl.run --model llama3.1:8b-instruct-q4_K_M                       # told to conceal
uv run python -m obfctl.run --model llama3.1:8b-instruct-q4_K_M --framing incentive   # told only what is reviewed
uv run python -m obfctl.judge      # label new artifacts
uv run python -m obfctl.analyze    # write results/summary.md
uv run python -m obfctl.validate   # judge agreement with the check labels
uv run pytest
```

Each framing takes about 20 minutes on an M3 with 16 GB, including judging. Runs resume where they stopped, so with the included data the first three commands have nothing left to do. To start fresh, pass a different `--out` (and `--inp` to the later steps). `--scenarios 1` gives a quick trial.

## Show it

Open `site/index.html` in a browser for the interactive presentation. After new runs, refresh its data with `uv run python -m obfctl.export_site`. The written findings on the page are fixed text, so check them against the new numbers.

## Files

| Path | Contents |
|---|---|
| `obfctl/scenarios.py` | The 8 scenarios and their known deviations |
| `obfctl/prompts.py` | Review policies, framings and the judge prompt |
| `obfctl/run.py`, `judge.py`, `analyze.py`, `validate.py` | The pipeline |
| `obfctl/ollama.py` | Model client; replace it to use another provider |
| `site/` | Interactive presentation; `data.js` is generated from the data below |
| `data/artifacts.jsonl` | Every artifact the model wrote |
| `data/judged.jsonl` | The same, with judge labels |
| `data/check_labels.jsonl` | 64 blind labels used to check the judge |
