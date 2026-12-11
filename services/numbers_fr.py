"""Nombres en lettres (0 à 999 999), orthographe rectifiée non utilisée (traits d'union classiques)."""
_U = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
      "treize", "quatorze", "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]
_T = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}


def _under100(n: int, final: bool) -> str:
    if n < 20:
        return _U[n]
    t, u = divmod(n, 10)
    if t in _T:
        if u == 0:
            return _T[t]
        return _T[t] + (" et un" if u == 1 else "-" + _U[u])
    if t == 7:   # 70-79 : soixante + 10..19
        r = n - 60
        return "soixante et onze" if r == 11 else "soixante-" + _U[r]
    # 80-99 : quatre-vingt(s)
    if n == 80:
        return "quatre-vingts" if final else "quatre-vingt"
    return "quatre-vingt-" + _U[n - 80]


def _under1000(n: int, final: bool) -> str:
    h, r = divmod(n, 100)
    if h == 0:
        return _under100(r, final)
    head = "cent" if h == 1 else _U[h] + " cent"
    if r == 0:
        return head + ("s" if h > 1 and final else "")
    return head + " " + _under100(r, final)


def to_words(n: int) -> str:
    if not 0 <= n < 1_000_000:
        raise ValueError("0 <= n < 1 000 000")
    if n < 1000:
        return _under1000(n, True)
    k, r = divmod(n, 1000)
    head = "mille" if k == 1 else _under1000(k, False) + " mille"
    return head if r == 0 else head + " " + _under1000(r, True)
