"""Charte graphique tirée du logo NEXA KIDS AFRICA (ciel, herbe, bois, lettres colorées).

Les couleurs sont validées par test : texte lisible (contraste WCAG >= 4,5) sur chaque bouton.
"""
PALETTE = {
    "ciel": "#209CE2", "herbe": "#3E7D12", "bois": "#82513A", "jaune": "#FFD21F", "orange": "#F28C1B",
    "rose": "#E85C9E", "violet": "#6A3FA0", "vert": "#267A34", "fond": "#FFF8E7", "texte": "#2B1B12", "blanc": "#FFFFFF",
}
# une couleur par niveau (1ère à 6ème année)
LEVEL_COLORS = {1: "orange", 2: "ciel", 3: "vert", 4: "rose", 5: "violet", 6: "bois"}
SUBJECT_COLORS = {"francais": "ciel", "maths": "orange", "sciences": "vert", "histgeo": "bois", "anglais": "violet", "culture": "rose"}
MIN_TOUCH_DP = 56            # taille minimale d'une cible tactile (enfants) ; recommandation usuelle : 48 dp
ASSETS = {"logo": "assets/logo_256.png", "icon": "assets/icon.png", "presplash": "assets/presplash.png"}


def hex_to_rgba(h: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, alpha)


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(h: str) -> float:
    r, g, b, _ = hex_to_rgba(h)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(h1: str, h2: str) -> float:
    a, b = sorted((luminance(h1), luminance(h2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def best_text(bg_hex: str) -> str:
    """Texte foncé ou blanc, selon le meilleur contraste avec le fond."""
    dark, white = PALETTE["texte"], PALETTE["blanc"]
    return dark if contrast_ratio(bg_hex, dark) >= contrast_ratio(bg_hex, white) else white


def level_style(level: int) -> dict:
    bg = PALETTE[LEVEL_COLORS[level]]
    return {"bg": bg, "fg": best_text(bg)}


def subject_style(key: str) -> dict:
    bg = PALETTE[SUBJECT_COLORS[key]]
    return {"bg": bg, "fg": best_text(bg)}
