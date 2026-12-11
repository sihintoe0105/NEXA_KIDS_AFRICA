"""Génère les fragments LaTeX (tables de conjugaison, contes, géographie, exemples de calcul) à partir des données."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(ROOT), "gen")
sys.path.insert(0, ROOT)
from services.conjugation import conjugate, TENSE_LABELS
from services import mathgen, numbers_fr

def esc(t):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$")):
        t = t.replace(a, b)
    return t.replace("−", "$-$").replace("×", "$\\times$").replace("÷", "$\\div$").replace("²", "\\textsuperscript{2}")

def w(name, s):
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)

# 1. conjugaisons
parts = []
for v in ["être", "avoir", "chanter", "finir", "aller"]:
    c = conjugate(v)
    parts.append(f"\\subsubsection*{{Le verbe « {v} »}}\n\\footnotesize\n")
    for group in (["present", "imparfait", "passe_simple", "futur_simple"], ["conditionnel_present", "subjonctif_present", "passe_compose", "plus_que_parfait"]):
        parts.append("\\begin{tabular}{@{}" + "p{3.55cm}" * 4 + "@{}}\\toprule\n")
        parts.append(" & ".join(f"\\textbf{{{TENSE_LABELS[t]}}}" for t in group) + "\\\\\\midrule\n")
        for i in range(6):
            parts.append(" & ".join(esc(c[t][i]) for t in group) + "\\\\\n")
        parts.append("\\bottomrule\\end{tabular}\\par\\medskip\n")
    parts.append(f"Impératif\\fr: {esc(' / '.join(c['imperatif_present']))}\\hfill Participe passé\\fr: {esc(c['participe_passe'])}\\par\\normalsize\n")
w("conj_exemples.tex", "".join(parts))

# 2. contes
st = json.load(open(os.path.join(ROOT, "data", "contes_africains.json"), encoding="utf-8"))
p = []
for s in st:
    p.append(f"\\subsection*{{{esc(s['titre'])} \\small(niveau {s['niveau']}, {s['code']})}}\n\\emph{{{esc(s['origine'])}}}\\par\\smallskip\n")
    p.append("\n\n".join(esc(x) for x in s["texte"]) + "\n\n")
    p.append(f"\\begin{{note}}[Morale]{esc(s['morale'])}\\end{{note}}\n\\textbf{{Questions}}\\fr:\n\\begin{{enumerate}}[nosep]\n")
    for q in s["questions"]:
        ch = ", ".join(f"{'\\textbf{' + esc(c) + '}' if i == q['answer'] else esc(c)}" for i, c in enumerate(q["choices"]))
        p.append(f"\\item {esc(q['text'])} ({ch})\n")
    p.append("\\end{enumerate}\n")
w("contes.tex", "".join(p))

# 3. géographie
pays = json.load(open(os.path.join(ROOT, "data", "africa_pays.json"), encoding="utf-8"))
rows = []
half = 27
for i in range(half):
    a, b = pays[i], pays[i + half]
    rows.append(f"{esc(a['pays'])}&{esc(a['capitale'])}&{esc(b['pays'])}&{esc(b['capitale'])}\\\\\n")
w("pays.tex", "\\footnotesize\\begin{longtable}{@{}p{3.9cm}p{3.3cm}p{3.9cm}p{3.3cm}@{}}\\toprule\n\\textbf{Pays}&\\textbf{Capitale}&\\textbf{Pays}&\\textbf{Capitale}\\\\\\midrule\\endhead\n" + "".join(rows) + "\\bottomrule\\end{longtable}\\normalsize\n")

# 4. exemples de calcul
rows = []
for lvl in range(1, 7):
    for q in mathgen.generate(lvl, 3, seed=2026):
        rows.append(f"{lvl}&{esc(q['text'])}&{esc(q['answer'][0])}\\\\\n")
w("calculs.tex", "\\begin{tabular}{@{}cp{9.5cm}p{3cm}@{}}\\toprule\\textbf{Niv.}&\\textbf{Question}&\\textbf{Réponse}\\\\\\midrule\n" + "".join(rows) + "\\bottomrule\\end{tabular}\n")
nums = [0, 17, 71, 80, 91, 200, 1999, 80000]
w("nombres.tex", "\\begin{tabular}{@{}rl@{}}\\toprule\\textbf{Nombre}&\\textbf{En lettres}\\\\\\midrule\n" + "".join(f"{n:,}".replace(",", "\\,") + f"&{numbers_fr.to_words(n)}\\\\\n" for n in nums) + "\\bottomrule\\end{tabular}\n")
tbl = "\\begin{tabular}{@{}" + "l" * 5 + "@{}}\\toprule\n" + "\\\\\n".join(" & ".join(f"{n} $\\times$ {k} = {n*k}" for n in range(1, 6)) for k in range(0, 11)) + "\\\\\\bottomrule\\end{tabular}\n"
w("table_mult.tex", tbl)
print("ok")

# 5. grammaire / orthographe / anglais
g = json.load(open(os.path.join(ROOT, "data", "grammaire.json"), encoding="utf-8"))
rows = []
for q in g["homophones"][:12]:
    rows.append(f"{esc(q['text'].replace('Complète : ', ''))}&{esc(q['choices'][q['answer']])}&{esc(q['correction'])}\\\\\n")
w("homophones.tex", "\\footnotesize\\begin{tabular}{@{}p{4.6cm}p{1.4cm}p{9cm}@{}}\\toprule\\textbf{Phrase}&\\textbf{Réponse}&\\textbf{Explication}\\\\\\midrule\n" + "".join(rows) + "\\bottomrule\\end{tabular}\\normalsize\n")
o = json.load(open(os.path.join(ROOT, "data", "orthographe.json"), encoding="utf-8"))
pl = " & ".join(["Singulier", "Pluriel"] * 3)
r1 = [f"{esc(a)}&{esc(b)}" for a, b in o["pluriels"][:18]]
rows = ["&".join(r1[i:i + 3]) + "\\\\\n" for i in range(0, 18, 3)]
w("pluriels.tex", "\\begin{tabular}{@{}llllll@{}}\\toprule\\textbf{Singulier}&\\textbf{Pluriel}&\\textbf{Singulier}&\\textbf{Pluriel}&\\textbf{Singulier}&\\textbf{Pluriel}\\\\\\midrule\n" + "".join(rows) + "\\bottomrule\\end{tabular}\n")
f = [f"{esc(a)}&{esc(b)}" for a, b in o["feminins"][:18]]
w("feminins.tex", "\\begin{tabular}{@{}llllll@{}}\\toprule\\textbf{Masculin}&\\textbf{Féminin}&\\textbf{Masculin}&\\textbf{Féminin}&\\textbf{Masculin}&\\textbf{Féminin}\\\\\\midrule\n" + "".join("&".join(f[i:i + 3]) + "\\\\\n" for i in range(0, 18, 3)) + "\\bottomrule\\end{tabular}\n")
w("dictees.tex", "\\begin{itemize}[nosep]\n" + "".join(f"\\item \\textbf{{Niveau {k}}}\\fr: " + esc(" ".join(v)) + "\n" for k, v in o["dictees"].items()) + "\\end{itemize}\n")
en = json.load(open(os.path.join(ROOT, "data", "anglais.json"), encoding="utf-8"))
cats = list(en["vocabulaire"].items())
rows = [f"{esc(k.replace('_', ' '))}&{len(v)}&{esc(', '.join(a + ' = ' + b for a, b in v[:3]))}\\\\\n" for k, v in cats]
w("anglais_cats.tex", "\\footnotesize\\begin{tabular}{@{}lcp{10cm}@{}}\\toprule\\textbf{Thème}&\\textbf{Mots}&\\textbf{Exemples (français = anglais)}\\\\\\midrule\n" + "".join(rows) + "\\bottomrule\\end{tabular}\\normalsize\n")
tb = "".join(f"{esc(k)}&{esc(v)}&{esc(en['to_have'][k])}\\\\\n" for k, v in en["to_be"].items())
w("anglais_be.tex", "\\begin{tabular}{@{}lll@{}}\\toprule\\textbf{Sujet}&\\textbf{to be}&\\textbf{to have}\\\\\\midrule\n" + tb + "\\bottomrule\\end{tabular}\n")
# exemple d'exercices de conjugaison générés
from services import exercises
rows = []
for lvl in (1, 3, 5, 6):
    for q in exercises.conjugation_exercises(lvl, 2, seed=11):
        rows.append(f"{lvl}&{esc(q['text'])}&{esc(q['answer'][0])}\\\\\n")
w("exo_conj.tex", "\\footnotesize\\begin{tabular}{@{}cp{8cm}p{5cm}@{}}\\toprule\\textbf{Niv.}&\\textbf{Consigne}&\\textbf{Réponse}\\\\\\midrule\n" + "".join(rows) + "\\bottomrule\\end{tabular}\\normalsize\n")
print("ok2")
