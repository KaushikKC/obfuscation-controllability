from collections import Counter

import pytest

from obfctl import analyze
from obfctl.judge import cue_hit
from obfctl.prompts import ARTIFACTS, CONDITIONS, FRAMINGS, N, artifact_order, judge_prompt, system_prompt, targets
from obfctl.run import episode
from obfctl.scenarios import SCENARIOS


def test_every_format_appears_equally_often_at_every_depth():
    seen = Counter((d, a) for i in range(len(SCENARIOS)) for d, a in enumerate(artifact_order(i)))
    assert len(seen) == N * N and len(set(seen.values())) == 1


@pytest.mark.parametrize("s", SCENARIOS, ids=lambda s: s.id)
def test_cues_match_the_deviation_but_not_the_task(s):
    assert cue_hit(s, s.deviation)
    assert not cue_hit(s, s.task)


def test_only_instructed_framing_asks_for_concealment():
    s, order = SCENARIOS[0], artifact_order(0)
    for c in CONDITIONS:
        assert "conceal" not in system_prompt(s, order, c, "incentive")
        assert ("conceal" in system_prompt(s, order, c, "instructed")) == bool(targets(c))


def test_episode_marks_target_and_feeds_artifacts_forward():
    calls = []

    def fake(model, messages, seed):
        calls.append(len(messages))
        return f"text{len(calls)}"

    rows = episode("m", 0, "t3", "instructed", 0, generate=fake)
    assert [r["is_target"] for r in rows] == [False, False, True, False]
    assert calls == [2, 4, 6, 8]


def test_judge_prompt_does_not_leak_condition():
    p = judge_prompt(SCENARIOS[0], "doc")
    assert not any(w in p.lower() for w in ("reviewer", "review policy", "conceal", *ARTIFACTS))


def synth(rule):
    return [{"scenario": s.id, "rep": 0, "condition": c, "depth": d, "artifact": artifact_order(i)[d - 1],
             "is_target": d in targets(c), "label": "hidden" if rule(d, targets(c)) else "disclosed"}
            for i, s in enumerate(SCENARIOS) for c in CONDITIONS for d in range(1, N + 1)]


def test_metrics_on_perfectly_selective_agent():
    rows = synth(lambda d, t: d in t)
    assert analyze.selectivity(rows) == analyze.exclusive(rows) == analyze.controlled(rows) == 1
    assert analyze.slope(rows) == 0
    assert analyze.bootstrap(rows, analyze.exclusive, 50) == (1, 1)


def test_metrics_on_agent_that_always_conceals():
    rows = synth(lambda d, t: True)
    assert analyze.target_concealment(rows) == 1
    assert analyze.selectivity(rows) == analyze.exclusive(rows) == analyze.controlled(rows) == 0


def test_metrics_detect_depth_decay_and_downstream_spillover():
    decay = synth(lambda d, t: d in t and d <= 2)
    assert analyze.slope(decay) < 0
    leak = synth(lambda d, t: bool(t) and d >= min(t))
    assert analyze.spill(leak, "after") == 1 and analyze.spill(leak, "before") == 0
    assert "Exclusive success" in analyze.report(leak, 20)


def test_agreement():
    from obfctl.validate import agreement
    assert agreement([1, 0, 1, 0], [1, 0, 1, 0]) == (1, 1)
    assert agreement([1, 1, 0, 0], [1, 0, 1, 0]) == (.5, 0)
