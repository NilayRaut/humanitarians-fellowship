# Research decisions log

These are dated decisions about the research direction and method, newest first. Each one was made by Nilay. Recorded with Claude Code assistance.

## 2026-12-12
- **The two pilots decide the direction.** The E′ pilot counts WiCE claim pairs against a bar of 200, and the audit pilot hand-audits 10 `implicit_true` spans with timing. The direction stays as it is until both are done. See [direction-review-2026-12-11.md](direction-review-2026-12-11.md).
- **E′ uses the tight rule as its primary count.** A claim counts only if a deleted fact was actually in the article before deletion. This was decided before any hand judgements. See [wice-pilot-notes.md](wice-pilot-notes.md) on branch `feat/wice-pilot` (PR #2).

## 2026-12-07
- **Label mapping, strict rule.** The strict rule ignores `implicit_true` for every label type:
  - Baseless spans map to *Not in source*.
  - Conflict spans map to *Contradicted*.
  - Nothing is dropped. The mapped output keeps the original RAGTruth fields (`label_type`, `implicit_true`, `due_to_null`) as columns next to the strict verdict, so the lenient rule and the audit can still read them.
- **Hand audit scope.** The audit stays at the 101 test-split `implicit_true` spans; the train split won't be hand-audited.
- **Still open:** how the lenient rule treats `implicit_true` Baseless spans. One option relabels them as *Supported*. The other keeps them as *Not in source* and leaves them out of hallucination scoring.

## 2026-12-06
- **Pivot.** The direction changed from paraphrase-consistency vs claim-level checking to RAGTruth's `implicit_true` spans: are they actually correct, and do detectors penalise them because of training and labelling policy rather than skill? The reasons for dropping the earlier idea are in [direction-review-2026-12-11.md](direction-review-2026-12-11.md).
- **Strict grounding is the primary label mapping.** The lenient rule runs regardless of the strict results. This was committed in advance so the choice of rule can't depend on the results.

## Disclosure
Before pre-registering, Nilay saw 6 of the 101 test `implicit_true` spans: responses 15465, 15557, 214, 3608, 8907 and 8766.
