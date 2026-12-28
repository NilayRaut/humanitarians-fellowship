# Test audit predictions

**Disclosure (added 2026-12-27, before any test span was judged).** These predictions are AI-assisted. An AI assistant generated both the wording and the numbers (28%, 20–38%, 40%). They are not independently authored by the auditor, and "I" and "my" below should be read with that in mind. The text below is unchanged from the first commit (b1fb797).

**P1 (primary):** share of the 101 test spans judged TRUE_NOT_IN_SOURCE: **28% (range 20–38%)**.

Why I expect this:

The two training pilots found TRUE rates of 40% and 27%. I expect the test set to be closer to the second pilot's result, around 28%. The difference between the pilots suggests meaningful variation in the distribution of claims and their verifiability. I expect some test spans to be IN_SOURCE or GENERIC rather than genuinely true external facts. I therefore anticipate a TRUE rate below the first pilot's result, but not dramatically lower than the second.

**P2 (by task):** which task has the highest TRUE share? **Summary**. Lowest? **Data2txt**.

Why:

Summary claims are more likely to contain independently verifiable factual assertions, making them stronger candidates for TRUE_NOT_IN_SOURCE. Data2txt contains descriptions of source material, including reviews, where claims can frequently be checked directly against the source or turn out to be generic. I expect this to produce a lower proportion of TRUE verdicts in Data2txt.

**P3 (optional):** share "label wrong" (IN_SOURCE + CONTRADICTED_BY_SOURCE + FALSE): **40%**.

**What would surprise me:**

A TRUE_NOT_IN_SOURCE rate above 45% or below 15% would substantially challenge my expectations. I would also be surprised if Data2txt had the highest TRUE rate, given the source-grounded nature of its claims. A result where most spans are IN_SOURCE rather than TRUE_NOT_IN_SOURCE would suggest that the original Baseless classification has a more fundamental problem than I anticipate.

**Date written:** 2026-12-27 (before any test span was shown).
