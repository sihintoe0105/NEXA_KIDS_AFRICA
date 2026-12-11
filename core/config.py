"""Constantes de configuration de NEXA KIDS AFRICA."""
from dataclasses import dataclass

APP_NAME = "NEXA KIDS AFRICA"
SCHEMA_VERSION = 1          # version du format de sauvegarde (voir services/storage.py)
XP_PER_LEVEL = 50           # base proposee : 50 XP par palier (parametrable)

LEVELS = (1, 2, 3, 4, 5, 6)  # 1ere a 6eme annee
SUBJECTS = {
    "francais": "Français",
    "maths": "Mathématiques",
    "sciences": "Sciences et découverte",
    "histgeo": "Histoire-géographie et culture",
    "anglais": "Anglais",
    "culture": "Culture générale",
}


@dataclass(frozen=True)
class Rules:
    """Regles de recompense, a parametrer par niveau et par matiere."""
    xp_lesson: int = 10
    xp_exercise_correct: int = 5
    xp_quiz_per_point: int = 2
    pass_ratio: float = 0.5   # seuil de reussite d'un quiz
