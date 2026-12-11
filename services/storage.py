"""Sauvegarde locale JSON : ecriture atomique, sauvegarde de securite, migration de version."""
import json
import os
import shutil
import tempfile
import uuid
from core.config import SCHEMA_VERSION


def new_profile(nickname: str, level: int) -> dict:
    """Donnees minimales uniquement (prenom ou pseudonyme et niveau)."""
    if not 1 <= level <= 6:
        raise ValueError("niveau entre 1 et 6")
    return {"id": uuid.uuid4().hex[:8], "nickname": nickname.strip(), "level": level, "xp": 0,
            "badges": [], "lessons_done": [], "lessons_review": [],
            "results": [], "stats": {"exercises_correct": 0},
            "prefs": {"sound": True, "text_scale": 1.0}}


def _migrate(data: dict) -> dict:
    """Chaine de migrations : chaque etape passe de la version v a v+1."""
    v = data.get("schema_version", 0)
    if v == 0:  # format anterieur sans version : on l'enveloppe
        data = {"schema_version": 1, "profiles": data.get("profiles", [])}
        v = 1
    # if v == 1: ... migration vers 2 a ajouter ici
    if v > SCHEMA_VERSION:
        raise ValueError("sauvegarde creee par une version plus recente de l'application")
    return data


class Store:
    def __init__(self, path: str):
        self.path = path
        self.data = {"schema_version": SCHEMA_VERSION, "profiles": []}

    def load(self) -> dict:
        for candidate in (self.path, self.path + ".bak"):   # repli sur la sauvegarde
            try:
                with open(candidate, encoding="utf-8") as f:
                    self.data = _migrate(json.load(f))
                return self.data
            except FileNotFoundError:
                continue
            except json.JSONDecodeError:
                continue
        return self.data

    def save(self) -> None:
        d = os.path.dirname(self.path) or "."
        os.makedirs(d, exist_ok=True)
        if os.path.exists(self.path):
            shutil.copyfile(self.path, self.path + ".bak")
        fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)         # remplacement atomique
        except BaseException:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise

    def add_profile(self, nickname: str, level: int) -> dict:
        p = new_profile(nickname, level)
        self.data["profiles"].append(p)
        self.save()
        return p
