import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from services import xp, scoring, storage, content

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "data", "sample", "lessons_sample.json")


def test_level_thresholds():
    assert xp.level_from_xp(0) == 1
    assert xp.level_from_xp(49) == 1
    assert xp.level_from_xp(50) == 2          # 50 XP par palier
    assert xp.level_from_xp(250) == 6
    assert xp.progress_in_level(120) == (20, 50)
    with pytest.raises(ValueError):
        xp.level_from_xp(-1)


def test_scoring_and_explanations():
    qs = content.load_lessons(SAMPLE)[0]["questions"]
    r = scoring.score_quiz(qs, [1, True, "Quarante "])
    assert (r["score"], r["total"]) == (3, 3)
    r = scoring.score_quiz(qs, [0, True, "41"])
    assert r["score"] == 1 and len(r["to_review"]) == 2
    assert "4 × 10" in r["to_review"][0]["correction"]


def test_short_answer_is_accent_and_case_tolerant():
    q = {"type": "reponse_courte", "answer": "Élève"}
    assert scoring.check_answer(q, "  eleve ")


def test_profile_persistence_after_reopen(tmp_path):
    p = str(tmp_path / "save.json")
    s = storage.Store(p)
    prof = s.add_profile("Mariama", 3)
    prof["xp"] = 60
    s.save()
    s2 = storage.Store(p)
    s2.load()
    assert s2.data["profiles"][0]["nickname"] == "Mariama"
    assert s2.data["profiles"][0]["xp"] == 60
    assert xp.level_from_xp(s2.data["profiles"][0]["xp"]) == 2


def test_corrupted_file_falls_back_to_backup(tmp_path):
    p = str(tmp_path / "save.json")
    s = storage.Store(p)
    s.add_profile("A", 1)
    s.add_profile("B", 2)         # cree la sauvegarde .bak avec le profil A
    with open(p, "w") as f:
        f.write("{corrompu")
    s2 = storage.Store(p)
    s2.load()
    assert len(s2.data["profiles"]) == 1


def test_migration_from_unversioned_format(tmp_path):
    p = tmp_path / "old.json"
    p.write_text(json.dumps({"profiles": [{"nickname": "X"}]}))
    s = storage.Store(str(p))
    s.load()
    assert s.data["schema_version"] == 1 and s.data["profiles"][0]["nickname"] == "X"


def test_newer_schema_is_refused(tmp_path):
    p = tmp_path / "new.json"
    p.write_text(json.dumps({"schema_version": 99, "profiles": []}))
    with pytest.raises(ValueError):
        storage.Store(str(p)).load()


def test_badges():
    prof = {"lessons_done": ["L1"], "xp": 0, "stats": {}, "badges": []}
    assert xp.new_badges(prof) == ["first_lesson"]


def test_content_validation():
    assert content.validate_lesson({"code": "x"})[0].startswith("champ manquant")
    lesson = content.load_lessons(SAMPLE)[0]
    assert content.validate_lesson(lesson) == []
    lesson["niveau"] = 9
    assert "niveau hors 1..6" in content.validate_lesson(lesson)


def test_invalid_level_rejected():
    with pytest.raises(ValueError):
        storage.new_profile("Z", 7)
