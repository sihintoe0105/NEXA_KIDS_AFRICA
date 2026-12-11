import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from services import orthography, exercises, scoring
D = os.path.join(os.path.dirname(__file__), "..", "data")
load = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))


def test_plural_rule_matches_curated_data():
    for s, p in load("orthographe.json")["pluriels"]:
        assert orthography.plural(s) == p, (s, p)


def test_curated_feminines_not_empty_and_distinct_or_epicene():
    for m, f in load("orthographe.json")["feminins"]:
        assert m and f


def test_spelling_quiz_valid_and_not_always_first():
    qs = orthography.spelling_questions(25, seed=1)
    assert all(q["choices"][q["answer"]] and len(set(q["choices"])) == 3 for q in qs)
    assert len({q["answer"] for q in qs}) > 1   # la bonne réponse change de place
    for q in qs:
        assert q["correction"].count("«") == 1 and q["choices"][q["answer"]] in q["correction"]


def test_dictations_cover_six_levels():
    for lvl in range(1, 7):
        assert orthography.dictation(lvl)


def test_homophone_answers_are_consistent():
    for q in load("grammaire.json")["homophones"]:
        assert 0 <= q["answer"] < len(q["choices"]) and q["correction"]
        assert "___" in q["text"]


def test_nature_and_types_have_valid_answers():
    g = load("grammaire.json")
    for key in ("nature_des_mots", "types_de_phrases"):
        for q in g[key]:
            assert 0 <= q["answer"] < len(q["choices"])


def test_conjugation_exercises_are_correct_and_graded():
    for lvl in range(1, 7):
        qs = exercises.conjugation_exercises(lvl, 40, seed=5)
        assert qs == exercises.conjugation_exercises(lvl, 40, seed=5)
        for q in qs:
            assert scoring.check_answer(q, q["answer"][0])
            assert scoring.check_answer(q, q["answer"][-1])


@pytest.mark.parametrize("form,good", [("qu'il/elle chante", "il chante"), ("nous sommes allé(e)s", "nous sommes allés"),
                                       ("j'ai chanté", "ai chanté"), ("que nous finissions", "nous finissions")])
def test_accepted_forms(form, good):
    assert good in exercises.accepted_forms(form) or scoring.normalize(good) in {scoring.normalize(x) for x in exercises.accepted_forms(form)}


def test_english_quizzes_both_directions():
    data = load("anglais.json")["vocabulaire"]
    assert len(data) >= 12
    for cat, pairs in data.items():
        if len(pairs) < 4:
            continue
        for direction in ("fr_en", "en_fr"):
            for q in exercises.english_quiz(cat, direction, n=4, seed=1):
                assert q["choices"][q["answer"]] in [x for p in pairs for x in p]
                assert len(set(q["choices"])) == 4


def test_english_grammar_answers():
    for q in exercises.english_grammar_questions(10, seed=2):
        assert q["choices"][q["answer"]] in ("am", "is", "are", "has", "have")


def test_to_be_to_have_tables():
    d = load("anglais.json")
    assert d["to_be"]["I"] == "am" and d["to_be"]["he/she/it"] == "is" and d["to_have"]["he/she/it"] == "has"
