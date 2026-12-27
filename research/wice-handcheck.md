# WiCE hand check: 25 sampled survivors

Sample from `scripts/wice_sample.py` (seed 0, pool of 284 train + test survivors). Item details: `data/wice-handcheck/00-sample.txt`; remaining evidence per item: `data/wice-handcheck/<id>.txt` (both gitignored, regenerate with the script).

A pair counts only if Clean swap = yes and Leftover support = no.

Primary count uses the tight rule (pool 233; see `wice-pilot-notes.md`). Items marked "fails tight rule" are judged but left out of the main rate.

- **Clean swap:** is there a missing fact you could replace with a same-type value (date for date, name for name)? yes / no
- **Leftover support:** does the remaining evidence still support the claim (alias, paraphrase, inferable fact)? yes / no / can't tell
- **Time:** per item.

**Judged by Claude Code (Opus 5.5) and Nilay, 2026-12-12.** Claude judged all 25. Nilay reviewed items 1-15 and decided item 23. Items 16-22 and 24-25 are Claude's judgements only. Time is the wall-clock gap in seconds between the tool calls that opened each item. It is not an estimate of how long a person takes. Item 1's start stamp was lost.

| # | id | Clean swap | Leftover support | Time (s, Claude) | Notes |
|---|---|---|---|---|---|
| 1 | train18088 | yes | no | n/r | Author name, quote and byline all deleted; GQ and The Divine survive but not who wrote the line. Swap "Joshua Rivera". |
| 2 | train38245 | yes | no | 3 | Kate Fleetwood gone; 2018, Hill-Gibbins and Lyttelton survive. Swap the actor. |
| 3 | train38368 | no | yes | 9 | Only "James Michael" missing; "Tyler", "Gunther" and the Rembrandts performance survive ([0], [48], [50]). |
| 4 | train39117 | yes | no | 5 | Broomloan Stand gone ("Old Firm" ≈ Rangers-Celtic derbies, survives as paraphrase). Swap the stand. |
| 5 | test03568 | yes | no | 4 | Nickname gone; only "Too much sex beats Boris" headline and "Boom-Boom Boris" remain. Swap the nickname. |
| 6 | test03300 | no | no | 10 | fails tight rule. Listed fact 460 is a unit conversion never in the source. The real deleted facts (23 lb, 18 in, Mach 7) aren't listed: digits match elsewhere as substrings. |
| 7 | train19474 | yes | no | 5 | NGO name gone in both spellings (ASCII "Flimkien ghal" was in deleted [16]). Withdrawal survives, reason doesn't. Swap the NGO. |
| 8 | train01613 | yes | no | 6 | "Second Samnite War" gone (swap to Third). Quintus Fabius as dictator and Samnite victory survive. |
| 9 | test00238 | yes | no | 3 | Rouen and Beijing gone; page lists many other IIHF events. Swap a city. |
| 10 | train01389 | no | no | 5 | fails tight rule. "VIPs" is a common noun, not swappable. Plaza Premium lounges survive; VIP lounge count doesn't. |
| 11 | train07766 | yes | no | 3 | Cornell, doctorate and agronomy gone; "Dr. Harris" and "his major field was science" survive. Swap the university. |
| 12 | test00057 | yes | no | 3 | Both zoos and Cornelius gone. Swap "San Diego Zoo". |
| 13 | train21522 | yes | no | 6 | Weak yes. Year (2003, deleted dateline [95]) and "during the film's production" (deleted [100], Khamoshi) are gone. Relationship and breakup survive under alias "Nana" ([0], [98], [104]). Reviewed by Nilay; re-checked by Claude on Nilay's request, same verdict. |
| 14 | train10603 | no | yes | 5 | fails tight rule. 2019 is the editor's "as of" date, never in source. [64] still says controls aren't in place yet. |
| 15 | train18862 | yes | no | 4 | Dates and Senate return gone; renomination survives. Claim has a mid-sentence "him" (pronoun filter limitation 1). |
| 16 | train18794 | yes | no | 4 | £10,000 not inferable: the "goes up by £5,000" rule survives but the doubling pledge and current pot don't. |
| 17 | test02269 | yes | no | 3 | Date, Bell Media, Electric Ray gone; SPT taking the format international survives. |
| 18 | train11072 | yes | no | 3 | Civetta absent entirely from remaining. Swap 58, Newcastle or Ospreys. |
| 19 | train24139 | no | yes | 3 | Only "Sei-hoon" missing; "Won ... faces a four-year prison sentence, urged senior NIS officials to intervene in elections" ([39]). |
| 20 | train26357 | yes | no | 5 | Superlative gone; source said "the Americas", claim says "South America". "Immense", 15 blocks survive, not "largest". |
| 21 | train48371 | yes | no | 2 | Successor and date gone; Lidetu stepping down survives. |
| 22 | train00609 | yes | no | 5 | fails tight rule (source says "mid-90s", not 1990). Decade and 10p both gone; 25p in 2016 doesn't give 10p. |
| 23 | test03215 | no | no | 7 | Nilay: not a clean swap. The deleted content is what he said ("We were so afraid to go"), not a swappable fact. Surname also survives ("Mr. Hikmat", [22]). |
| 24 | train37533 | yes | no | 4 | Newspaper and "abnormal hips" quote gone; similar sentiment survives, credited to *Cycling*. Swap the paper. |
| 25 | train22650 | yes | no | 4 | All three acts and set times gone. "Headliners" was already an inference from slot times. Swap a band. |

**Tally (Claude, partly reviewed by Nilay).**

- Tight items (21): 18 count (yes / no). Not counted: 3, 19, 23. Estimate 18/21 × 233 = **199.7**, just under the 200 bar. Wilson 95% interval ≈ 152 to 221, so this sample can't tell whether the tight pool clears 200.
- Item 23 stays out (Nilay, 2026-12-12). Item 13 is the weakest item that counts: if it flipped, 17/21 × 233 = 188.6.
- Loose (all 25): 19 count, 19/25 × 284 ≈ 216.
- Pattern: every miss is a partial-name survivor (first name gone, surname or role kept). The fact rule works word by word, so it can't see these.
