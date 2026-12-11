"""XP, paliers et badges (la gamification soutient l'apprentissage, elle ne le remplace pas)."""
from core.config import XP_PER_LEVEL


def level_from_xp(xp: int, per_level: int = XP_PER_LEVEL) -> int:
    """Palier atteint : 1 au depart, +1 tous les `per_level` XP."""
    if xp < 0 or per_level <= 0:
        raise ValueError("xp >= 0 et per_level > 0 requis")
    return 1 + xp // per_level


def progress_in_level(xp: int, per_level: int = XP_PER_LEVEL) -> tuple[int, int]:
    """(XP acquis dans le palier courant, XP du palier) pour une barre de progression."""
    return xp % per_level, per_level


BADGES = {
    "first_lesson": "Première leçon terminée",
    "ten_exercises": "10 exercices réussis",
    "level_5": "Palier 5 atteint",
}


def new_badges(profile: dict) -> list[str]:
    """Badges mérités par le profil et pas encore obtenus."""
    earned = set(profile.get("badges", []))
    stats = profile.get("stats", {})
    rules = {
        "first_lesson": len(profile.get("lessons_done", [])) >= 1,
        "ten_exercises": stats.get("exercises_correct", 0) >= 10,
        "level_5": level_from_xp(profile.get("xp", 0)) >= 5,
    }
    return [b for b, ok in rules.items() if ok and b not in earned]
