import customtkinter as ctk
from screens.home.screen import HomeScreen
from screens.game.screen import GameScreen
from screens.victory.screen import VictoryScreen
from screens.settings.screen import SettingsScreen
from utils.screens_manager import ScreensManager

from utils.database import Database

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.settings_database = Database("./storage/data/settings.json")
        self.language_database = Database(f"./locales/{self.settings_database.get('app_language', 'en_US')}.json")

        self.geometry("1000x600")

        aux = "system"
        match self.settings_database.get("theme", "system"):
            case "☽":
                aux = "dark"
            case "☀":
                aux = "light"

        ctk.set_appearance_mode(aux)

        ctk.set_widget_scaling(
            self.settings_database.get(
                "scale", 1.4,
            )
        )

        self.screens_manager = ScreensManager(self)
        self.screens_manager.set_screens(
            "home",
            "game",
            "victory",
            "settings",
            initial="home"
        )

        self.home_screen = HomeScreen(
            self.screens_manager.home,
            screens_manager=self.screens_manager,
            settings_database=self.settings_database,
            language_database=self.language_database
        )
        self.game_screen = GameScreen(
            self.screens_manager.game,
            screens_manager=self.screens_manager,
            settings_database=self.settings_database,
            language_database=self.language_database
        )
        self.victory_screen = VictoryScreen(
            self.screens_manager.victory,
            screens_manager=self.screens_manager,
            settings_database=self.settings_database,
            language_database=self.language_database,
        )
        self.settings_screen = SettingsScreen(
            self.screens_manager.settings,
            screens_manager=self.screens_manager,
            settings_database=self.settings_database,
            language_database=self.language_database,
        )

        self.screens_manager.on_navigate(self.on_navigate)

        self.loading_bar = ctk.CTkProgressBar(self, height=4)

    def on_navigate(self, name:str):

        if name == "game":
            self.game_screen.initialize_game(
                loading_bar=self.loading_bar
            )


if __name__ == "__main__":
    App().mainloop()