"""Correction et notation des exercices et des quiz."""
import unicodedata


def normalize(text: str) -> str:
    """Minuscules, sans accents ni espaces superflus : tolerant pour les reponses courtes."""
    t = unicodedata.normalize("NFD", str(text).strip().lower())
    return " ".join("".join(c for c in t if unicodedata.category(c) != "Mn").split())


def check_answer(question: dict, given) -> bool:
    """Types pris en charge : qcm, vrai_faux, reponse_courte."""
    kind = question["type"]
    if kind in ("qcm", "vrai_faux"):
        return given == question["answer"]
    if kind == "reponse_courte":
        accepted = question["answer"] if isinstance(question["answer"], list) else [question["answer"]]
        return normalize(given) in {normalize(a) for a in accepted}
    raise ValueError(f"type de question inconnu : {kind}")


def score_quiz(questions: list[dict], answers: list) -> dict:
    """Retourne score, total, ratio et la liste des questions a revoir (avec explication)."""
    if len(questions) != len(answers):
        raise ValueError("autant de reponses que de questions")
    wrong = [q for q, a in zip(questions, answers) if not check_answer(q, a)]
    total = len(questions)
    good = total - len(wrong)
    return {"score": good, "total": total, "ratio": good / total if total else 0.0,
            "to_review": [{"id": q.get("id"), "correction": q.get("correction", "")} for q in wrong]}


def appreciation(ratio: float) -> str:
    if ratio >= 0.9:
        return "Excellent !"
    if ratio >= 0.7:
        return "Très bien"
    if ratio >= 0.5:
        return "Bien, continue"
    return "À revoir : relis la leçon"
