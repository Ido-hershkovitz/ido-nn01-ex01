---
name: measure-distance
description: >-
  Tool 4 of the assignment. Measure the vector (cosine) distance between the
  original English sentence and the final English sentence of the chain, and
  the per-stage drift. Use after the EN -> FR -> HE -> EN hops are recorded, to
  score how badly the "telephone" broke.
---

# Skill: vector-distance meter (Tool 4)

This is the **comparison tool** from lecture §11. Unlike the three translation
skills, it must NOT be done "by feel" — it calls a real, deterministic Python
program that embeds the sentences and computes cosine distance, so the score is
reproducible.

## When to use
After the three translation hops have produced the final English sentence,
invoke this skill to compute the round-trip distance.

## The tool
A multilingual sentence-transformer embeds every sentence into one shared
vector space; cosine distance `0` means the meaning was perfectly preserved,
larger means more drift. Source: `src/broken_telephone/measure_distance.py`.

### Quick single comparison
```bash
python src/broken_telephone/measure_distance.py \
    --original "<original English>" \
    --final    "<final English after the chain>"
```

### Full-chain drift (recommended)
Write the four hops to a JSON file, then run the scorer. This reports how far
each stage drifted from the original, not just the final number:
```bash
python src/broken_telephone/run_chain.py \
    --in       results/run_input.json \
    --json-out results/run_example.json \
    --md-out   results/REPORT.md
```

### Run-file schema
```json
{
  "runs": [
    {
      "id": "musketeers",
      "stages": [
        {"lang": "en", "role": "original", "text": "..."},
        {"lang": "fr", "role": "en->fr",   "text": "..."},
        {"lang": "he", "role": "fr->he",   "text": "..."},
        {"lang": "en", "role": "he->en",   "text": "..."}
      ]
    }
  ]
}
```

## How to read the score (cosine distance)
| Distance | Quality | Meaning |
| --- | --- | --- |
| ≤ 0.10 | excellent | meaning essentially preserved |
| ≤ 0.25 | good | minor drift, still faithful |
| ≤ 0.45 | moderate | noticeable distortion |
| > 0.45 | high | the telephone broke |

## Output
JSON with `cosine_similarity`, `cosine_distance`, `quality`, and (for a full
chain) `distance_from_original` for every stage. Report the headline
`round_trip_distance` to the user.
