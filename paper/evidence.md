# Evidence ledger for `draft.md` (2026-12-23)

Each claim in the draft maps to a source. Research-repo files are given with their branch and commit. Access states are `artifact inspected`, `full text read` (the relevant passage was found in the paper's text), `abstract read` and `not opened`.

## Our results

| Claim in draft | Source (branch @ commit) | State |
|---|---|---|
| Table 1 flag-rate gaps and CIs | `research/claimcheck-explore/results/tables.md` (feat/claimcheck-explore @ 4da7fa7) | Numbers re-computed by Nilay (VERIFICATION step 4) |
| LettuceDetect gap disappears in length bins | same file, `len*` rows; README "Checks added after seeing the results" | Artifact inspected |
| Clean-sentence flag rates 48–60% in Data2txt | `tables.md`: HHEM 47.7%, MiniCheck 60.0% | Artifact inspected |
| 84 subtle controls in QA + Summary | claimcheck-explore README | Artifact inspected; not re-derived 2026-12-23 |
| Table 2 (strict / L1 / L2, A(c,i)) | `results/lenient_auroc.md`, `lenient-auroc-results.md` (docs/lenient-rule-plan @ 3c7dd21); plan and predictions @ d5a6f78 | AI-run; A(c,i) matches `auroc.json` for HHEM and MiniCheck; not reviewed by Nilay |
| w, v weights; natural pure-sentence counts | `results/lenient_auroc.json` `natural_counts` | AI-run |
| v1 label pilot: 24/60 TRUE, κ 0.91, verdict counts | `label-check/` (feat/claimcheck-explore @ 4da7fa7) | AI raters; 6/60 re-checked by Claude (VERIFICATION step 5) |
| v2 label pilot: 32/120 TRUE, κ 0.84, verdict counts | `label-check-v2/README.md`, `agreement.txt` (feat/label-check-v2 @ bb736e1) | AI raters; none re-checked by a human |
| Pooled 56/180 = 31% (Wilson 24.8–38.2) | computed from v1 + v2 counts on 2026-12-23 | Arithmetic |
| 46 IN_SOURCE, 48 GENERIC, 11 FALSE (9 in Summary) pooled | v1 + v2 counts | Arithmetic |
| Two v1 FALSE are anachronisms | claimcheck-explore README / HANDOFF 12-18 | Artifact inspected |
| Swap: 85 → 34 true (40%, 30–51) → 29 pairs (QA 7, Summary 22); gate 60 | `research/swap-control/README.md` (feat/swap-control @ 2f0e134; plan @ cf018a9) | AI-built; not reviewed by Nilay; pair 29 and 41 URLs unchecked |
| Test counts: 101 (D2T 44, QA 46, Sum 11; 99 Subtle Baseless); 49/943 = 5.2% | `research/test-audit/test-counts.txt` (feat/test-audit-prep @ 94831de) | Counts only, no test text |
| 1,827 train `implicit_true` spans | `research/test-audit/README.md` (practice mode count) | Artifact inspected |
| Codebook rules for the audit | `research/test-audit/codebook.md` (feat/test-audit-prep @ a0cb4f7) | Fixed before any judging |
| LettuceDetect trains on `implicit_true` as positives; LettuceDetect v1 checkpoint selection | `detector-audit.md` (feat/claimcheck-explore) | Code read; checkpoint point is inferred, so the draft leaves it out |
| Predictions committed before checkers ran | `PREDICTIONS-claude.md`; VERIFICATION step 2 | Verified by Nilay |

## Outside sources

| Key | Claim in draft | Locator | State |
|---|---|---|---|
| niu2024 | Six LLMs, three tasks, four label types | ACL 2024 | Metadata checked 2026-12-19; split and span counts reproduced from the released data |
| gomezgarcia2026 | 1,928 of 14,289 gold spans (13.5% by count); cap of 90.5% char-overlap span recall; official split 15,090 / 2,700 | PDF text, abstract, §2.1 and line "1,928 of 14,289 gold spans" | Full text read 2026-12-23 |
| cao2022 | 862 extrinsic hallucinated entities: 441 factual, 421 non-factual | Table 3 | Full text read 2026-12-23. The table also lists 55 intrinsic. The source model (BART) is not re-checked, so the draft doesn't name it |
| qi2025 | LLM judges detect clearly non-factual content more easily than factual-but-unfaithful content | §5 RQ3, Figure 4 | Full text read 2026-12-23. **The earlier notes' 40.5% / 94.9% for GPT-4o were not found in the ACL text and were removed** |
| peisakhovsky2026 | Similar pattern; swap design | Not opened: arXiv HTML returned 404 | `[CITATION NEEDED]` stays in the draft |
| ding2025 | Out-Dependent class; mostly misclassified as faithful | Not re-opened 2026-12-23 | `[CITATION NEEDED]` stays |
| bao2025 | FaithBench "benign" class | Not re-opened | Metadata only |
| maynez2020 | Intrinsic vs extrinsic; faithfulness vs factuality | Not re-opened | Nilay read it 12-07 (hours log) |
| tamber2025 | HHEM-2.1-Open trained on RAGTruth train | §2 | Quote checked 12-18 (HANDOFF) |
| tang2024, lei2025, kovacs2025 | Training data of each checker | Not re-opened | Metadata only |
| dubanowska2025 | Task type drives much of the AUC | Not re-opened | Metadata only |
| kamoi2023 | WiCE claim–evidence pairs | Not re-opened | Used in the E′ pilot (feat/wice-pilot) |

## Access limits
- The fetch tool refused UNESCO, Britannica and the Wayback Machine.
- The arXiv HTML for 2509.22582 returned 404.
- ACL PDFs were read by local text extraction (`pdftotext`), not from the rendered pages.
