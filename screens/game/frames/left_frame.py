from PIL import Image
import customtkinter as ctk
from utils.audio_processor import AudioProcessor
from characters.blue_medal import BlueMedal
from utils.database import Database
from utils.screens_manager import ScreensManager, TRANSITION_SLIDE, SLIDE_UP


class LeftFrame(ctk.CTkFrame):
    def __init__(
        self,
        master,
        screens_manager: ScreensManager,
        settings_database: Database,
        language_database: Database,
    ):
        super().__init__(
            master,
            corner_radius=0,
            fg_color="transparent",
            height=320,
            width=240
        )

        self.screens_manager = screens_manager
        self.settings_database = settings_database
        self.language_database = language_database

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self.audio_service = AudioProcessor()

        self._build()

    def _build(self):
        self.record_controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.record_controls_frame.columnconfigure(0, weight=1)
        self.record_controls_frame.grid(pady=(10, 0), sticky=ctk.EW)

        self.record_button = ctk.CTkButton(
            self.record_controls_frame,
            image=ctk.CTkImage(Image.open("./assets/icons/mic_off.png"), size=(25, 25)),
            text="",
            width=80,
            height=55
        )
        self.record_button.grid(padx=6)

        self.audio_progress_bar = ctk.CTkProgressBar(
            self.record_controls_frame,
            height=4,
            mode="indeterminate",
            width=75,
        )
        self.audio_progress_bar.start()

        goal_frame = ctk.CTkFrame(self, height=40, width=40)
        goal_frame.columnconfigure(0, weight=1)
        goal_frame.grid(pady=(30, 0), sticky=ctk.EW)

        BlueMedal(
            goal_frame,
            bg_color=("grey85", "gray17"),
            frame=goal_frame,
            grid_cells=[[goal_frame]],
            size=40,
        ).set_position((0, 0))

        self.goal_text = ctk.CTkLabel(self)
        self.goal_text.grid()

        ctk.CTkFrame(self, fg_color="transparent", width=0).grid(row=4, sticky=ctk.NS)

        ctk.CTkButton(
            self,
            text=self.language_database.get("exit_button_game", default="Exit"),
            command=lambda: self.screens_manager.navigate(
                "home",
                transition=TRANSITION_SLIDE,
                direction=SLIDE_UP
            ),
            width=100
        ).grid(padx=6, pady=(0, 10))
