"""Générateur d'exercices de calcul, avec réponse et correction, par niveau (1 à 6).

Les questions suivent le schéma de services/content.py (type "reponse_courte").
Un germe (seed) rend la série reproductible : utile pour les tests et pour les examens blancs.
"""
import random
from fractions import Fraction


def multiplication_table(n: int, upto: int = 10) -> list[str]:
    return [f"{n} × {k} = {n * k}" for k in range(0, upto + 1)]


def _q(text, ans, corr, topic):
    return {"type": "reponse_courte", "text": text, "answer": [str(ans)], "correction": corr, "topic": topic}


def _add(r, hi):
    a, b = r.randint(0, hi), r.randint(0, hi)
    return _q(f"{a} + {b} = ?", a + b, f"{a} + {b} = {a + b}.", "addition")


def _sub(r, hi):
    a, b = sorted((r.randint(0, hi), r.randint(0, hi)), reverse=True)
    return _q(f"{a} − {b} = ?", a - b, f"{a} − {b} = {a - b}.", "soustraction")


def _mul(r, lo, hi):
    a, b = r.randint(lo, hi), r.randint(2, 10)
    return _q(f"{a} × {b} = ?", a * b, f"{a} × {b} = {a * b}.", "multiplication")


def _div(r, hi):
    b, c = r.randint(2, 10), r.randint(1, hi)
    return _q(f"{b * c} ÷ {b} = ?", c, f"{c} × {b} = {b * c}, donc {b * c} ÷ {b} = {c}.", "division")


def _missing(r, hi):
    a, s = r.randint(1, hi), r.randint(1, hi)
    return _q(f"{a} + ... = {a + s}", s, f"{a + s} − {a} = {s}.", "complement")


def _fraction_of(r):
    d = r.choice([2, 3, 4, 5, 10])
    q = r.randint(1, 10) * d
    return _q(f"Quel est 1/{d} de {q} ?", q // d, f"{q} ÷ {d} = {q // d}.", "fraction")


def _frac_add(r):
    d = r.choice([3, 4, 5, 6, 8, 10])
    a = r.randint(1, d - 2)
    b = r.randint(1, d - a - 1) if d - a - 1 >= 1 else 1
    s = Fraction(a + b, d)
    ans = f"{s.numerator}/{s.denominator}" if s.denominator != 1 else str(s.numerator)
    return _q(f"{a}/{d} + {b}/{d} = ? (fraction simplifiée)", ans, f"On additionne les numérateurs : {a + b}/{d} = {ans}.", "fraction")


def _rect(r):
    L, l = r.randint(3, 20), r.randint(2, 12)
    if r.random() < 0.5:
        return _q(f"Périmètre d'un rectangle de {L} cm sur {l} cm (en cm) ?", 2 * (L + l), f"2 × ({L} + {l}) = {2 * (L + l)} cm.", "perimetre")
    return _q(f"Aire d'un rectangle de {L} cm sur {l} cm (en cm²) ?", L * l, f"{L} × {l} = {L * l} cm².", "aire")


def _percent(r):
    p, base = r.choice([10, 20, 25, 50]), r.choice([40, 80, 100, 200, 400])
    return _q(f"Combien font {p} % de {base} ?", base * p // 100, f"{p} % de {base} = {base} × {p} ÷ 100 = {base * p // 100}.", "pourcentage")


def _money(r):
    pr, n = r.choice([500, 1000, 2000, 2500]), r.randint(2, 6)
    return _q(f"Au marché, un cahier coûte {pr} GNF. Combien coûtent {n} cahiers (en GNF) ?", pr * n,
              f"{pr} × {n} = {pr * n} GNF.", "probleme")


def _time(r):
    h, d = r.randint(1, 9), r.randint(1, 3)
    return _q(f"Il est {h} h. Quelle heure sera-t-il dans {d} heure(s) ? (réponds par un nombre)", h + d, f"{h} + {d} = {h + d}.", "heure")


def _decimal_add(r):
    a, b = r.randint(11, 99) / 10, r.randint(11, 99) / 10
    return _q(f"{a} + {b} = ?", round(a + b, 1), f"{a} + {b} = {round(a + b, 1)}.", "decimaux")


# niveau -> fabriques de questions
def _factories(level: int):
    return {
        1: [lambda r: _add(r, 10), lambda r: _sub(r, 10), lambda r: _missing(r, 10), lambda r: _add(r, 20)],
        2: [lambda r: _add(r, 100), lambda r: _sub(r, 100), lambda r: _mul(r, 2, 2), lambda r: _mul(r, 5, 5), lambda r: _time(r)],
        3: [lambda r: _add(r, 1000), lambda r: _sub(r, 1000), lambda r: _mul(r, 2, 10), lambda r: _div(r, 10), _money],
        4: [lambda r: _mul(r, 11, 99), lambda r: _div(r, 20), _fraction_of, _money, lambda r: _add(r, 10000)],
        5: [lambda r: _mul(r, 100, 999), _fraction_of, _rect, _decimal_add, _money],
        6: [_percent, _frac_add, _rect, _decimal_add, lambda r: _mul(r, 100, 999), _fraction_of],
    }[level]


def generate(level: int, n: int = 10, seed: int | None = None) -> list[dict]:
    """n questions de calcul pour le niveau (1 à 6), reproductibles avec `seed`."""
    if not 1 <= level <= 6:
        raise ValueError("niveau entre 1 et 6")
    r = random.Random(seed)
    fs = _factories(level)
    out = []
    for i in range(n):
        q = fs[i % len(fs)](r)
        q["id"] = f"m{level}-{i + 1}"
        out.append(q)
    return out
