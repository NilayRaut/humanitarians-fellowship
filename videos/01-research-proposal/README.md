# 01 — Research proposal: When LLM hallucination checks actually work

A narrated 16:9 proposal video (2:51, 13 beats) for the Humanitarians AI fellowship. It covers:
- what I want to research: when hallucination detectors really catch errors, and when they only look like they do;
- what my own Aegis pilot and its audit showed (qualitatively; no figures);
- a four-week plan for source-grounded, claim-level verification, benchmarked on RAGTruth.

**Narration is AI-generated** (Kokoro `am_onyx`, local, $0). The script, research and claims are Nilay Raut's. Beat 1's card says so on screen.

Every beat is a card showing its on-screen text. Three are graphic cards:
- **B06**: a diagram (answer → claims → cited passage → supported / contradicted / not in source).
- **B06A**: a made-up Eiffel Tower example with one claim per verdict. Its false claims are intentional.
- **B07A**: the study table (which check catches which error type). It shows hypotheses, not results.

## Render it

Needs the [brutalist.art](https://github.com/nikbearbrown/brutalist.art) toolkit at `~/Projects/brutalist.art` and its `brutalist` conda env.

```bash
conda activate brutalist
REEL=~/Projects/humanitarians-fellowship/videos/01-research-proposal
cd "$REEL" && python3 make_cards.py                        # 1. draw media/B00.png … B10.png
cd ~/Projects/brutalist.art
python3 runtime/scripts/generate_audio_kokoro.py "$REEL"   # 2. narration = the clock
./art run   "$REEL" --height 1080                          # 3. draft → hai-research-proposal-slate.mp4
./art final "$REEL" --height 1080 --out "$REEL"           # 4. master → hai-research-proposal.mp4 (without --out it lands in brutalist.art/renders/)
```

The draft's Gate V step is expected to flag the burned-in review clock in the top-right corner. FRICTIONAL.md #5 explains why. The draft mp4 is still written.

## Captions

- **Burned in: no.** The toolkit has no burn-in stage, and its policy is sidecar captions for explainers (FRICTIONAL.md #13).
- **Sidecar: `hai-research-proposal.srt`**, next to the mp4. It's written by the reel-local `make_captions.py`, because the toolkit's `write_srt` truncates cues (FRICTIONAL.md #14, #18).
  - Text: each beat's narration, verbatim, in cues of at most 2 lines × 42 characters.
  - Timing: each beat's real window in the compiled mp4, so it doesn't drift.

  ```bash
  conda activate brutalist
  cd "$REEL" && python3 make_captions.py hai-research-proposal.mp4   # caption the FINAL mp4
  cd ~/Projects/brutalist.art && python3 runtime/scripts/srt_check.py "$REEL"   # GATE SRT
  ```

- Captions use the verbatim narration text (e.g. "1889"), not the voice-only respellings.

## Files

- `beat_sheet.json`: the 13 beats with verbatim narration, on-screen text and shot/QC settings, plus the voice-only pronunciation lexicon (`metadata.pronounce`). The toolkit stamps build records into it.
- `make_cards.py`: draws each beat's 1920×1080 card (Pillow + bundled EB Garamond), with custom layouts for B06, B06A, B07A and B08.
- `media/`: the drawn cards, one PNG per beat (B00–B10 plus B06A and B07A).
- `SOURCES.md`: every source, with its verification status.
- `FACTCHECK.md`: each factual claim → its evidence → verified / my own finding / unverified, with the B06A example marked illustrative and the B07A table marked hypotheses.
- `FRICTIONAL.md`: toolkit issues hit during setup and this build.
- `SHOTLIST.md`: beat → visual work order (no open slots). The toolkit's GATE F requires it.
- `hai-research-proposal.mp4` + `.verified.json`: the final 1080p master and the toolkit's verification record.
- `hai-research-proposal-slate.mp4`: the last review draft (burned-in clock and beat labels).
- `hai-research-proposal.srt`: sidecar captions (see Captions).
- `make_captions.py`: writes the .srt from the beat sheet and the compiled mp4's timeline.
- `PROMPTS.md`: generation prompts (none used). The toolkit's GATE F requires it.
- `mp3/`, `clips/`, `_qc/`, `mp4/`, `build-state.json`: toolkit build outputs.
