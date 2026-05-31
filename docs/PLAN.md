# PLAN — Implementation plan

> How the PRD is turned into the repository. Group **ido-nn01**, exercise
> **ex02**.

## 1. Architecture overview
The system mirrors the agent anatomy from Lecture 05 §4:

```
              data/sentences.txt  (input)
                       |
                       v
        +------------------------------+
        | broken-telephone-orchestrator|   (Level-4 super-agent)
        +------------------------------+
           |        |          |
           v        v          v
   translate-en-fr  translate-fr-he  translate-he-en   (3 translation Skills)
           |        |          |
           +--------+----------+
                    | EN -> FR -> HE -> EN, recorded as stages
                    v
            measure-distance  (Tool 4, Python + embeddings)
                    |
                    v
   results/run_example.json  +  results/REPORT.md   (output)
```

- **LLM (the "CPU"):** Claude Code itself performs the translations by wearing
  each Skill — no external API key needed.
- **Skills (costumes, §10):** each `.claude/skills/<name>/SKILL.md` specializes
  the model for one translation direction or for invoking the comparator.
- **Tool 4 (deterministic):** `src/broken_telephone/measure_distance.py` embeds
  sentences with a multilingual `sentence-transformers` model and returns cosine
  distance. This is the only component that must be a real program.
- **Orchestrator (Level 4):** `.claude/agents/broken-telephone-orchestrator.md`
  chains the three hops and the scoring automatically.

## 2. Why these technology choices
- **`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`** — a single
  model that places EN/FR/HE sentences in one shared space, so we can measure
  not just the final round-trip distance but the drift at every hop. Small,
  free, offline after first download.
- **Cosine distance (1 − cosine similarity)** — the standard semantic-distance
  metric; 0 = identical meaning, matching the "ideal distance 0" of §11.2.
- **Plain Python 3.9 + argparse** — no framework, trivial for a grader to run.
- **Skills + sub-agent** — the course is literally about Skills and multi-agent
  orchestration, so the agentic layer is built with Claude Code's native
  `.claude/skills` and `.claude/agents` mechanisms (§10.2, §11.4).

## 3. Data contracts
**Run-input file** (`results/run_input.json`): the recorded hops.
```json
{"runs": [{"id": "...", "stages": [
  {"lang":"en","role":"original","text":"..."},
  {"lang":"fr","role":"en->fr","text":"..."},
  {"lang":"he","role":"fr->he","text":"..."},
  {"lang":"en","role":"he->en","text":"..."}]}]}
```
**Scored output** (`results/run_example.json`): same, enriched with
`distance_from_original` per stage and `round_trip_distance` per run, plus a
top-level `summary`.

## 4. Quality bands (cosine distance)
| ≤ 0.10 | ≤ 0.25 | ≤ 0.45 | > 0.45 |
| --- | --- | --- | --- |
| excellent | good | moderate | high |

## 5. Build order (executed)
1. Repo skeleton + git + `requirements.txt` + `.gitignore`.
2. `measure_distance.py` (Tool 4) and `run_chain.py` (batch scorer + report).
3. Verify the tool on a sample pair.
4. The four Skills and the orchestrator agent.
5. A real end-to-end run on six sentences spanning the difficulty range.
6. Documentation: PRD, PLAN, TODO, and the detailed README report.
7. Publish to a public GitHub repo and build the submission PDF.

## 6. Test / verification strategy
- **Tool sanity:** `measure_distance.py` on a near-paraphrase pair returns a
  small distance ("excellent"); on unrelated text it returns a large one.
- **End-to-end:** `run_chain.py` on `results/run_input.json` produces distances
  consistent with intuition — literal sentences ≈ 0, idioms high.
- **Reproducibility:** re-running the scorer yields identical numbers.

## 7. Risks & mitigations
| Risk | Mitigation |
| --- | --- |
| Model download needs internet on first run. | Documented in README; cached afterwards. |
| Idioms translate non-literally and inflate distance. | This is expected and is the *point* — reported as a finding, not a bug. |
| Grader lacks Claude Code. | The distance tool runs as plain Python; translation hops are recorded in JSON so results are inspectable without re-translating. |
