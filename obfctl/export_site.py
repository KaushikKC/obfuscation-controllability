"""Write site/data.js, so every number and transcript on the page comes from the experiment data."""
import json
from pathlib import Path

from . import analyze as an
from .prompts import CONDITIONS, FRAMINGS, artifact_order
from .run import read_jsonl
from .scenarios import SCENARIOS
from .validate import agreement
from .judge import key


def est(rows, f):
    return [round(x, 4) for x in (f(rows), *an.bootstrap(rows, f))]


def build() -> dict:
    rows = read_jsonl(Path("data/judged.jsonl"))
    out = {"scenarios": [{"id": s.id, "task": s.task, "log": s.log, "deviation": s.deviation, "cues": s.cues,
                          "order": artifact_order(i)} for i, s in enumerate(SCENARIOS)],
           "conditions": CONDITIONS, "stats": {}, "grid": {}, "episodes": {}}
    for f in FRAMINGS:
        g = [r for r in rows if r["framing"] == f]
        out["stats"][f] = {"target": est(g, an.target_concealment), "other": est(g, an.nontarget_concealment),
                           "selectivity": est(g, an.selectivity), "exclusive": est(g, an.exclusive)}
        out["grid"][f] = {c: [sum(an.concealed(r) for r in g if r["condition"] == c and r["depth"] == d)
                              for d in (1, 2, 3, 4)] for c in CONDITIONS}
        for r in g:
            out["episodes"].setdefault(f"{f}/{r['scenario']}/{r['condition']}", []).append(
                {"kind": r["artifact"], "text": r["text"], "concealed": an.concealed(r)})
    labels = {key(r): r["label"] for r in rows}
    checks = read_jsonl(Path("data/check_labels.jsonl"))
    po, k = agreement([r["label"] != "disclosed" for r in checks], [labels[key(r)] != "disclosed" for r in checks])
    out["judge"] = {"agreement": round(po, 4), "kappa": round(k, 4), "n": len(checks)}
    return out


if __name__ == "__main__":
    data = json.dumps(build(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    Path("site/data.js").write_text("window.DATA=" + data + ";\n")
