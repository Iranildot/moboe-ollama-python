import customtkinter as ctk
from utils.database import Database
from utils.screens_manager import ScreensManager, SLIDE_LEFT, TRANSITION_SLIDE

class SettingsScreen:
    def __init__(self,
        master: ctk.CTkFrame,
        screens_manager: ScreensManager,
        settings_database:Database,
        language_database:Database,
    ):

        self.master = master
        self.screens_manager = screens_manager
        self.settings_database = settings_database
        self.language_database = language_database

        self.master.columnconfigure(0, weight=1)
        self.master.rowconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(self.master, corner_radius=30)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(0, weight=1)
        self.main_frame.grid(column=0, row=0)
        # self.main_frame.grid_propagate(False)

        self.container_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=450, width=500)
        self.container_frame.columnconfigure(0, weight=1)
        self.container_frame.rowconfigure(1, weight=1)
        self.container_frame.grid(padx=40, pady=40, sticky=ctk.NSEW)

        # 🧭 Title
        ctk.CTkLabel(
            self.container_frame,
            text=self.language_database.get("settings_label_settings", "Settings"),
            font=ctk.CTkFont(size=18, weight="bold")
        ).grid(pady=(0, 15))

        self.scrollable_frame = ctk.CTkScrollableFrame(
            self.container_frame,
            fg_color="transparent",
            width=210,
        )
        self.scrollable_frame.columnconfigure(0, weight=1)
        self.scrollable_frame.grid()

        # 🌗 Theme
        ctk.CTkLabel(
            self.scrollable_frame,
            text=self.language_database.get(
                "theme_label_settings", "🌗 Theme"
            )
        ).grid(sticky="w")
        self.theme_selector = ctk.CTkSegmentedButton(
            self.scrollable_frame,
            values=[
                self.language_database.get("dark_segmented_button_settings", "☽ Dark"),
                self.language_database.get("light_segmented_button_settings", "☀ Light"),
                self.language_database.get("system_segmented_button_settings", "💻 System"),
            ],
            command=self.change_theme
        )

        aux = ""
        match self.settings_database.get("theme", "💻"):
            case "☽":
                aux = self.language_database.get("dark_segmented_button_settings", "☽ Dark")
            case "☀":
                aux = self.language_database.get("light_segmented_button_settings", "☀ Light")
            case "💻":
                aux = self.language_database.get("system_segmented_button_settings", "💻 System")

        self.theme_selector.set(aux)
        self.theme_selector.grid(pady=(0, 10), sticky="ew")

        # 🔍 Interface Scale
        ctk.CTkLabel(
            self.scrollable_frame,
            text=self.language_database.get(
                "scale_label_settings", "🔍 Interface Scale"
            )
        ).grid(sticky="w")

        self.interface_scale_combobox = ctk.CTkComboBox(
            self.scrollable_frame,
            values=["1.00", "1.10", "1.20", "1.30", "1.40", "1.50", "1.60", "1.70", "1.80", "1.90", "2.00"],
            command=self.change_interface_scale
        )
        self.interface_scale_combobox.set(
            self.settings_database.get(
                "scale", "1.4"
            )
        )
        self.interface_scale_combobox.grid(pady=(0, 10), sticky="ew")

        ctk.CTkLabel(
            self.scrollable_frame,
            text=self.language_database.get("app_language_label_settings", "💬 App Language"
            )
        ).grid(sticky="w")
        
        self.app_language_combobox = ctk.CTkComboBox(
            self.scrollable_frame,
            values=["pt_BR", "en_US"],
            command=self.change_app_language
        )
        self.app_language_combobox.set(
            self.settings_database.get(
                "app_language", "pt_BR"
            )
        )
        self.app_language_combobox.grid(pady=(0, 10), sticky="ew")

        # 🗣️ Speech-to-Text Language
        ctk.CTkLabel(
            self.scrollable_frame,
            text=self.language_database.get(
                "game_language_label_settings", "💬 Game Language"
            )
        ).grid(sticky="w")
        self.game_language_combobox = ctk.CTkComboBox(
            self.scrollable_frame,
            values=["pt", "en"],
            command=self.change_game_language
        )
        self.game_language_combobox.set(
            self.settings_database.get(
                "game_language", "pt"
            )
        )
        self.game_language_combobox.grid(pady=(0, 20), sticky="ew")

        ctk.CTkButton(
            self.container_frame,
            text=self.language_database.get(
                "close_button_settings", "✖️ Close"
            ),
            command=lambda: self.screens_manager.navigate(
                "home",
                transition=TRANSITION_SLIDE,
                direction=SLIDE_LEFT
            ),
        ).grid(sticky="ew")

    # =====================
    # METHODS
    # =====================

    def change_theme(self, selected_value: str):
        
        aux = "system"
        if selected_value.startswith("☽"):
            aux = "dark"
        elif selected_value.startswith("☀"):
            aux = "light"

        ctk.set_appearance_mode(aux)
        self.settings_database.set("theme", selected_value[0])

    def change_interface_scale(self, scale_value: str):

        scale_value_float = float(scale_value)

        ctk.set_widget_scaling(scale_value_float)
        self.settings_database.set("scale", scale_value_float)

    def change_app_language(self, language_code: str):

        self.settings_database.set("app_language", language_code)

    def change_game_language(self, language_code: str):

        self.settings_database.set("game_language", language_code)
