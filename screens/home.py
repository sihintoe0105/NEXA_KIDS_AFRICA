"""Écran d'accueil : logo, choix du niveau (6 gros boutons colorés), accès aux matières.
Squelette proposé pour Kivy (non exécuté dans l'environnement de rédaction : Kivy absent)."""
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from core.config import SUBJECTS
from core.theme import PALETTE, MIN_TOUCH_DP, ASSETS, hex_to_rgba, level_style, subject_style

ORDINAL = {1: "1ère année", 2: "2ème année", 3: "3ème année", 4: "4ème année", 5: "5ème année", 6: "6ème année"}


def big_button(text: str, style: dict, on_release):
    b = Button(text=text, font_size="22sp", bold=True, size_hint_y=None, height=dp(MIN_TOUCH_DP * 1.4),
               background_normal="", background_color=hex_to_rgba(style["bg"]), color=hex_to_rgba(style["fg"]))
    b.bind(on_release=on_release)
    return b


class HomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="home", **kw)
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        root.add_widget(Image(source=ASSETS["logo"], size_hint_y=0.42, fit_mode="contain"))
        root.add_widget(Label(text="Choisis ton niveau", font_size="24sp", bold=True, size_hint_y=None,
                              height=dp(40), color=hex_to_rgba(PALETTE["texte"])))
        grid = GridLayout(cols=2, spacing=dp(12))
        for lvl in range(1, 7):
            grid.add_widget(big_button(ORDINAL[lvl], level_style(lvl), lambda _b, n=lvl: self.open_level(n)))
        root.add_widget(grid)
        self.add_widget(root)

    def open_level(self, level: int):
        self.manager.get_screen("subjects").show(level)
        self.manager.current = "subjects"


class SubjectsScreen(Screen):
    def __init__(self, **kw):
        super().__init__(name="subjects", **kw)
        self.root_box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        self.add_widget(self.root_box)

    def show(self, level: int):
        self.root_box.clear_widgets()
        self.root_box.add_widget(Label(text=f"{ORDINAL[level]} — choisis une matière", font_size="22sp", bold=True,
                                       size_hint_y=None, height=dp(48), color=hex_to_rgba(PALETTE["texte"])))
        for key, label in SUBJECTS.items():
            self.root_box.add_widget(big_button(label, subject_style(key), lambda _b: None))
        back = big_button("← Retour", {"bg": PALETTE["bois"], "fg": PALETTE["blanc"]},
                          lambda _b: setattr(self.manager, "current", "home"))
        self.root_box.add_widget(back)
