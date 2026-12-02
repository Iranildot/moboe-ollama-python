import customtkinter as ctk
from utils.database import Database
from utils.screens_manager import ScreensManager, SLIDE_RIGHT, TRANSITION_SLIDE

class VictoryScreen:
    def __init__(
        self,
        master: ctk.CTkFrame,
        screens_manager: ScreensManager,
        settings_database: Database,
        language_database: Database,
    ):

        self.master = master
        self.screens_manager = screens_manager
        self.language_database = language_database
        self.settings_database = settings_database

        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)

        # Container principal
        self.container = ctk.CTkFrame(self.master, corner_radius=12)
        self.container.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)

        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(1, weight=1)

        # Título (menor e mais discreto)
        self.title_label = ctk.CTkLabel(
            self.container,
            text=self.language_database.get("milestone_label_victory", "Marco Alcançado"),
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="center",
            justify="center"
        )
        self.title_label.grid(row=0, column=0, padx=(14, 0), pady=10, sticky=ctk.W)

        # Botão mais discreto
        self.continue_button = ctk.CTkButton(
            self.container,
            text=self.language_database.get("go_home_button_victory", "Voltar ao Início"),
            corner_radius=8,
            command=self.on_continue
        )
        self.continue_button.grid(row=0, column=1, padx=(0, 10), pady=10, sticky=ctk.E)

        # Fonte controlável do textbox (restaurada das configurações)
        self.base_font_size = 20
        self.min_font_size = 12
        self.max_font_size = 28

        saved_font_size = self.settings_database.get("victory_textbox_font_size", self.base_font_size)
        self.textbox_font = ctk.CTkFont(size=int(saved_font_size))

        # Caixa de texto
        self.conversation_textbox = ctk.CTkTextbox(
            self.container,
            font=self.textbox_font,
            wrap="word",
            height=200
        )
        self.conversation_textbox.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=(0, 10))

        # Estilos de texto
        self.conversation_textbox.tag_config("user_label", spacing1=10, spacing3=4)
        self.conversation_textbox.tag_config("user_msg", lmargin1=16, lmargin2=16, spacing1=2, spacing3=12)

        self.conversation_textbox.tag_config("ai_label", spacing1=10, spacing3=4)
        self.conversation_textbox.tag_config("ai_msg", lmargin1=16, lmargin2=16, spacing1=2, spacing3=12)

        self.conversation_textbox.configure(state=ctk.DISABLED)

        # Atalhos de zoom
        self.conversation_textbox.bind("<Control-plus>", self._increase_font)
        self.conversation_textbox.bind("<Control-minus>", self._decrease_font)
        self.conversation_textbox.bind("<Control-0>", self._reset_font)
        self.conversation_textbox.bind("<Control-KP_Add>", self._increase_font)
        self.conversation_textbox.bind("<Control-KP_Subtract>", self._decrease_font)

    def append_user_message(self, text: str):
        self.conversation_textbox.configure(state=ctk.NORMAL)
        self.conversation_textbox.insert(
            ctk.END,
            f"▎{self.language_database.get('user_textbox_victory', 'Usuário')}\n",
            "user_label"
        )
        self.conversation_textbox.insert(ctk.END, text.strip() + "\n\n", "user_msg")
        self.conversation_textbox.see(ctk.END)
        self.conversation_textbox.configure(state=ctk.DISABLED)

    def append_ai_message(self, text: str):
        self.conversation_textbox.configure(state=ctk.NORMAL)
        self.conversation_textbox.insert(
            ctk.END,
            f"▎{self.language_database.get('ai_textbox_victory', 'Inteligência Artificial')}\n",
            "ai_label"
        )
        self.conversation_textbox.insert(ctk.END, text.strip() + "\n\n", "ai_msg")
        self.conversation_textbox.see(ctk.END)
        self.conversation_textbox.configure(state=ctk.DISABLED)

    def clear_conversation(self):
        self.conversation_textbox.configure(state=ctk.NORMAL)
        self.conversation_textbox.delete("1.0", ctk.END)
        self.conversation_textbox.configure(state=ctk.DISABLED)

    def _increase_font(self, event=None):
        new_size = min(self.textbox_font.cget("size") + 1, self.max_font_size)
        self.textbox_font.configure(size=new_size)
        self.settings_database.set("victory_textbox_font_size", new_size)

    def _decrease_font(self, event=None):
        new_size = max(self.textbox_font.cget("size") - 1, self.min_font_size)
        self.textbox_font.configure(size=new_size)
        self.settings_database.set("victory_textbox_font_size", new_size)

    def _reset_font(self, event=None):
        self.textbox_font.configure(size=self.base_font_size)
        self.settings_database.set("victory_textbox_font_size", self.base_font_size)

    def on_continue(self):
        self.screens_manager.navigate(
            "home",
            transition=TRANSITION_SLIDE,
            direction=SLIDE_RIGHT
        )