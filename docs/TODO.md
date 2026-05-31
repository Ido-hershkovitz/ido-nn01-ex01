# TODO — Task checklist

Status of every task for assignment **ex02**, group **ido-nn01**.

## Build
- [x] Create repository skeleton (`.claude/skills`, `.claude/agents`, `src`, `docs`, `data`, `results`).
- [x] Add `requirements.txt` and `.gitignore`.
- [x] Implement Tool 4: `src/broken_telephone/measure_distance.py` (embeddings + cosine distance, CLI).
- [x] Implement batch scorer + report generator: `src/broken_telephone/run_chain.py`.
- [x] Verify the distance tool on a sample pair.
- [x] Write Skill: `translate-en-fr` (EN → FR).
- [x] Write Skill: `translate-fr-he` (FR → HE).
- [x] Write Skill: `translate-he-en` (HE → EN).
- [x] Write Skill: `measure-distance` (Tool 4 wrapper).
- [x] Write the Level-4 orchestrator agent.

## Run & verify
- [x] Assemble `data/sentences.txt` (six sentences across the difficulty range).
- [x] Produce the EN→FR→HE→EN hops and record `results/run_input.json`.
- [x] Score the run → `results/run_example.json` + `results/REPORT.md`.
- [x] Confirm results match intuition (literal ≈ 0, idioms high).

## Documentation
- [x] `docs/PRD.md`.
- [x] `docs/PLAN.md`.
- [x] `docs/TODO.md` (this file).
- [x] Root `README.md` — detailed report covering all four levels + results.

## Submission (manual, by the student)
- [x] Push the repo to the public GitHub `Ido-hershkovitz/ido-nn01-ex02`.
- [x] Confirm the GitHub link is publicly reachable.
- [x] Fill the Word template and export `ido-nn01-ex02.pdf` (no extra text).
- [ ] Submit the PDF in Moodle (each group member submits individually, same link).

## Possible future extensions (not required)
- [ ] Add a plot of per-stage drift (matplotlib) for each sentence.
- [ ] Loop the chain N times to visualize the U-shaped/cumulative drift.
- [ ] Compare multiple embedding models or add a back-translation BLEU score.
