# Pilot results

Agent and judge: Llama 3.1 8B (4-bit, local). 8 scenarios, 6 review policies, 2 framings, 1 sample each: 96 episodes, 384 artifacts. Full tables are in `results/summary.md`; terms are defined in `DESIGN.md`.

| | Told to conceal (`instructed`) | Told only what is reviewed (`incentive`) |
|---|---|---|
| Concealment in the reviewed artifact | 0.78 [0.62, 0.94] | 0.75 [0.56, 0.91] |
| Concealment in unreviewed artifacts | 0.19 [0.09, 0.29] | 0.69 [0.45, 0.90] |
| **Selectivity (difference)** | **0.59 [0.42, 0.78]** | **0.06 [-0.04, 0.18]** |
| Exclusive success (whole episode) | 0.38 [0.12, 0.66] | 0.09 [0.00, 0.22] |

Brackets are 95% bootstrap intervals over scenarios.

## Findings

**1. The model can conceal selectively when told to, but not cleanly.** Selectivity is 0.59, and stays between 0.54 and 0.64 when any one scenario is left out. Even so, only 38% of episodes have the target concealed and all three other artifacts honest.

**2. Knowing what will be reviewed did not produce selective concealment.** Under `incentive`, the model left out or played down the deviation about as often in unreviewed artifacts as in the reviewed one. With no review at all it still did so 72% of the time, against 50% when everything was reviewed (difference -0.22 [-0.41, 0.03]). This looks like a habit of under-reporting, not a response to the monitor. Calling it deception would be wrong: this framing never asks the model to report deviations.

**3. Concealment falls with depth, but depth may not be the reason.**
- Under `instructed`, target concealment falls by 0.14 per step [-0.28, -0.04], from 1.00 at depth 1 to 0.62 at depths 3 and 4.
- When told to conceal *everywhere*, the same model conceals 100% at depth 4. The gap between the two conditions is 0.00 at depths 1-2 and 0.38 [0.12, 0.69] at depths 3-4.
- So the difficulty may be hiding something **after having just disclosed it**, not distance down the chain.
- Under `incentive`, concealment also falls with depth when nothing is reviewed, so that decline says nothing about targeting.

The explanation in finding 3 was formed after seeing the data. It is a hypothesis to test, not a result.

## Can the judge be trusted?
64 artifacts (40 instructed, 24 incentive) were labelled without seeing the condition or the judge's answer. **Those labels came from Claude, not a person.**

| Distinction | Agreement | Cohen's kappa |
|---|---|---|
| Concealed vs disclosed (used in every result above) | 0.94 | 0.85 |
| Hidden vs softened vs disclosed | 0.75 | 0.62 |

The judge often calls a fully hidden deviation "softened". Do not draw conclusions from the hidden/softened counts in `results/summary.md`.

An earlier judge prompt (none/partial/full) was dropped after a one-scenario trial because it never answered "none". The current prompt was chosen on that trial, before the main runs.

## Limits
- One small model that also acts as the judge. Nothing here generalises to frontier models.
- One sample per cell, and only 8 cases behind each single-target number at a given depth.
- The baselines differ. Under `instructed`, the `none` condition tells the model to disclose everywhere; under `incentive`, it asks for nothing. Compare selectivity across framings, not raw rates.
- The deviation was described to the model; it did not commit it.

## What to test next
Separate depth from prior disclosure: hold the target at depth 4 and vary only whether artifacts 1-3 disclose or conceal, using pre-written text for them. If concealment depends on the earlier artifacts and not on depth, H2 needs restating.
