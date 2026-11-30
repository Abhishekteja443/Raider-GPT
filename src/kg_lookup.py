
import json
import math
import os
import threading

import ollama

from src import logger

# ---------------------------------------------------------------- config
KG_PATH = os.getenv(
    "KG_PATH",
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "KG_RAG", "Opus5.5", "query_results.json",
    ),
)

EMBED_MODEL = "nomic-embed-text"
MATCH_THRESHOLD = 0.72

# ---------------------------------------------------------------- state
_cqs = []
_vecs = []
_loaded = False
_lock = threading.Lock()


def _embed(text: str):
    return ollama.embeddings(
        model=EMBED_MODEL,
        prompt=text
    )["embedding"]


def _cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))

    return dot / (na * nb) if na and nb else 0.0


def _load():
    """Load all non-empty CQs and embed their questions once."""
    global _cqs, _vecs, _loaded

    with _lock:
        if _loaded:
            return

        with open(KG_PATH, encoding="utf-8") as f:
            data = json.load(f)

        cqs, vecs = [], []

        for cq in data:
            if cq.get("count", 0) > 0 and cq.get("bindings"):
                cqs.append(cq)
                vecs.append(_embed(cq["question"]))

        _cqs = cqs
        _vecs = vecs
        _loaded = True

        logger.info(
            f"KG loaded: {len(_cqs)} non-empty CQs from {KG_PATH}"
        )


def _format_cq(cq: dict, query: str) -> str:
    """
    Format and preserve ALL accumulated bindings.
    No character limit, token limit, ranking, or truncation.
    """
    variables = cq["variables"]

    rows = [
        " | ".join(
            f"{v}: {r[v]['value']}"
            for v in variables
            if v in r
        )
        for r in cq["bindings"]
    ]

    text = "\n".join(rows)

    logger.info(
        f"KG formatting | CQ={cq['id']} | "
        f"Total bindings={len(cq['bindings'])} | "
        f"Returned rows={len(rows)} | "
        f"Context characters={len(text)}"
    )

    return text


def retrieve_kg_context(query: str):
    """Return complete formatted CQ context and CQ ID."""

    try:
        _load()

        if not _cqs:
            return "", None

        q_vec = _embed(query)

        scores = [
            _cosine(q_vec, v)
            for v in _vecs
        ]

        best = max(
            range(len(scores)),
            key=scores.__getitem__
        )

        if scores[best] < MATCH_THRESHOLD:
            logger.info(
                f"KG: no match (best={scores[best]:.2f})"
            )
            return "", None

        cq = _cqs[best]

        logger.info(
            f"KG match {cq['id']} "
            f"(score={scores[best]:.2f})"
        )

        formatted_text = _format_cq(cq, query)

        return formatted_text, cq["id"]

    except Exception as e:
        logger.error(
            f"KG lookup error: {e}",
            exc_info=True
        )
        return "", None
