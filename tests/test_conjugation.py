import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from services.conjugation import conjugate, UnknownVerb, TENSES

# (verbe, temps, indice de personne, forme attendue)
CASES = [
 ("chanter", "present", 3, "nous chantons"), ("chanter", "imparfait", 0, "je chantais"),
 ("chanter", "passe_simple", 5, "ils/elles chantèrent"), ("chanter", "futur_simple", 0, "je chanterai"),
 ("chanter", "conditionnel_present", 4, "vous chanteriez"), ("chanter", "subjonctif_present", 3, "que nous chantions"),
 ("chanter", "passe_compose", 0, "j'ai chanté"), ("chanter", "plus_que_parfait", 3, "nous avions chanté"),
 ("chanter", "futur_anterieur", 2, "il/elle aura chanté"), ("chanter", "conditionnel_passe", 0, "j'aurais chanté"),
 ("chanter", "subjonctif_passe", 0, "que j'aie chanté"),
 ("manger", "present", 3, "nous mangeons"), ("manger", "imparfait", 0, "je mangeais"),
 ("manger", "passe_simple", 3, "nous mangeâmes"), ("manger", "passe_simple", 5, "ils/elles mangèrent"),
 ("manger", "subjonctif_present", 3, "que nous mangions"), ("manger", "futur_simple", 0, "je mangerai"),
 ("commencer", "present", 3, "nous commençons"), ("commencer", "imparfait", 2, "il/elle commençait"),
 ("commencer", "passe_simple", 5, "ils/elles commencèrent"), ("commencer", "futur_simple", 0, "je commencerai"),
 ("payer", "present", 0, "je paie"), ("payer", "present", 3, "nous payons"), ("payer", "futur_simple", 0, "je paierai"),
 ("payer", "subjonctif_present", 3, "que nous payions"), ("nettoyer", "present", 5, "ils/elles nettoient"),
 ("appeler", "present", 0, "j'appelle"), ("appeler", "present", 3, "nous appelons"), ("appeler", "futur_simple", 0, "j'appellerai"),
 ("jeter", "present", 2, "il/elle jette"), ("acheter", "present", 0, "j'achète"), ("acheter", "futur_simple", 0, "j'achèterai"),
 ("geler", "present", 5, "ils/elles gèlent"), ("lever", "present", 0, "je lève"), ("lever", "futur_simple", 0, "je lèverai"),
 ("céder", "present", 0, "je cède"), ("céder", "present", 3, "nous cédons"), ("céder", "futur_simple", 0, "je céderai"),
 ("espérer", "subjonctif_present", 0, "que j'espère"), ("étudier", "subjonctif_present", 3, "que nous étudiions"),
 ("finir", "present", 3, "nous finissons"), ("finir", "present", 2, "il/elle finit"), ("finir", "passe_simple", 5, "ils/elles finirent"),
 ("finir", "futur_simple", 0, "je finirai"), ("finir", "subjonctif_present", 3, "que nous finissions"),
 ("finir", "imparfait", 4, "vous finissiez"), ("finir", "passe_compose", 0, "j'ai fini"),
 ("être", "present", 0, "je suis"), ("être", "imparfait", 0, "j'étais"), ("être", "passe_simple", 0, "je fus"),
 ("être", "passe_simple", 3, "nous fûmes"), ("être", "futur_simple", 0, "je serai"), ("être", "subjonctif_present", 2, "qu'il/elle soit"),
 ("être", "passe_compose", 0, "j'ai été"),
 ("avoir", "present", 0, "j'ai"), ("avoir", "present", 5, "ils/elles ont"), ("avoir", "passe_simple", 2, "il/elle eut"),
 ("avoir", "futur_simple", 0, "j'aurai"), ("avoir", "subjonctif_present", 3, "que nous ayons"),
 ("aller", "present", 0, "je vais"), ("aller", "futur_simple", 0, "j'irai"), ("aller", "subjonctif_present", 0, "que j'aille"),
 ("aller", "subjonctif_present", 3, "que nous allions"), ("aller", "passe_simple", 0, "j'allai"), ("aller", "passe_simple", 5, "ils/elles allèrent"),
 ("aller", "passe_compose", 0, "je suis allé(e)"), ("aller", "passe_compose", 5, "ils/elles sont allé(e)s"),
 ("faire", "present", 4, "vous faites"), ("faire", "present", 5, "ils/elles font"), ("faire", "futur_simple", 0, "je ferai"),
 ("faire", "passe_simple", 0, "je fis"), ("faire", "subjonctif_present", 0, "que je fasse"), ("faire", "imparfait", 3, "nous faisions"),
 ("dire", "present", 4, "vous dites"), ("dire", "passe_simple", 0, "je dis"), ("dire", "futur_simple", 0, "je dirai"),
 ("pouvoir", "present", 0, "je peux"), ("pouvoir", "futur_simple", 0, "je pourrai"), ("pouvoir", "subjonctif_present", 0, "que je puisse"),
 ("vouloir", "present", 5, "ils/elles veulent"), ("vouloir", "futur_simple", 0, "je voudrai"), ("vouloir", "subjonctif_present", 0, "que je veuille"),
 ("vouloir", "subjonctif_present", 3, "que nous voulions"), ("vouloir", "passe_simple", 0, "je voulus"),
 ("savoir", "present", 0, "je sais"), ("savoir", "subjonctif_present", 0, "que je sache"), ("savoir", "futur_simple", 0, "je saurai"),
 ("devoir", "present", 5, "ils/elles doivent"), ("devoir", "subjonctif_present", 3, "que nous devions"), ("devoir", "passe_compose", 0, "j'ai dû"),
 ("venir", "present", 5, "ils/elles viennent"), ("venir", "passe_simple", 0, "je vins"), ("venir", "passe_simple", 3, "nous vînmes"),
 ("venir", "passe_simple", 5, "ils/elles vinrent"), ("venir", "futur_simple", 0, "je viendrai"), ("venir", "passe_compose", 0, "je suis venu(e)"),
 ("devenir", "present", 5, "ils/elles deviennent"), ("devenir", "passe_simple", 0, "je devins"), ("devenir", "futur_simple", 0, "je deviendrai"),
 ("devenir", "passe_compose", 0, "je suis devenu(e)"), ("tenir", "present", 0, "je tiens"), ("retenir", "passe_compose", 0, "j'ai retenu"),
 ("voir", "present", 3, "nous voyons"), ("voir", "futur_simple", 0, "je verrai"), ("voir", "subjonctif_present", 3, "que nous voyions"),
 ("voir", "passe_simple", 0, "je vis"), ("prendre", "present", 5, "ils/elles prennent"), ("prendre", "subjonctif_present", 3, "que nous prenions"),
 ("apprendre", "present", 0, "j'apprends"), ("apprendre", "passe_simple", 0, "j'appris"), ("apprendre", "futur_simple", 0, "j'apprendrai"),
 ("comprendre", "passe_compose", 0, "j'ai compris"), ("mettre", "present", 2, "il/elle met"), ("mettre", "passe_simple", 0, "je mis"),
 ("promettre", "present", 3, "nous promettons"), ("permettre", "passe_compose", 0, "j'ai permis"),
 ("partir", "present", 0, "je pars"), ("partir", "present", 3, "nous partons"), ("partir", "passe_compose", 0, "je suis parti(e)"),
 ("partir", "passe_simple", 0, "je partis"), ("sortir", "present", 2, "il/elle sort"), ("dormir", "present", 0, "je dors"),
 ("dormir", "passe_compose", 0, "j'ai dormi"), ("sentir", "present", 0, "je sens"),
 ("ouvrir", "present", 0, "j'ouvre"), ("ouvrir", "futur_simple", 0, "j'ouvrirai"), ("ouvrir", "passe_compose", 0, "j'ai ouvert"),
 ("offrir", "present", 5, "ils/elles offrent"),
 ("attendre", "present", 0, "j'attends"), ("attendre", "present", 2, "il/elle attend"), ("attendre", "passe_simple", 0, "j'attendis"),
 ("attendre", "futur_simple", 0, "j'attendrai"), ("vendre", "passe_compose", 0, "j'ai vendu"), ("répondre", "present", 3, "nous répondons"),
 ("lire", "present", 3, "nous lisons"), ("lire", "passe_simple", 0, "je lus"), ("lire", "passe_compose", 0, "j'ai lu"),
 ("écrire", "present", 3, "nous écrivons"), ("écrire", "passe_simple", 0, "j'écrivis"), ("écrire", "passe_compose", 0, "j'ai écrit"),
 ("vivre", "passe_simple", 0, "je vécus"), ("vivre", "passe_compose", 0, "j'ai vécu"),
 ("boire", "present", 3, "nous buvons"), ("boire", "present", 5, "ils/elles boivent"), ("boire", "subjonctif_present", 3, "que nous buvions"),
 ("boire", "passe_simple", 0, "je bus"), ("croire", "present", 3, "nous croyons"), ("croire", "passe_simple", 0, "je crus"),
 ("recevoir", "present", 0, "je reçois"), ("recevoir", "present", 3, "nous recevons"), ("recevoir", "present", 5, "ils/elles reçoivent"),
 ("recevoir", "passe_simple", 0, "je reçus"), ("recevoir", "futur_simple", 0, "je recevrai"), ("recevoir", "subjonctif_present", 3, "que nous recevions"),
 ("apercevoir", "passe_compose", 0, "j'ai aperçu"),
 ("courir", "present", 0, "je cours"), ("courir", "futur_simple", 0, "je courrai"), ("courir", "passe_compose", 0, "j'ai couru"),
 ("rire", "imparfait", 3, "nous riions"), ("rire", "present", 4, "vous riez"), ("rire", "subjonctif_present", 3, "que nous riions"),
 ("mourir", "present", 0, "je meurs"), ("mourir", "present", 5, "ils/elles meurent"), ("mourir", "passe_compose", 0, "je suis mort(e)"),
 ("naître", "present", 2, "il/elle naît"), ("naître", "passe_compose", 0, "je suis né(e)"), ("naître", "passe_simple", 0, "je naquis"),
 ("connaître", "present", 2, "il/elle connaît"), ("connaître", "present", 3, "nous connaissons"), ("connaître", "passe_simple", 0, "je connus"),
 ("connaître", "futur_simple", 0, "je connaîtrai"), ("paraître", "present", 0, "je parais"), ("reconnaître", "passe_compose", 0, "j'ai reconnu"),
 ("construire", "present", 3, "nous construisons"), ("construire", "present", 2, "il/elle construit"), ("construire", "passe_simple", 0, "je construisis"),
 ("construire", "passe_compose", 0, "j'ai construit"), ("conduire", "futur_simple", 0, "je conduirai"),
 ("suivre", "present", 0, "je suis"), ("suivre", "passe_simple", 0, "je suivis"), ("envoyer", "futur_simple", 0, "j'enverrai"),
 ("envoyer", "present", 3, "nous envoyons"),
 ("se laver", "present", 0, "je me lave"), ("se laver", "present", 3, "nous nous lavons"), ("se laver", "passe_compose", 1, "tu t'es lavé(e)"),
 ("s'habiller", "present", 0, "je m'habille"), ("s'habiller", "present", 2, "il/elle s'habille"),
]


@pytest.mark.parametrize("verb,tense,i,expected", CASES)
def test_forms(verb, tense, i, expected):
    assert conjugate(verb)[tense][i] == expected


def test_imperatives():
    assert conjugate("chanter")["imperatif_present"] == ["chante", "chantons", "chantez"]
    assert conjugate("finir")["imperatif_present"] == ["finis", "finissons", "finissez"]
    assert conjugate("être")["imperatif_present"] == ["sois", "soyons", "soyez"]
    assert conjugate("aller")["imperatif_present"] == ["va", "allons", "allez"]
    assert conjugate("se laver")["imperatif_present"] == ["lave-toi", "lavons-nous", "lavez-vous"]
    assert conjugate("pouvoir")["imperatif_present"] is None


def test_all_tenses_present():
    c = conjugate("finir")
    for t in TENSES:
        assert t in c


def test_unknown_verb_not_invented():
    with pytest.raises(UnknownVerb):
        conjugate("cueillir")
    with pytest.raises(UnknownVerb):
        conjugate("blabla")
