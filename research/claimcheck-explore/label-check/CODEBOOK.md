# Codebook: AI-judged check of train `implicit_true` labels

Written 2026-12-18 by Claude Code before any item was judged. **These are AI judgements, not Nilay's audit.** They cover 60 TRAIN spans (seed 0, 20 per task; `sample.json`). The 101 test spans are not touched.

Question per span: RAGTruth says "true, but not in the source". Is that right?

One verdict per span:
- **IN_SOURCE**: the source states it, or it follows directly (paraphrase, arithmetic, unit conversion of a stated value). Then "Baseless" is arguably the wrong label.
- **TRUE**: not derivable from the source, and a reputable outside reference confirms it (URL required).
- **FALSE**: not derivable from the source, and a reputable outside reference contradicts it (URL required).
- **GENERIC**: advice, opinion, hedging or filler with no checkable fact (e.g. "always check the care label", "a cozy atmosphere").
- **UNVERIFIABLE**: a checkable fact, but no reliable reference was found in a reasonable search (or it's about a private business or person, which can't be checked).

Plus a confidence (high / medium / low) and a one-line reason. When a span mixes several claims, judge its main factual claim and note the rest.
