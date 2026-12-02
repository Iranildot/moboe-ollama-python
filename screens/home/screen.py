import customtkinter as ctk
from utils.database import Database
from characters.blue_medal import BlueMedal
from characters.blue_square import BlueSquare
from utils.screens_manager import ScreensManager, SLIDE_RIGHT, SLIDE_DOWN, TRANSITION_SLIDE

class HomeScreen:
    def __init__(
        self,
        master:ctk.CTkFrame,
        screens_manager:ScreensManager,
        settings_database:Database,
        language_database:Database
    ):

        self.master = master
        self.screens_manager = screens_manager
        self.language_database = language_database
        self.settings_database = settings_database

        self.master.columnconfigure(0, weight=1)
        self.master.rowconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(self.master, corner_radius=30, height=320, width=240)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.grid(column=0, row=0)
        self.main_frame.grid_propagate(False)

        self.character_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=160, width=120)
        self.character_frame.columnconfigure(0, weight=1)
        self.character_frame.grid(pady=(10, 0))

        self.blue_square = BlueMedal(
            self.main_frame,
            bg_color=("gray81", "gray20"),
            grid_cells=[[self.character_frame]]
        )
        self.blue_square.set_position((0, 0))

        self.grid_size_combobox = ctk.CTkComboBox(
            self.main_frame,
            command=self.on_grid_change,
            values=[
                "▦ 4x4",
                "▦ 5x5",
                "▦ 6x6",
                "▦ 7x7"
            ],
            state="readonly"
        )
        self.grid_size_combobox.grid()
        self.grid_size_combobox.set(
            value=self.settings_database.get(
                "grid_size",
                "▦ 4x4"
            )
        )
        

        ctk.CTkButton(
            self.main_frame,
            text=self.language_database.get(
                "play_button_home",
                "▶︎ Play"
            ),
            command=self.start_game,
        ).grid(pady=13)

        ctk.CTkButton(
            self.main_frame,
            text=self.language_database.get(
                "settings_button_home",
                "⚙︎ Settings"
            ),
            command=lambda: self.screens_manager.navigate(
                "settings",
                transition=TRANSITION_SLIDE,
                direction=SLIDE_RIGHT
            ),
        ).grid()

    def on_grid_change(self, value:str):
        self.settings_database.set(
            "grid_size",
            value
        )

    def start_game(self):
        
        self.screens_manager.navigate(
            "game",
            transition=TRANSITION_SLIDE,
            direction=SLIDE_DOWN
        )