"""Tool 4 — vector-distance meter for the broken-telephone chain.

The lecture (section 11) defines a 4th tool that measures the *vector
distance* between the original English sentence and the final English
sentence produced after the EN -> FR -> HE -> EN round trip. A distance of
0 means the meaning survived the round trip perfectly; a larger distance
means the "telephone" broke down.

We embed each sentence with a multilingual sentence-transformer so that
the SAME vector space is shared across English, French and Hebrew. That
lets us measure not only the final round-trip distance but also how far
each intermediate stage has drifted from the original meaning.

Run standalone:

    python src/broken_telephone/measure_distance.py \
        --original "One for all and all for one" \
        --final "All for one and one for all"

or import :func:`measure` / :func:`measure_chain` from Python.
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import lru_cache
from typing import Dict, List, Optional, Sequence

import numpy as np

# A compact multilingual model: maps semantically-equivalent sentences in
# different languages to nearby vectors, which is exactly what we need to
# compare the English / French / Hebrew stages in one shared space.
DEFAULT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Cosine-distance thresholds for a human-readable verdict. Tuned for the
# default model; lower distance == better meaning preservation.
_QUALITY_BANDS = (
    (0.10, "excellent"),   # meaning essentially preserved
    (0.25, "good"),        # minor drift, still faithful
    (0.45, "moderate"),    # noticeable distortion
    (float("inf"), "high"),  # the telephone broke
)


@lru_cache(maxsize=2)
def _load_model(model_name: str):
    """Load (and cache) the sentence-transformer model.

    Imported lazily so that ``--help`` and unit-level imports do not pay the
    multi-second model-loading cost.
    """
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def embed(texts: Sequence[str], model_name: str = DEFAULT_MODEL) -> np.ndarray:
    """Return L2-normalized embeddings for ``texts`` as a 2-D float array."""
    model = _load_model(model_name)
    vectors = model.encode(
        list(texts),
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return np.asarray(vectors, dtype=np.float64)


def cosine_similarity(u: np.ndarray, v: np.ndarray) -> float:
    """Cosine similarity of two vectors (assumes they may be un-normalized)."""
    denom = float(np.linalg.norm(u) * np.linalg.norm(v))
    if denom == 0.0:
        return 0.0
    return float(np.dot(u, v) / denom)


def cosine_distance(u: np.ndarray, v: np.ndarray) -> float:
    """Cosine distance = 1 - cosine similarity. 0 == identical direction."""
    return 1.0 - cosine_similarity(u, v)


def quality_label(distance: float) -> str:
    """Map a cosine distance onto a human-readable quality band."""
    for threshold, label in _QUALITY_BANDS:
        if distance <= threshold:
            return label
    return "high"


def measure(
    original: str,
    final: str,
    model_name: str = DEFAULT_MODEL,
) -> Dict[str, object]:
    """Measure the round-trip distance between the original and final text."""
    vectors = embed([original, final], model_name=model_name)
    distance = cosine_distance(vectors[0], vectors[1])
    return {
        "model": model_name,
        "original": original,
        "final": final,
        "cosine_similarity": round(1.0 - distance, 6),
        "cosine_distance": round(distance, 6),
        "quality": quality_label(distance),
    }


def measure_chain(
    stages: Sequence[Dict[str, str]],
    model_name: str = DEFAULT_MODEL,
) -> Dict[str, object]:
    """Measure drift across a full translation chain.

    ``stages`` is an ordered list of ``{"lang": ..., "text": ...}`` dicts.
    The first stage is treated as the original; every stage's distance is
    measured against that original. The last stage is the final round-trip
    output, whose distance is the headline "broken-telephone" score.
    """
    if len(stages) < 2:
        raise ValueError("A chain needs at least an original and a final stage.")

    texts = [s["text"] for s in stages]
    vectors = embed(texts, model_name=model_name)
    origin = vectors[0]

    steps: List[Dict[str, object]] = []
    for index, stage in enumerate(stages):
        distance = cosine_distance(origin, vectors[index])
        steps.append(
            {
                "step": index,
                "lang": stage.get("lang", "?"),
                "role": stage.get("role", "original" if index == 0 else "stage"),
                "text": stage["text"],
                "distance_from_original": round(distance, 6),
                "quality": quality_label(distance),
            }
        )

    final_distance = steps[-1]["distance_from_original"]
    return {
        "model": model_name,
        "round_trip_distance": final_distance,
        "round_trip_similarity": round(1.0 - float(final_distance), 6),
        "round_trip_quality": quality_label(float(final_distance)),
        "stages": steps,
    }


def _parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Measure the vector distance of a broken-telephone round trip.",
    )
    parser.add_argument("--original", help="The original English sentence.")
    parser.add_argument("--final", help="The final English sentence after the chain.")
    parser.add_argument(
        "--chain",
        help="Path to a chain JSON file ({'stages': [{lang, role, text}, ...]}).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Sentence-transformer model name (default: %(default)s).",
    )
    parser.add_argument(
        "--out",
        help="Optional path to write the JSON result to.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parse_args(argv)

    if args.chain:
        with open(args.chain, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        stages = payload["stages"] if "stages" in payload else payload
        result: Dict[str, object] = measure_chain(stages, model_name=args.model)
    elif args.original is not None and args.final is not None:
        result = measure(args.original, args.final, model_name=args.model)
    else:
        print(
            "error: provide either --chain PATH or both --original and --final",
            file=sys.stderr,
        )
        return 2

    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
