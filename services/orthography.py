"""Orthographe : pluriel des noms, quiz d'orthographe d'usage, dictées."""
import json
import os
import random
from services.quizgen import shuffle_question

_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
_IRREGULAR = {"œil": "yeux", "monsieur": "messieurs", "madame": "mesdames", "mademoiselle": "mesdemoiselles",
              "bal": "bals", "carnaval": "carnavals", "festival": "festivals", "récital": "récitals", "chacal": "chacals",
              "pneu": "pneus", "bleu": "bleus", "landau": "landaus", "sarrau": "sarraus",
              "bijou": "bijoux", "caillou": "cailloux", "chou": "choux", "genou": "genoux", "hibou": "hiboux",
              "joujou": "joujoux", "pou": "poux", "travail": "travaux", "vitrail": "vitraux", "corail": "coraux", "émail": "émaux"}


def plural(word: str) -> str:
    """Pluriel d'un nom (règles générales + exceptions courantes du primaire)."""
    w = word.strip().lower()
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w.endswith(("s", "x", "z")):
        return w
    if w.endswith("al"):
        return w[:-2] + "aux"
    if w.endswith(("eau", "au", "eu")):
        return w + "x"
    return w + "s"


def _load():
    with open(os.path.join(_DATA, "orthographe.json"), encoding="utf-8") as f:
        return json.load(f)


def plural_questions(n: int = 10, seed: int | None = None) -> list[dict]:
    r = random.Random(seed)
    pairs = r.sample(_load()["pluriels"], min(n, len(_load()["pluriels"])))
    return [{"id": f"plu{i + 1}", "type": "reponse_courte", "text": f"Écris au pluriel : un/une {s}", "answer": [p],
             "correction": f"Le pluriel de « {s} » est « {p} ».", "theme": "pluriel"} for i, (s, p) in enumerate(pairs)]


def feminine_questions(n: int = 10, seed: int | None = None) -> list[dict]:
    r = random.Random(seed)
    pairs = r.sample(_load()["feminins"], min(n, len(_load()["feminins"])))
    return [{"id": f"fem{i + 1}", "type": "reponse_courte", "text": f"Quel est le féminin de « {m} » ?", "answer": [f],
             "correction": f"Le féminin de « {m} » est « {f} ».", "theme": "féminin"} for i, (m, f) in enumerate(pairs)]


def spelling_questions(n: int = 10, seed: int | None = None) -> list[dict]:
    r = random.Random(seed)
    qs = r.sample(_load()["orthographe_usage"], min(n, len(_load()["orthographe_usage"])))
    return [shuffle_question(q, r.randint(0, 10**6)) for q in qs]


def dictation(level: int) -> list[str]:
    """Phrases de dictée proposées pour le niveau (à faire valider par un enseignant)."""
    return _load()["dictees"][str(level)]
