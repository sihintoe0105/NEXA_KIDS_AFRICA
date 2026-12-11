"""Fabrique de quiz à choix multiples à partir de paires (question, réponse)."""
import random


def mcq_from_pairs(pairs: list[tuple[str, str]], template: str, n: int = 10, seed: int | None = None, n_choices: int = 4) -> list[dict]:
    """`template` contient {q}. Les leurres sont pris parmi les autres réponses (jamais la bonne)."""
    r = random.Random(seed)
    answers = sorted({a for _, a in pairs})
    if len(answers) < n_choices:
        raise ValueError("pas assez de réponses distinctes pour fabriquer des leurres")
    chosen = r.sample(pairs, min(n, len(pairs)))
    out = []
    for i, (q, a) in enumerate(chosen):
        wrong = r.sample([x for x in answers if x != a], n_choices - 1)
        choices = wrong + [a]
        r.shuffle(choices)
        out.append({"id": f"qz{i + 1}", "type": "qcm", "text": template.format(q=q), "choices": choices,
                    "answer": choices.index(a), "correction": f"{q} → {a}."})
    return out


def shuffle_question(q: dict, seed: int | None = None) -> dict:
    """Mélange les choix d'une question QCM (la bonne réponse suit) : évite que la réponse soit toujours en première place."""
    if q.get("type") != "qcm":
        return dict(q)
    r = random.Random(seed)
    order = list(range(len(q["choices"])))
    r.shuffle(order)
    out = dict(q)
    out["choices"] = [q["choices"][i] for i in order]
    out["answer"] = order.index(q["answer"])
    return out
