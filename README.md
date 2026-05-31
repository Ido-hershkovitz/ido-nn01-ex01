# Broken Telephone — A Multi-Agent Translation Chain

**Course:** Advanced AI Systems — Intro to LLMs, Agents and Multi-Agent
(Bar-Ilan University, Dr. Yoram Segal)
**Assignment:** ex02 · **Group code:** `ido-nn01`
**Self-score recommendation:** 80–89

This repository is the full submission for the Lecture-05 home exercise (§11):
a multi-agent system that translates an English sentence **English → French →
Hebrew → English** and then measures, in vector space, how much meaning was lost
on the way back — a "broken telephone" for LLMs.

It is built to **Level 4** (an automatic orchestrator super-agent) and documents
how the same design realizes Levels 1–3.

---

## 1. The idea in one paragraph
An LLM's "real language" is not text but **vectors** (Lecture §2): every
sentence becomes a point in a high-dimensional space, and sentences with similar
meaning land near each other. If we translate a sentence through several
languages and back, each hop nudges that point. The **distance between the
starting point and the final point measures how badly the telephone broke**. A
perfect round trip has distance `0`; an idiom that has to be re-imagined in each
language drifts far.

## 2. Architecture
The system mirrors the agent anatomy from Lecture §4 (LLM = CPU, context = RAM,
Tools = I/O):

```
              data/sentences.txt  (English inputs)
                       |
                       v
        +--------------------------------+
        | broken-telephone-orchestrator  |   Level-4 super-agent
        +--------------------------------+
            |          |           |
            v          v           v
   translate-en-fr  translate-fr-he  translate-he-en     3 translation Skills
            |          |           |
            +----------+-----------+
                       |  EN -> FR -> HE -> EN, recorded as stages
                       v
              measure-distance   (Tool 4: Python + multilingual embeddings)
                       |
                       v
     results/run_example.json  +  results/REPORT.md
```

- **The LLM is the translator.** Claude Code itself performs each translation by
  "wearing" the relevant Skill (Lecture §10: a Skill is a *costume*). No API key
  is required.
- **Tool 4 is a real program.** The distance is *not* an LLM judgement — it is
  computed deterministically by
  [`src/broken_telephone/measure_distance.py`](src/broken_telephone/measure_distance.py)
  using a multilingual `sentence-transformers` model. Same input → same number.
- **The orchestrator** ([`.claude/agents/broken-telephone-orchestrator.md`](.claude/agents/broken-telephone-orchestrator.md))
  runs all three hops and the scoring automatically and picks the right Skill at
  each stage — this is what makes it Level 4.

### Why a multilingual embedding model?
We use `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Because it
places English, French and Hebrew sentences in **one shared space**, we can
measure not only the final English-to-English distance but also **how far each
intermediate hop has drifted from the original meaning** — a richer view of
where the telephone breaks.

## 3. The four quality levels (Lecture §11.3)
| Level | Lecture definition | In this repo |
| --- | --- | --- |
| **1 — Basic** | 3 separate translator units + a 4th comparator. | The three `translate-*` skills + `measure-distance` are exactly those four units; each reads input and writes output. |
| **2 — Agent per project** | One agent per project, run manually one after another. | Each skill can be invoked on its own as a manual hop; the recorded JSON stages show the hand-off between them. |
| **3 — With Skills** | Three Skills; the agent "changes costume" per hop; a 4th Skill is the comparator. | Implemented literally under [`.claude/skills/`](.claude/skills). |
| **4 — Auto super-agent** | One orchestrator runs the whole chain and the measurements automatically and selects the Skill itself. | [`broken-telephone-orchestrator`](.claude/agents/broken-telephone-orchestrator.md) — **the target level of this submission.** |

## 4. How to run

### Prerequisites
```bash
pip install -r requirements.txt   # sentence-transformers, torch, numpy
```
The embedding model (~120 MB) downloads automatically on first use and is then
cached offline.

### Option A — run the full Level-4 agent (inside Claude Code)
Open this folder in Claude Code and ask the orchestrator:

> Run the broken-telephone chain on `data/sentences.txt` and give me the report.

It performs every EN→FR→HE→EN hop, records the stages, runs Tool 4, and writes
`results/run_example.json` + `results/REPORT.md`.

### Option B — score recorded hops directly (no Claude Code needed)
The translation hops are already recorded in
[`results/run_input.json`](results/run_input.json). Re-score them with plain
Python:
```bash
python src/broken_telephone/run_chain.py \
    --in       results/run_input.json \
    --json-out results/run_example.json \
    --md-out   results/REPORT.md
```

### Option C — one-off comparison of two sentences
```bash
python src/broken_telephone/measure_distance.py \
    --original "One for all and all for one" \
    --final    "All for one and one for all"
# -> cosine_distance ~0.019  (quality: excellent)
```

## 5. Results
Six sentences were sent through the full EN→FR→HE→EN chain. The headline number
is the **round-trip distance** (original English vs. final English); lower is
better.

| Sentence | Original → Final | Round-trip distance | Quality |
| --- | --- | --- | --- |
| `musketeers` | "One for all and all for one" → "One for all and all for one" | **0.0000** | excellent |
| `meeting` | "…scheduled for three o'clock…" → "…set for three o'clock…" | **0.0107** | excellent |
| `spirit-flesh` | "The spirit is willing but the flesh is weak" → "The spirit desires but the flesh is weak" | **0.0569** | excellent |
| `time-arrow` | "Time flies like an arrow" → "Time passes like an arrow" | **0.0601** | excellent |
| `early-bird` | "The early bird catches the worm" → "The future belongs to early risers" | **0.8177** | high |
| `break-a-leg` | "Break a leg" → "Good luck!" | **0.8103** | high |

**Mean round-trip distance: 0.2926 (moderate).** Best preserved: `musketeers`.
Most distorted: `early-bird`. Full per-stage drift is in
[`results/REPORT.md`](results/REPORT.md) and
[`results/run_example.json`](results/run_example.json).

### What the numbers show
- **Compositional sentences survive almost perfectly.** Literal lines whose
  meaning is built from their parts ("one for all…", the meeting time, "time
  flies like an arrow") return with distance ≈ 0. The telephone holds.
- **Idioms break the telephone.** "The early bird catches the worm" and "Break a
  leg" have *no* word-for-word equivalent, so each faithful translator picks the
  target language's own idiom. By the time the chain returns to English the
  surface form is unrecognizable ("The future belongs to early risers", "Good
  luck!") even though the *intent* is preserved — and the embedding distance is
  large (~0.81). This is the broken-telephone effect made measurable.
- **The middle hop is the most fragile**, exactly as Lecture §11.1 warns: it
  translates an already-translated sentence. The per-stage drift table shows the
  distance climbing through the chain before (sometimes) recovering at the
  English end.

## 6. Repository layout
```
ido-nn01-ex02/
├── README.md                     # this report (the main deliverable)
├── requirements.txt
├── docs/
│   ├── PRD.md                    # product requirements
│   ├── PLAN.md                   # implementation plan & architecture
│   └── TODO.md                   # task checklist
├── .claude/
│   ├── skills/
│   │   ├── translate-en-fr/SKILL.md   # stage 1  EN -> FR
│   │   ├── translate-fr-he/SKILL.md   # stage 2  FR -> HE
│   │   ├── translate-he-en/SKILL.md   # stage 3  HE -> EN
│   │   └── measure-distance/SKILL.md  # Tool 4 wrapper
│   └── agents/
│       └── broken-telephone-orchestrator.md   # Level-4 super-agent
├── src/broken_telephone/
│   ├── measure_distance.py       # Tool 4: embeddings + cosine distance
│   └── run_chain.py              # batch scorer + Markdown report
├── data/sentences.txt            # input English sentences
└── results/
    ├── run_input.json            # recorded EN->FR->HE->EN hops
    ├── run_example.json          # scored output (distances + summary)
    └── REPORT.md                 # generated human-readable report
```

## 7. How this maps to the lecture concepts
- **Tokens / embeddings / semantic search (§2):** the score lives entirely in a
  shared multilingual embedding space.
- **Agent anatomy (§4):** LLM = translator, Tools = the distance meter,
  files = RAG/disk, the orchestrator = the operating system gluing it together.
- **Skills as costumes (§10):** four `SKILL.md` files specialize one model into
  four roles without writing four programs.
- **Multi-agent orchestration & the four levels (§11):** delivered at Level 4.
- **Prompt-engineering principles (§§8–9):** every Skill uses *Act As*, an
  *expert committee*, specific numbered instructions, an explicit output format,
  and examples — and is deliberately precise to avoid hallucinated extra output.

## 8. Submission notes
- Public GitHub repository (shared with the course); the link is also placed in
  the submission PDF.
- The PDF (`ido-nn01-ex02.pdf`) is produced **only** from the provided Word
  template — no fields moved, no extra text added, as required.
- Each group member submits the same GitHub link individually in Moodle.
