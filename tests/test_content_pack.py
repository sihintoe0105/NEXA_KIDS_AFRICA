import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from services import mathgen, numbers_fr, quizgen, scoring
D = os.path.join(os.path.dirname(__file__), "..", "data")
load = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))


@pytest.mark.parametrize("n,w", [(0, "zéro"), (21, "vingt et un"), (71, "soixante et onze"), (80, "quatre-vingts"),
    (81, "quatre-vingt-un"), (99, "quatre-vingt-dix-neuf"), (100, "cent"), (200, "deux cents"), (201, "deux cent un"),
    (1000, "mille"), (80000, "quatre-vingt mille"), (2024, "deux mille vingt-quatre")])
def test_numbers(n, w):
    assert numbers_fr.to_words(n) == w


def test_math_reproducible_and_correct():
    for level in range(1, 7):
        a, b = mathgen.generate(level, 60, seed=7), mathgen.generate(level, 60, seed=7)
        assert a == b
        for q in a:
            assert q["answer"] and q["correction"]
            m = re.fullmatch(r"(\d+) ([+−×÷]) (\d+) = \?", q["text"])
            if m:
                x, op, y = int(m[1]), m[2], int(m[3])
                exp = {"+": lambda: x + y, "−": lambda: x - y, "×": lambda: x * y, "÷": lambda: x / y}[op]()
                assert float(q["answer"][0]) == exp, q


def test_math_answers_accepted_by_scorer():
    for q in mathgen.generate(4, 20, seed=1):
        assert scoring.check_answer(q, q["answer"][0])


def test_tables():
    assert mathgen.multiplication_table(7)[8] == "7 × 8 = 56"


def test_geography_is_54_and_unique():
    pays = load("africa_pays.json")
    assert len(pays) == 54 and len({p["pays"] for p in pays}) == 54
    assert {"pays": "Guinée", "capitale": "Conakry"} in pays


def test_geography_quiz_consistent():
    capital = {p["pays"]: p["capitale"] for p in load("africa_pays.json")}
    for q in load("quiz_geographie.json"):
        country = re.search(r"de : (.*) \?", q["text"])[1]
        assert q["choices"][q["answer"]] == capital[country]
        assert len(set(q["choices"])) == len(q["choices"])


def test_stories_wellformed():
    stories = load("contes_africains.json")
    assert len(stories) >= 6 and len({s["code"] for s in stories}) == len(stories)
    for s in stories:
        assert s["texte"] and s["morale"] and "valider" in s["statut"]
        for q in s["questions"]:
            assert 0 <= q["answer"] < len(q["choices"]) and q["correction"]


def test_conjugation_pack_complete():
    c = load("conjugaisons.json")
    assert len(c) >= 140
    for v, tenses in c.items():
        for t in ("present", "imparfait", "passe_simple", "futur_simple", "conditionnel_present", "subjonctif_present",
                  "passe_compose", "plus_que_parfait", "futur_anterieur", "conditionnel_passe", "subjonctif_passe"):
            assert len(tenses[t]) == 6 and all(tenses[t]), (v, t)


def test_vocab_quiz_generation():
    pairs = [tuple(p) for p in load("anglais.json")["vocabulaire"]["couleurs"]]
    qs = quizgen.mcq_from_pairs(pairs, "Comment dit-on « {q} » en anglais ?", n=5, seed=3)
    assert all(q["choices"][q["answer"]] in dict(pairs).values() for q in qs)
