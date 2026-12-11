"""Génère data/conjugaisons.json (tous les temps pour chaque verbe de data/verbes.txt) et data/quiz_geographie.json."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from services.conjugation import conjugate, UnknownVerb
from services.quizgen import mcq_from_pairs

verbs = open(os.path.join(ROOT, "data", "verbes.txt"), encoding="utf-8").read().split()
# les verbes pronominaux sont écrits « se laver » : on les regroupe
tokens, i = [], 0
while i < len(verbs):
    if verbs[i] == "se" and i + 1 < len(verbs):
        tokens.append("se " + verbs[i + 1]); i += 2
    else:
        tokens.append(verbs[i]); i += 1
out, skipped = {}, []
for v in tokens:
    try:
        out[v] = conjugate(v)
    except UnknownVerb:
        skipped.append(v)
json.dump(out, open(os.path.join(ROOT, "data", "conjugaisons.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "verbes conjugués ;", "non couverts :", skipped)

pays = json.load(open(os.path.join(ROOT, "data", "africa_pays.json"), encoding="utf-8"))
pairs = [(p["pays"], p["capitale"]) for p in pays]
quiz = mcq_from_pairs(pairs, "Quelle est la capitale de : {q} ?", n=54, seed=2026)
json.dump(quiz, open(os.path.join(ROOT, "data", "quiz_geographie.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(quiz), "questions de géographie")
