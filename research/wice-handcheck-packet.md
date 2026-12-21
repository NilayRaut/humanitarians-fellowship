# Your review packet: WiCE hand-check items 16–22, 24, 25

Claude draft, 2026-12-21. This packet doesn't change `wice-handcheck.md`. The answer columns are empty on purpose: they're for your calls.

## What this is, in plain words
On 12-12 Claude judged all 25 sampled WiCE pairs. You reviewed items 1–15 and decided item 23. The 9 below are still Claude-only, so the tally in `wice-handcheck.md` (18/21 tight) rests partly on unreviewed calls. For each item you answer the same two questions the sheet uses:
- **Clean swap:** could the missing fact be replaced with a same-type value (date for date, name for name)? yes / no
- **Leftover support:** does the remaining evidence still support the claim (alias, paraphrase, inferable fact)? yes / no / can't tell

A pair counts only if Clean swap = yes and Leftover support = no.

## How to do one item
1. **Regenerate the local files if they're missing.** Run `python3 scripts/wice_sample.py` from the repo root. It rewrites `data/wice-handcheck/`, which is gitignored. Today they're all there.
2. **Read the item's block** in `data/wice-handcheck/00-sample.txt`, at the line given below. The block has the claim, the missing facts, and the deleted support sentences.
3. **Read the item's remaining evidence** in `data/wice-handcheck/<id>.txt`.
4. **Write your two answers, a note and your time** in the table *before* looking at the item's row in `wice-handcheck.md`.
5. **Compare** with Claude's row there, and fill in "Same as Claude?".

## Items and their sources
"Article" is the Wikipedia page the claim comes from. "Cited page" is the title of the web page WiCE uses as evidence. No URLs are stored in the WiCE files.

| # | id | Article (section) | Cited page | Block line in 00-sample.txt |
|---|---|---|---|---|
| 16 | train18794 | 2016 World Grand Prix (Prize fund) | Rolling 147 Prizes For Ladbrokes World Grand Prix and Ladbrokes Players Championship | 132 |
| 17 | test02269 | The Launch (Production) | Sony Sets 'The Launch' for International Take Off – Variety | 141 |
| 18 | train11072 | Nick Civetta (Club career) | This Is American Rugby: Eagles Abroad: Weekend Review | 153 |
| 19 | train24139 | Political scandals in South Korea (NIS public opinion manipulation scandal, 2012) | South Korea spy agency admits trying to rig 2012 presidential election (The Guardian) | 162 |
| 20 | train26357 | Cochabamba (People and culture) | La Cancha: An Exuberant Marketplace Experience in Bolivia on Amizade | 169 |
| 21 | train48371 | Ethiopian Democratic Party (Electoral performance) | Emotional Farewell as Lidetu Steps Down - EDP | 178 |
| 22 | train00609 | Freddo (History) | This is how much a Freddo is set to cost by 2030 | 186 |
| 24 | train37533 | Tessie Reynolds (Biography) | 'Womanly Cycling'- Part Two, The Victorian Cyclist | 199 |
| 25 | train22650 | Pitchfork Music Festival (Paris, 2015) | Pitchfork Music Festival Paris Set Times, Club Night Announced (Pitchfork) | 206 |

## Your answers
| # | Clean swap | Leftover support | Time (min, yours) | Note | Same as Claude? |
|---|---|---|---|---|---|
| 16 | | | | | |
| 17 | | | | | |
| 18 | | | | | |
| 19 | | | | | |
| 20 | | | | | |
| 21 | | | | | |
| 22 | | | | | |
| 24 | | | | | |
| 25 | | | | | |

## When you're done
- **If you agree with all 9:** add a dated line to `wice-handcheck.md` saying you reviewed them. The tally stays 18/21.
- **If you disagree on any:** add the change as a new dated section, without rewriting the 12-12 rows, and recompute the tally. For example, each flipped tight item moves the estimate by 233/21 ≈ 11 pairs, and 200 is the bar.
- **Why it matters now:** the RAGTruth swap control on `feat/swap-control` stopped at its yield gate (29 usable pairs against a gate of 60). Its README names the WiCE E′ pilot (about 200 clean pairs, preliminary) as the way to run a controlled true-vs-false test. These 9 calls decide whether that estimate holds up.
