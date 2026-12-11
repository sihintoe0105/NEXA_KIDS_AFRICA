"""Point d'entrée (squelette proposé, non exécuté ici : Kivy absent de l'environnement de rédaction)."""
import os
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from core.config import APP_NAME
from core.theme import PALETTE, hex_to_rgba
from screens.home import HomeScreen, SubjectsScreen
from services.storage import Store


class NexaApp(App):
    title = APP_NAME
    icon = "assets/icon.png"

    def build(self):
        Window.clearcolor = hex_to_rgba(PALETTE["fond"])
        # user_data_dir : dossier privé de l'application (hors ligne, sans permission)
        self.store = Store(os.path.join(self.user_data_dir, "save.json"))
        self.store.load()
        sm = ScreenManager(transition=FadeTransition(duration=0.15))
        sm.add_widget(HomeScreen())
        sm.add_widget(SubjectsScreen())
        return sm


if __name__ == "__main__":
    NexaApp().run()
