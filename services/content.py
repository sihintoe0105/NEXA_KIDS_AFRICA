"""Chargement et validation des contenus pedagogiques (format de la section 11 du dossier)."""
import json
from core.config import LEVELS, SUBJECTS

REQUIRED = ("code", "niveau", "matiere", "chapitre", "titre", "objectif", "explication",
            "exemples", "questions", "correction", "source_validation")


def validate_lesson(lesson: dict) -> list[str]:
    """Retourne la liste des erreurs (vide si la lecon est valide)."""
    errors = [f"champ manquant : {k}" for k in REQUIRED if k not in lesson]
    if errors:
        return errors
    if lesson["niveau"] not in LEVELS:
        errors.append("niveau hors 1..6")
    if lesson["matiere"] not in SUBJECTS:
        errors.append("matiere inconnue")
    if not lesson["questions"]:
        errors.append("aucune question")
    for i, q in enumerate(lesson["questions"]):
        if q.get("type") not in ("qcm", "vrai_faux", "reponse_courte"):
            errors.append(f"question {i} : type invalide")
        if "answer" not in q:
            errors.append(f"question {i} : reponse attendue manquante")
        if q.get("type") == "qcm" and q.get("answer") not in range(len(q.get("choices", []))):
            errors.append(f"question {i} : indice de reponse hors des choix")
    return errors


def load_lessons(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        lessons = json.load(f)
    codes = [l.get("code") for l in lessons]
    if len(codes) != len(set(codes)):
        raise ValueError("codes de lecon en double")
    bad = {l.get("code", "?"): e for l in lessons if (e := validate_lesson(l))}
    if bad:
        raise ValueError(f"lecons invalides : {bad}")
    return lessons
