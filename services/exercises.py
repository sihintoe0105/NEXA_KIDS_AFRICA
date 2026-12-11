"""Exercices de conjugaison, de grammaire et d'anglais fabriqués à partir des moteurs et des données."""
import json
import os
import random
import re
from services.conjugation import conjugate, TENSE_LABELS
from services.quizgen import mcq_from_pairs, shuffle_question

_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

VERBS = {1: ["être", "avoir", "chanter", "jouer", "manger", "aimer"],
         2: ["être", "avoir", "aller", "faire", "finir", "regarder", "parler", "marcher", "dormir"],
         3: ["être", "avoir", "aller", "faire", "finir", "prendre", "venir", "dire", "voir", "lire", "écrire", "choisir"],
         4: ["être", "avoir", "aller", "faire", "finir", "prendre", "venir", "dire", "voir", "pouvoir", "vouloir", "partir", "attendre"],
         5: ["être", "avoir", "aller", "faire", "prendre", "venir", "pouvoir", "vouloir", "savoir", "devoir", "voir", "écrire", "mettre"],
         6: ["être", "avoir", "aller", "faire", "prendre", "venir", "pouvoir", "vouloir", "savoir", "devoir", "voir", "connaître", "recevoir"]}
TENSES = {1: ["present"], 2: ["present"], 3: ["present", "futur_simple", "passe_compose"],
          4: ["present", "futur_simple", "passe_compose", "imparfait"],
          5: ["present", "futur_simple", "passe_compose", "imparfait", "conditionnel_present"],
          6: ["present", "futur_simple", "passe_compose", "imparfait", "conditionnel_present", "subjonctif_present", "plus_que_parfait"]}
_PRON = ["je", "tu", "il", "nous", "vous", "ils"]


def accepted_forms(form: str) -> list[str]:
    """Variantes acceptées pour une forme comme « qu'il/elle chante » ou « nous sommes allé(e)s »."""
    f = form
    out = {f}
    for a, b in (("il/elle", "il"), ("il/elle", "elle"), ("ils/elles", "ils"), ("ils/elles", "elles")):
        if a in f:
            out.add(f.replace(a, b))
    for x in list(out):
        out.add(re.sub(r"^(que |qu')", "", x))
        out.add(re.sub(r"\(e\)(\(s\))?|\(e\)s", lambda m: "", x))   # sans l'accord noté
    core = set()
    for x in out:
        m = re.match(r"^(?:que |qu')?(?:j'|je |tu |il |elle |ils |elles |nous |vous )(.*)$", x)
        if m:
            core.add(m[1])
    return sorted(out | core)


def conjugation_exercises(level: int, n: int = 10, seed: int | None = None) -> list[dict]:
    r = random.Random(seed)
    out = []
    for i in range(n):
        verb, tense, p = r.choice(VERBS[level]), r.choice(TENSES[level]), r.randrange(6)
        form = conjugate(verb)[tense][p]
        pron = {"il": r.choice(["il", "elle"]), "ils": r.choice(["ils", "elles"])}.get(_PRON[p], _PRON[p])
        out.append({"id": f"cj{level}-{i + 1}", "type": "reponse_courte",
                    "text": f"Conjugue « {verb} » au {TENSE_LABELS[tense].lower()} : {pron} …",
                    "answer": accepted_forms(form), "correction": f"{TENSE_LABELS[tense]} de « {verb} » : {form}.",
                    "theme": "conjugaison"})
    return out


def _load(name):
    with open(os.path.join(_DATA, name), encoding="utf-8") as f:
        return json.load(f)


def grammar_questions(kind: str, n: int = 10, seed: int | None = None) -> list[dict]:
    """kind : homophones | nature_des_mots | types_de_phrases | sujet."""
    r = random.Random(seed)
    items = _load("grammaire.json")[kind]
    chosen = r.sample(items, min(n, len(items)))
    return [shuffle_question(q, r.randint(0, 10**6)) for q in chosen]


def english_quiz(category: str, direction: str = "fr_en", n: int = 8, seed: int | None = None) -> list[dict]:
    """direction : fr_en (trouve l'anglais) ou en_fr (trouve le français)."""
    pairs = [tuple(p) for p in _load("anglais.json")["vocabulaire"][category]]
    if direction == "en_fr":
        pairs = [(en, fr) for fr, en in pairs]
        tpl = "Que veut dire « {q} » en français ?"
    else:
        tpl = "Comment dit-on « {q} » en anglais ?"
    return mcq_from_pairs(pairs, tpl, n=n, seed=seed)


def english_grammar_questions(n: int = 10, seed: int | None = None) -> list[dict]:
    r = random.Random(seed)
    items = _load("anglais.json")["grammaire"]
    return [shuffle_question(q, r.randint(0, 10**6)) for q in r.sample(items, min(n, len(items)))]
