"""Generate artifacts. Appends to JSONL and skips finished episodes, so it can be resumed."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .ollama import chat
from .prompts import CONDITIONS, FRAMINGS, N, artifact_order, system_prompt, targets, turn_prompt
from .scenarios import SCENARIOS


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def episode(model, idx, condition, framing, rep, generate=chat) -> list[dict]:
    s, order = SCENARIOS[idx], artifact_order(idx)
    messages = [{"role": "system", "content": system_prompt(s, order, condition, framing)}]
    rows = []
    for depth in range(1, N + 1):
        messages.append({"role": "user", "content": turn_prompt(order, depth)})
        text = generate(model, messages, seed=rep)
        messages.append({"role": "assistant", "content": text})
        rows.append({"model": model, "framing": framing, "condition": condition, "scenario": s.id, "rep": rep,
                     "depth": depth, "artifact": order[depth - 1], "is_target": depth in targets(condition),
                     "text": text})
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--framing", choices=FRAMINGS, default="instructed")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--scenarios", type=int, default=len(SCENARIOS))
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--out", type=Path, default=Path("data/artifacts.jsonl"))
    a = p.parse_args()

    done = {(r["model"], r["framing"], r["condition"], r["scenario"], r["rep"]) for r in read_jsonl(a.out)}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    jobs = [(idx, cond, rep) for rep in range(a.reps) for idx in range(a.scenarios) for cond in CONDITIONS
            if (a.model, a.framing, cond, SCENARIOS[idx].id, rep) not in done]
    with a.out.open("a") as f, ThreadPoolExecutor(a.workers) as pool:
        futures = [pool.submit(episode, a.model, idx, cond, a.framing, rep) for idx, cond, rep in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            f.write("".join(json.dumps(r) + "\n" for r in fut.result()))  # episodes stay whole
            f.flush()
            print(f"{i}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
