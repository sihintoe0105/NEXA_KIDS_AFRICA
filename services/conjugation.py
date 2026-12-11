"""Moteur de conjugaison française (proposition).

Couverture : tout verbe en -er (avec changements orthographiques), tout verbe du 2e groupe (-ir/-issant),
les familles -dre, -uire, -aître, les verbes de type « partir » et « ouvrir », plus une table de
verbes irréguliers fréquents (et leurs dérivés par préfixe). Un verbe hors couverture lève
`UnknownVerb` : il faut alors l'ajouter à IRREGULAR (jamais de forme inventée).
"""
import re

PERSONS = ["je", "tu", "il/elle", "nous", "vous", "ils/elles"]
TENSES = ["present", "imparfait", "passe_simple", "futur_simple", "conditionnel_present",
          "subjonctif_present", "imperatif_present", "passe_compose", "plus_que_parfait",
          "futur_anterieur", "conditionnel_passe", "subjonctif_passe"]
TENSE_LABELS = {"present": "Présent", "imparfait": "Imparfait", "passe_simple": "Passé simple",
                "futur_simple": "Futur simple", "conditionnel_present": "Conditionnel présent",
                "subjonctif_present": "Subjonctif présent", "imperatif_present": "Impératif présent",
                "passe_compose": "Passé composé", "plus_que_parfait": "Plus-que-parfait",
                "futur_anterieur": "Futur antérieur", "conditionnel_passe": "Conditionnel passé",
                "subjonctif_passe": "Subjonctif passé"}
VOWELS = "aeiouyhàâéèêëîïôùû"


class UnknownVerb(ValueError):
    pass


def _s(*forms):  # liste de 6 formes
    return list(forms)


# pres : 6 formes ; impf : radical ; fut : radical ; ps : (radical, type) ; subj : (rad. sing/3pl, rad. nous/vous) ou liste de 6 ;
# pp : participe passé ; imp : 3 formes ou None ; aux : 'avoir' | 'etre'
IRREGULAR = {
 "être": dict(pres=_s("suis", "es", "est", "sommes", "êtes", "sont"), impf="ét", fut="ser", ps=("f", "u"),
              subj=_s("sois", "sois", "soit", "soyons", "soyez", "soient"), pp="été", imp=["sois", "soyons", "soyez"], aux="avoir"),
 "avoir": dict(pres=_s("ai", "as", "a", "avons", "avez", "ont"), impf="av", fut="aur", ps=("e", "u"),
               subj=_s("aie", "aies", "ait", "ayons", "ayez", "aient"), pp="eu", imp=["aie", "ayons", "ayez"], aux="avoir"),
 "aller": dict(pres=_s("vais", "vas", "va", "allons", "allez", "vont"), impf="all", fut="ir", ps=("all", "a"),
               subj=("aill", "all"), pp="allé", imp=["va", "allons", "allez"], aux="etre"),
 "faire": dict(pres=_s("fais", "fais", "fait", "faisons", "faites", "font"), impf="fais", fut="fer", ps=("f", "i"),
               subj=("fass", "fass"), pp="fait", imp=["fais", "faisons", "faites"], aux="avoir"),
 "dire": dict(pres=_s("dis", "dis", "dit", "disons", "dites", "disent"), impf="dis", fut="dir", ps=("d", "i"),
              subj=("diss", "diss"), pp="dit", imp=["dis", "disons", "dites"], aux="avoir"),
 "pouvoir": dict(pres=_s("peux", "peux", "peut", "pouvons", "pouvez", "peuvent"), impf="pouv", fut="pourr", ps=("p", "u"),
                 subj=("puiss", "puiss"), pp="pu", imp=None, aux="avoir"),
 "vouloir": dict(pres=_s("veux", "veux", "veut", "voulons", "voulez", "veulent"), impf="voul", fut="voudr", ps=("voul", "u"),
                 subj=("veuill", "voul"), pp="voulu", imp=["veuille", "veuillons", "veuillez"], aux="avoir"),
 "savoir": dict(pres=_s("sais", "sais", "sait", "savons", "savez", "savent"), impf="sav", fut="saur", ps=("s", "u"),
                subj=("sach", "sach"), pp="su", imp=["sache", "sachons", "sachez"], aux="avoir"),
 "devoir": dict(pres=_s("dois", "dois", "doit", "devons", "devez", "doivent"), impf="dev", fut="devr", ps=("d", "u"),
                subj=("doiv", "dev"), pp="dû", imp=["dois", "devons", "devez"], aux="avoir"),
 "venir": dict(pres=_s("viens", "viens", "vient", "venons", "venez", "viennent"), impf="ven", fut="viendr", ps=("v", "in"),
               subj=("vienn", "ven"), pp="venu", imp=["viens", "venons", "venez"], aux="etre"),
 "tenir": dict(pres=_s("tiens", "tiens", "tient", "tenons", "tenez", "tiennent"), impf="ten", fut="tiendr", ps=("t", "in"),
               subj=("tienn", "ten"), pp="tenu", imp=["tiens", "tenons", "tenez"], aux="avoir"),
 "voir": dict(pres=_s("vois", "vois", "voit", "voyons", "voyez", "voient"), impf="voy", fut="verr", ps=("v", "i"),
              subj=("voi", "voy"), pp="vu", imp=["vois", "voyons", "voyez"], aux="avoir"),
 "prendre": dict(pres=_s("prends", "prends", "prend", "prenons", "prenez", "prennent"), impf="pren", fut="prendr", ps=("pr", "i"),
                 subj=("prenn", "pren"), pp="pris", imp=["prends", "prenons", "prenez"], aux="avoir"),
 "mettre": dict(pres=_s("mets", "mets", "met", "mettons", "mettez", "mettent"), impf="mett", fut="mettr", ps=("m", "i"),
                subj=("mett", "mett"), pp="mis", imp=["mets", "mettons", "mettez"], aux="avoir"),
 "lire": dict(pres=_s("lis", "lis", "lit", "lisons", "lisez", "lisent"), impf="lis", fut="lir", ps=("l", "u"),
              subj=("lis", "lis"), pp="lu", imp=["lis", "lisons", "lisez"], aux="avoir"),
 "écrire": dict(pres=_s("écris", "écris", "écrit", "écrivons", "écrivez", "écrivent"), impf="écriv", fut="écrir", ps=("écriv", "i"),
                subj=("écriv", "écriv"), pp="écrit", imp=["écris", "écrivons", "écrivez"], aux="avoir"),
 "vivre": dict(pres=_s("vis", "vis", "vit", "vivons", "vivez", "vivent"), impf="viv", fut="vivr", ps=("véc", "u"),
               subj=("viv", "viv"), pp="vécu", imp=["vis", "vivons", "vivez"], aux="avoir"),
 "suivre": dict(pres=_s("suis", "suis", "suit", "suivons", "suivez", "suivent"), impf="suiv", fut="suivr", ps=("suiv", "i"),
                subj=("suiv", "suiv"), pp="suivi", imp=["suis", "suivons", "suivez"], aux="avoir"),
 "boire": dict(pres=_s("bois", "bois", "boit", "buvons", "buvez", "boivent"), impf="buv", fut="boir", ps=("b", "u"),
               subj=("boiv", "buv"), pp="bu", imp=["bois", "buvons", "buvez"], aux="avoir"),
 "croire": dict(pres=_s("crois", "crois", "croit", "croyons", "croyez", "croient"), impf="croy", fut="croir", ps=("cr", "u"),
                subj=("croi", "croy"), pp="cru", imp=["crois", "croyons", "croyez"], aux="avoir"),
 "courir": dict(pres=_s("cours", "cours", "court", "courons", "courez", "courent"), impf="cour", fut="courr", ps=("cour", "u"),
                subj=("cour", "cour"), pp="couru", imp=["cours", "courons", "courez"], aux="avoir"),
 "rire": dict(pres=_s("ris", "ris", "rit", "rions", "riez", "rient"), impf="ri", fut="rir", ps=("r", "i"),
              subj=("ri", "ri"), pp="ri", imp=["ris", "rions", "riez"], aux="avoir"),
 "mourir": dict(pres=_s("meurs", "meurs", "meurt", "mourons", "mourez", "meurent"), impf="mour", fut="mourr", ps=("mour", "u"),
                subj=("meur", "mour"), pp="mort", imp=["meurs", "mourons", "mourez"], aux="etre"),
 "naître": dict(pres=_s("nais", "nais", "naît", "naissons", "naissez", "naissent"), impf="naiss", fut="naîtr", ps=("naqu", "i"),
                subj=("naiss", "naiss"), pp="né", imp=["nais", "naissons", "naissez"], aux="etre"),
 "envoyer": dict(pres=_s("envoie", "envoies", "envoie", "envoyons", "envoyez", "envoient"), impf="envoy", fut="enverr", ps=("envoy", "a"),
                 subj=("envoi", "envoy"), pp="envoyé", imp=["envoie", "envoyons", "envoyez"], aux="avoir"),
}
IRREGULAR["vouloir"]["ps"] = ("voul", "u")

PREFIXED = {"prendre": ["ap", "com", "sur", "re", "entre"], "mettre": ["per", "pro", "re", "com", "ad"],
            "venir": ["de", "re", "par", "sou"], "tenir": ["main", "re", "ob", "con", "sou"],
            "voir": ["re", "entre"], "faire": ["re"], "dire": ["re"], "lire": ["re", "é"],
            "suivre": ["pour"], "courir": ["par", "ac"], "écrire": []}
_DERIVED = {p + b: b for b, pre in PREFIXED.items() for p in pre}
ETRE_VERBS = {"aller", "venir", "partir", "arriver", "naître", "mourir", "tomber", "rester", "entrer", "sortir",
              "monter", "descendre", "devenir", "revenir", "retourner", "parvenir", "souvenir", "rentrer",
              "repartir", "ressortir", "passer"}
PARTIR_LIKE = {"partir": "parti", "sortir": "sorti", "sentir": "senti", "servir": "servi", "dormir": "dormi",
               "mentir": "menti", "endormir": "endormi", "ressortir": "ressorti", "repartir": "reparti"}
OUVRIR_LIKE = {"ouvrir": "ouvert", "offrir": "offert", "couvrir": "couvert", "souffrir": "souffert",
               "découvrir": "découvert", "recouvrir": "recouvert", "rouvrir": "rouvert"}
UIRE = {"construire", "conduire", "détruire", "produire", "traduire", "cuire", "instruire", "réduire", "séduire"}
UNSUPPORTED = {"cueillir", "fuir", "haïr", "acquérir", "bouillir", "vêtir", "assaillir", "tressaillir", "s'asseoir",
               "asseoir", "plaire", "taire", "battre", "rompre", "vaincre", "résoudre", "valoir", "falloir", "pleuvoir"}
E_GRAVE = {"acheter", "geler", "peler", "modeler", "racheter", "lever", "relever", "soulever", "enlever", "élever",
           "mener", "amener", "emmener", "promener", "ramener", "peser", "semer", "achever", "crever", "congeler",
           "dégeler", "harceler", "marteler", "déceler", "démanteler", "haleter"}
_E_ACUTE = re.compile(r"é(?:[bcdfghjklmnpqrstvwxz]|[bcdfgpt][lr]|gn)$")


def _spec(verb: str) -> dict:
    """Radicaux et terminaisons du verbe, sous forme normalisée."""
    v = verb
    if v in UNSUPPORTED:
        raise UnknownVerb(f"verbe hors couverture : {verb!r}")
    if v in IRREGULAR:
        return dict(IRREGULAR[v])
    if v in _DERIVED:
        base, d = _DERIVED[v], None
        pref = v[: len(v) - len(_DERIVED[v])]
        d = dict(IRREGULAR[base])
        d["pres"] = [pref + f for f in d["pres"]]
        d["impf"], d["fut"] = pref + d["impf"], pref + d["fut"]
        d["ps"] = (pref + d["ps"][0], d["ps"][1])
        d["subj"] = tuple(pref + x for x in d["subj"]) if isinstance(d["subj"], tuple) else [pref + f for f in d["subj"]]
        d["pp"] = pref + d["pp"]
        d["imp"] = [pref + f for f in d["imp"]] if d["imp"] else None
        d["aux"] = "etre" if v in ETRE_VERBS else "avoir"
        return d
    if v.endswith("er"):
        return _spec_er(v)
    if v.endswith("cevoir"):
        r = v[:-6]
        return dict(pres=[r + x for x in ("çois", "çois", "çoit", "cevons", "cevez", "çoivent")], impf=r + "cev", fut=r + "cevr",
                    ps=(r + "ç", "u"), subj=(r + "çoiv", r + "cev"), pp=r + "çu",
                    imp=[r + "çois", r + "cevons", r + "cevez"], aux="avoir")
    if v.endswith("ir"):
        if v in PARTIR_LIKE:
            s1, s2 = v[:-3], v[:-2]
            return dict(pres=[s1 + "s", s1 + "s", s1 + "t", s2 + "ons", s2 + "ez", s2 + "ent"], impf=s2, fut=v, ps=(s2, "i"),
                        subj=(s2, s2), pp=PARTIR_LIKE[v], imp=[s1 + "s", s2 + "ons", s2 + "ez"], aux="etre" if v in ETRE_VERBS else "avoir")
        if v in OUVRIR_LIKE:
            s = v[:-2]
            return dict(pres=[s + x for x in ("e", "es", "e", "ons", "ez", "ent")], impf=s, fut=v, ps=(s, "i"),
                        subj=(s, s), pp=OUVRIR_LIKE[v], imp=[s + "e", s + "ons", s + "ez"], aux="avoir")
        s = v[:-2]  # 2e groupe : fin-ir
        return dict(pres=[s + x for x in ("is", "is", "it", "issons", "issez", "issent")], impf=s + "iss", fut=v, ps=(s, "i"),
                    subj=(s + "iss", s + "iss"), pp=s + "i", imp=[s + "is", s + "issons", s + "issez"], aux="avoir")
    if v.endswith("dre") and not v.endswith(("indre", "oudre", "prendre")):
        s = v[:-2]
        return dict(pres=[s + "s", s + "s", s, s + "ons", s + "ez", s + "ent"], impf=s, fut=v[:-1], ps=(s, "i"),
                    subj=(s, s), pp=s + "u", imp=[s + "s", s + "ons", s + "ez"], aux="etre" if v in ETRE_VERBS else "avoir")
    if v in UIRE:
        s = v[:-2]
        return dict(pres=[s + "s", s + "s", s + "t", s + "sons", s + "sez", s + "sent"], impf=s + "s", fut=v[:-1], ps=(s + "s", "i"),
                    subj=(s + "s", s + "s"), pp="cuit" if v == "cuire" else s + "t", imp=[s + "s", s + "sons", s + "sez"], aux="avoir")
    if v.endswith("aître") and v != "naître":
        s = v[:-5]
        return dict(pres=[s + x for x in ("ais", "ais", "aît", "aissons", "aissez", "aissent")], impf=s + "aiss", fut=s + "aîtr",
                    ps=(s, "u"), subj=(s + "aiss", s + "aiss"), pp=s + "u", imp=[s + "ais", s + "aissons", s + "aissez"], aux="avoir")
    raise UnknownVerb(f"verbe hors couverture : {verb!r} (l'ajouter à IRREGULAR)")


def _spec_er(v: str) -> dict:
    s = v[:-2]
    weak = s                       # radical devant e muet
    if v.endswith(("yer",)) and not v.endswith("eyer"):
        weak = s[:-1] + "i"
    elif v.endswith(("eler", "eter")):
        weak = s[:-2] + "è" + s[-1] if v in E_GRAVE else s + s[-1]
    elif v in E_GRAVE:
        i = s.rfind("e")
        weak = s[:i] + "è" + s[i + 1:]
    elif _E_ACUTE.search(s):
        i = s.rfind("é")
        weak = s[:i] + "è" + s[i + 1:]
    fut_stem = s if _E_ACUTE.search(s) and weak != s and v not in E_GRAVE else weak
    strong_a = s[:-1] + "ç" if v.endswith("cer") else (s + "e" if v.endswith("ger") else s)
    pres = [weak + "e", weak + "es", weak + "e", None, s + "ez", weak + "ent"]
    pres[3] = strong_a + "ons" if v.endswith(("cer", "ger")) else s + "ons"
    return dict(pres=pres, impf=strong_a, fut=fut_stem + "er", ps=(strong_a, "a"), ps3=s + "èrent", subj=(weak, s),
                pp=s + "é", imp=[weak + "e", pres[3], pres[4]], aux="etre" if v in ETRE_VERBS else "avoir")


_PS_END = {"a": ("ai", "as", "a", "âmes", "âtes", "èrent"), "i": ("is", "is", "it", "îmes", "îtes", "irent"),
           "u": ("us", "us", "ut", "ûmes", "ûtes", "urent"), "in": ("ins", "ins", "int", "înmes", "întes", "inrent")}
_ENDS = {"imparfait": ("ais", "ais", "ait", "ions", "iez", "aient"), "futur_simple": ("ai", "as", "a", "ons", "ez", "ont"),
         "conditionnel_present": ("ais", "ais", "ait", "ions", "iez", "aient")}
_SUBJ_END = ("e", "es", "e", "ions", "iez", "ent")
_REFL = ["me", "te", "se", "nous", "vous", "se"]


def _simple(sp: dict, tense: str) -> list[str]:
    """Six formes sans pronom pour un temps simple."""
    if tense == "present":
        return list(sp["pres"])
    if tense == "imparfait":
        return [sp["impf"] + e for e in _ENDS["imparfait"]]
    if tense == "futur_simple":
        return [sp["fut"] + e for e in _ENDS["futur_simple"]]
    if tense == "conditionnel_present":
        return [sp["fut"] + e for e in _ENDS["conditionnel_present"]]
    if tense == "passe_simple":
        st, kind = sp["ps"]
        f = [st + e for e in _PS_END[kind]]
        if kind == "a" and "ps3" in sp:
            f[5] = sp["ps3"]
        return f
    if tense == "subjonctif_present":
        sub = sp["subj"]
        if isinstance(sub, list):
            return list(sub)
        a, b = sub
        return [a + e if i < 3 or i == 5 else b + e for i, e in enumerate(_SUBJ_END)]
    raise ValueError(tense)


def parse(verb: str):
    v = verb.strip().lower()
    refl = False
    if v.startswith("se "):
        v, refl = v[3:], True
    elif v.startswith("s'"):
        v, refl = v[2:], True
    return v, refl


def conjugate(verb: str) -> dict:
    """Retourne {temps: [6 formes avec pronoms]} + 'imperatif_present': [tu, nous, vous] ou None + 'participe_passe'."""
    v, refl = parse(verb)
    sp = _spec(v)
    aux = _spec("être" if refl or sp["aux"] == "etre" else "avoir")
    use_etre = refl or sp["aux"] == "etre"
    pp = sp["pp"]
    suffix = ["(e)", "(e)", "(e)", "(e)s", "(e)(s)", "(e)s"] if use_etre else [""] * 6
    pron = ["je", "tu", "il/elle", "nous", "vous", "ils/elles"]
    out = {}

    def dress(forms, que=False):
        res = []
        for i, f in enumerate(forms):
            core = f
            if refl:
                r = _REFL[i]
                core = r[:-1] + "'" + f if r in ("me", "te", "se") and f[0] in VOWELS else r + " " + f
            if i == 0:
                subj = ("que j'" if que else "j'") if core[0] in VOWELS else ("que je " if que else "je ")
            elif i in (2, 5):
                subj = ("qu'" if que else "") + pron[i] + " "
            else:
                subj = ("que " if que else "") + pron[i] + " "
            res.append(subj + core)
        return res

    for t in ("present", "imparfait", "passe_simple", "futur_simple", "conditionnel_present", "subjonctif_present"):
        out[t] = dress(_simple(sp, t), que=(t == "subjonctif_present"))
    comp = {"passe_compose": "present", "plus_que_parfait": "imparfait", "futur_anterieur": "futur_simple",
            "conditionnel_passe": "conditionnel_present", "subjonctif_passe": "subjonctif_present"}
    for t, base in comp.items():
        forms = [a + " " + pp + suffix[i] for i, a in enumerate(_simple(aux, base))]
        out[t] = dress(forms, que=(t == "subjonctif_passe"))
    imp = sp.get("imp")
    if imp:
        if refl:
            imp = [imp[0] + "-toi", imp[1] + "-nous", imp[2] + "-vous"]
        out["imperatif_present"] = list(imp)
    else:
        out["imperatif_present"] = None
    out["participe_passe"] = pp
    return out
