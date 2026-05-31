# PRD — Multi-Agent "Broken Telephone" Translation Chain

> Product Requirements Document for assignment **ex02**, group **ido-nn01**,
> course *Advanced AI Systems: Intro to LLMs, Agents and Multi-Agent* (Bar-Ilan,
> Dr. Yoram Segal). Derived from the Lecture 05 summary (`L05-Agent-infrasr`,
> section 11) and the course's standard submission rules.

## 1. Background & motivation
Lecture 05 builds up the anatomy of an AI agent (LLM = CPU, context window =
RAM, Tools = I/O, RAG = disk) and the idea that **Skills** let an agent
"change costume" to specialize. The home exercise (§11) applies all of this to a
classic *broken telephone*: a sentence is translated through several languages
and back, and we measure how much meaning it loses.

The pedagogical point (Dr. Segal, §11.4): the grade rewards **going beyond the
minimum** and orchestrating agents, not just running scripts.

## 2. Goal
Build a multi-agent system that:
1. Translates an English sentence **EN → FR → HE → EN**, one language per agent.
2. Measures the **vector distance** between the original and final English
   sentences (the "broken-telephone" score; ideal = 0).
3. Does this **automatically end to end** via an orchestrator agent (Level 4),
   while also documenting how the same design maps onto Levels 1–3.

## 3. Non-goals
- Not building a general-purpose translation product or a web UI.
- Not training or fine-tuning any model.
- Not benchmarking many embedding models — one good multilingual model suffices.
- Not handling languages beyond EN/FR/HE.

## 4. Users
- **Primary:** the course grader, who must clone the repo, read the report, and
  optionally re-run the pipeline.
- **Secondary:** the authors, who run the orchestrator to score new sentences.

## 5. Functional requirements
| # | Requirement |
| --- | --- |
| FR-1 | Three translation agents/skills, one per hop: EN→FR, FR→HE, HE→EN. |
| FR-2 | A 4th tool that measures vector distance between original and final English. |
| FR-3 | The tool reports a reproducible cosine distance + a quality verdict. |
| FR-4 | An orchestrator that runs all hops + scoring automatically (Level 4). |
| FR-5 | Per-stage drift (distance of each hop from the original) is reported. |
| FR-6 | Inputs come from a plain text file or are supplied directly. |
| FR-7 | Results are persisted as JSON and a human-readable Markdown report. |

## 6. Non-functional requirements
- **Reproducibility:** the distance tool is a deterministic Python program, not
  an LLM guess. Same input → same number.
- **No secret keys:** runs inside Claude Code; embeddings come from a local
  open model (`sentence-transformers`). Nothing requires an API key.
- **Self-documenting:** Skills double as the design spec for each agent.
- **Portability:** standard Python 3.9+, dependencies pinned in
  `requirements.txt`.

## 7. The four quality levels (from §11.3) and our mapping
| Level | Lecture definition | How this repo covers it |
| --- | --- | --- |
| 1 — Basic | 3 separate projects + a 4th comparison project. | The three `translate-*` skills + the `measure-distance` tool are the four units. |
| 2 — Agent per project | One agent per project, run manually. | Each skill can be driven as a standalone agent/terminal call. |
| 3 — With Skills | Three skills, agent "wears" one per hop; 4th skill = comparator. | Implemented literally under `.claude/skills/`. |
| 4 — Auto super-agent | One orchestrator runs everything and picks skills itself. | `.claude/agents/broken-telephone-orchestrator.md`. |

**Target for submission: Level 4**, with Levels 1–3 documented in the README.

## 8. Success metrics
- The orchestrator produces a final English sentence and a numeric round-trip
  distance for every input sentence, unattended.
- The report distinguishes faithful round trips (distance → 0) from broken ones,
  matching intuition (literal sentences survive; non-literal idioms drift).
- A grader can reproduce the headline numbers by running one command.

## 9. Theory the design must demonstrate
- **Broken telephone:** more hops → more drift in vector space; ideal distance 0.
- **Tokens / embeddings / semantic search:** distance is computed in a shared
  multilingual embedding space, the "real language" of the LLM (§2).
- **Skills as costumes (§10)** and **agent orchestration (§11.3 Level 4)**.

## 10. Deliverables (per course rules)
- Public GitHub repo with `PRD.md`, `PLAN.md`, `TODO.md` (under `docs/`) and a
  detailed `README.md` report at the root.
- Working code: the skills, the orchestrator, and the Python distance tool.
- A submission PDF (`ido-nn01-ex02.pdf`) built from the provided Word template.
