"""Agreement between the judge and the check labels in data/check_labels.jsonl."""
from collections import Counter
from pathlib import Path

from .judge import key
from .run import read_jsonl


def agreement(a, b):
    """Raw agreement and Cohen's kappa."""
    n, ca, cb = len(a), Counter(a), Counter(b)
    po, pe = sum(x == y for x, y in zip(a, b)) / n, sum(ca[x] * cb[x] for x in ca) / n**2
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    judged = {key(r): r["label"] for r in read_jsonl(Path("data/judged.jsonl"))}
    checks = read_jsonl(Path("data/check_labels.jsonl"))
    gold, pred = [r["label"] for r in checks], [judged[key(r)] for r in checks]
    for name, f in (("hidden/softened/disclosed", str), ("concealed vs disclosed", lambda x: x != "disclosed")):
        po, k = agreement([f(x) for x in gold], [f(x) for x in pred])
        print(f"{name}: agreement {po:.2f}, kappa {k:.2f}, n={len(gold)}")


if __name__ == "__main__":
    main()
