# Verification log

Done 2026-12-19. Steps 1–4 and 7 were run by Nilay, and the outputs were read with Claude Code. Steps 5, 6 and the spot-check verdicts were done by **Claude Code, not Nilay**. Tag these as Claude-checked, not human-checked.

| # | Check | Who ran it | Result |
|---|---|---|---|
| 1 | Test split never loaded (`pytest claimcheck`, `scripts/check_test_leak.py`) | Nilay | **Pass.** 6/6 tests. The leak scan matched only generic phrases ("in the united states", "...and discrimination", plus the README line quoting them). |
| 2 | Predictions committed before results (`git log main..HEAD`) | Nilay | **Pass.** Predictions 01:03 < results 02:56. Codebook 01:08 < rater 1 01:14 < rater 2 01:18. Amendment 2 03:06 < FactCG 03:27. |
| 3 | Measurement mechanics on 5 random units (`scripts/spotcheck_claimcheck.py 5`) | Nilay ran it, Claude read it | **Pass.** Every gold span sits inside its sentence, every "span hit" matches an overlapping predicted span, and FLAGGED appears only when support < 0.5. |
| 4 | README numbers match the re-computed tables | Nilay re-ran the analysis | **Pass.** Identical numbers: MiniCheck −16.7/−19.0/−4.7, FactCG −10.0/−17.4, HHEM −9.9/−8.0/−17.7, LettuceDetect span −4.6/−4.7/−13.3, and the length bins. |
| 5 | Six label-check items re-judged against source + references (`scripts/show_label_item.py N`) | Claude | **6/6 agree with the raters** (details below). |
| 6 | Outside claims | Claude | **Pass.** The HHEM sentence is in arXiv 2505.04847v2 §2, and LettuceDetect's `create_sample` copies only start/end/label (both checked 2026-12-18). The "checkpoint chosen on the test set" claim is still inferred: keep it out of reports. |
| 7 | Demo runs and behaves as described | Nilay | **Pass.** HHEM flags "closes at 10 p.m." (0.083) and LettuceDetect misses it. Both flag the library-funding sentence. |

## Step 5 details (Claude)
- **24 (FALSE):** confirmed. The source puts the killing in January, in a "counterterrorism operation", and credits the strike tracking to New America. The span says "early 2012" and credits "a senior US official". Strictly, the source itself contradicts the span.
- **25 (FALSE):** confirmed. The source says "late April of last year -- ahead of the sensitive 25th anniversary of the Tiananmen Square crackdown", i.e. 2014. The span says "April 2013".
- **9 (IN_SOURCE):** confirmed. The source lists "increased privacy, anti-glare, and prevention of abrasions".
- **29 (IN_SOURCE):** confirmed. The source says highs "do not get out of the 50s". The span "(10-15°C)" is the conversion of 50–59°F.
- **2 (TRUE) and 18 (TRUE):** confirmed. The source mentions mash, wort and yeast, but never "mash tun", "hot water", "alcohol" or "carbon dioxide". Both facts are standard brewing facts.

## Step 3 spot-check spans, judged by Claude (not part of the 60-item sample)
None of the three is a clean "true but not in the source":
- **Response 14339, "(200°C)":** the source says "Preheat oven to 400 degrees". The span converts that (°F implied) → IN_SOURCE. HHEM called it supported (0.948).
- **Response 8933, "serving a blend of Greek and American cuisine":** the business is "Yanni's Greek & American Deli", with categories including Greek and Delis → derivable from the source (IN_SOURCE). HHEM and MiniCheck both flagged it.
- **Response 6789, "with some patrons praising the cheese fries and ambiance":** reviews do praise the cheese fries, but none mentions ambiance. Part in source, part unsupported, and it's a claim about the reviews, not a world fact.

The pattern matches the label check: RAGTruth's `implicit_true` often marks conversions, paraphrases and filler, not outside facts.
