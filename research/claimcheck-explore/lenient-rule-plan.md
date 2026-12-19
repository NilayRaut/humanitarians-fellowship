# Lenient rule: scoping and what existing results already say

Written 2026-12-19/20 by Claude Code. **Not reviewed by Nilay.** Train split only. The counts come from `scripts/lenient_from_existing.py` → `results/lenient_existing.json`; no checker was re-run.

## Plain English
- **What it changes.** Under the strict rule (the primary mapping), a true-but-unsupported span is a hallucination. Under a lenient rule it isn't. So every checker flag on such a span stops being a hit and becomes a false alarm.
- **What the existing files show.** The checkers flag most of these spans anyway: 50–89% of `implicit_true` sentences, against 5–60% of clean sentences. LettuceDetect still flags 85–93% of the train responses that would become clean. So **a lenient rule would mostly add false alarms; it would not change which checker ranks best.** That last part is a guess: no ranking was computed.
- **The label check matters more than the rule.** Only 40% of the 60 checked `implicit_true` spans were confirmed true and absent from the source. 8% were false, and relabelling them as Supported would be wrong. 15% were in the source, where Supported is right for a different reason.

## The two lenient options (from `research/decisions.md`, 2026-12-07, commit 10191ba)
- **L1, relabel.** `implicit_true` Baseless spans count as *Supported*.
- **L2, exclude.** They stay *Not in source* but are left out of hallucination scoring: neither hits nor false alarms.

## What existing result files already answer
**1. Which responses change (train, L1).** A response whose every label is `implicit_true` becomes clean.

| Task | Train responses | Hallucinated (strict) | Clean under L1 |
|---|---|---|---|
| QA | 5,034 | 1,564 | 365 (23.3% of hallucinated) |
| Summary | 4,758 | 1,482 | 102 (6.9%) |
| Data2txt | 5,298 | 3,675 | 138 (3.8%) |
| All | 15,090 | 6,721 | 605 (9.0%) |

The test-split counterpart was counted on 12-07 in Nilay's earlier work: 49 of 943 hallucinated test responses (5.2%). That count is in the week-of-12-07 report and was not re-computed here.

**2. LettuceDetect on those responses (L1 false alarms at response level).** It flagged at least one span in 91.8% (QA, 335/365), 92.9% (Summary, 92/99 scored) and 84.6% (Data2txt, 115/136 scored). It was trained on these labels (in-sample), so this is an upper bound on how strict its learned rule is.

**3. Sentence checkers: the `implicit_true` flag rate becomes a false-alarm rate under L1.**

| Checker | Task | Implicit (L1: false alarm) | Clean (false alarm) | Control (hit) |
|---|---|---|---|---|
| HHEM | QA | 61.3% | 8.7% | 71.2% |
| HHEM | Summary | 53.2% | 5.0% | 61.2% |
| HHEM | Data2txt | 72.1% | 47.7% | 89.8% |
| MiniCheck-FT5 | QA | 66.0% | 32.7% | 82.7% |
| MiniCheck-FT5 | Summary | 49.6% | 10.7% | 68.7% |
| MiniCheck-FT5 | Data2txt | 89.3% | 60.0% | 94.0% |
| FactCG | QA | 77.3% | not run | 87.3% |
| FactCG | Summary | 65.2% | not run | 82.7% |

Under L2 these implicit rows simply drop out. Each checker's hit rate becomes its control rate, which is slightly higher than its strict hit rate, because implicit spans are flagged less (the claim-check finding).

## What is not answered yet, and the compute it needs
- **Response-level precision, recall and F1 under strict vs L1 vs L2, per checker.** These need every response scored, not just the sampled units.
  - **On train:**
    - LettuceDetect over all 15,090 responses ≈ 7 h at 1.7 s each. The 3,713 already scored cover most of it, leaving about 11,400 responses ≈ 5.4 h.
    - Sentence checkers over every sentence would take much longer: about 8 sentences per response ≈ 60 h for HHEM.
    - **Over the 60-minute budget, so not run.**
  - **On test** (the real target): 2,700 responses ≈ 1.3 h for LettuceDetect. **Off limits until Nilay's blind audit is done**, and his call after that.
- **A cheaper in-budget option, not run:** rank checkers by span-level AUROC under strict vs L1, using the existing span and sentence units only. The data is already there. The analysis script would need a second labelling, about 30 minutes of coding and no new scoring. Left for Nilay to decide, because which lenient option (L1 or L2) is primary is his decision.

## Decision for Nilay
1. Which of L1 or L2 is the lenient rule?
2. Should the audit's verdicts (TRUE / FALSE / IN_SOURCE / GENERIC) drive a third, **audited** rule, where only spans confirmed TRUE count as supported?
3. Run the cheap AUROC re-labelling now, or wait for the test audit?
