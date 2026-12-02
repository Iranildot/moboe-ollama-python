import json
import random
from PIL import Image
import customtkinter as ctk
from utils.database import Database
from .frames.left_frame import LeftFrame
from .frames.right_frame import RightFrame
from characters.blue_medal import BlueMedal
from .frames.middle_frame import MiddleFrame
from characters.blue_square import BlueSquare
from utils.command_parser import CommandParser
from utils.screens_manager import ScreensManager
from utils.screens_manager import TRANSITION_SLIDE, SLIDE_UP


class GameScreen:
    def __init__(self, root_frame: ctk.CTkFrame, screens_manager: ScreensManager, settings_database: Database, language_database: Database):
        self.root_frame = root_frame
        self.screens_manager = screens_manager
        self.settings_database = settings_database
        self.language_database = language_database

        self.medals: list[BlueMedal] = None
        self.medals_position: set[tuple[int, int]] = None
        self.total_medals = 0
        self.collected_medals = 0
        self.main_character: BlueSquare = None

        self.root_frame.columnconfigure(1, weight=1)
        self.root_frame.rowconfigure(0, weight=1)

        self.left_frame = LeftFrame(
            self.root_frame,
            screens_manager,
            settings_database,
            language_database,
        )
        self.left_frame.grid(column=0, row=0, sticky="ns")
        self.left_frame.record_button.configure(command=self.toggle_audio_recording)
        self.command_parser = CommandParser()

        self.middle_frame = MiddleFrame(self.root_frame)
        self.middle_frame.grid(column=1, row=0, padx=6, pady=6, sticky="nsew")

        self.right_frame = RightFrame(self.root_frame)
        self.right_frame.grid(column=2, row=0, padx=(0, 6), pady=6, sticky="nsew")

        self.board_grid = self.middle_frame.board_grid
        self.record_button = self.left_frame.record_button
        self.goal_text = self.left_frame.goal_text

    def initialize_game(self, loading_bar: ctk.CTkProgressBar):

        # 🔹 Limpa conversa da tela de vitória a cada novo jogo
        victory = self.root_frame.winfo_toplevel().victory_screen
        victory.clear_conversation()

        loading_bar.place(anchor=ctk.SW, relx=0, rely=1, relwidth=1)

        self.record_button.configure(
            text=self.settings_database.get("game_language", "pt")
        )

        grid_size = 4
        match self.settings_database.get("grid_size", "▦ 4x4"):
            case "▦ 5x5":
                grid_size = 5
            case "▦ 6x6":
                grid_size = 6
            case "▦ 7x7":
                grid_size = 7

        self.board_grid.load_cells(
            array=grid_size,
            cells_fg_color=("grey70", "gray25"),
            progress_bar=loading_bar,
            cells_spacing=15,
            cells_size=120
        )

        loading_bar.place_forget()
        self.spawn_characters(grid_size=grid_size)

    def spawn_characters(self, grid_size: int):
        active_characters = []
        self.collected_medals = 0

        positions = self.generate_unique_positions(
            total_positions=round((grid_size * grid_size) * 0.3),
            grid_size=grid_size,
        )

        for position in positions:
            if not active_characters:
                active_characters.append(
                    BlueSquare(
                        self.middle_frame,
                        bg_color=("grey70", "gray25"),
                        grid_cells=self.board_grid.get_cells_grid(),
                    )
                )
                active_characters[-1].set_position(position)
            else:
                active_characters.append(
                    BlueMedal(
                        self.middle_frame,
                        bg_color=("grey70", "gray25"),
                        grid_cells=self.board_grid.get_cells_grid(),
                        size=80,
                    )
                )
                active_characters[-1].set_position(position)

        self.main_character = active_characters.pop(0)
        self.total_medals = len(active_characters)
        self.medals = active_characters

        self.medals_position = positions.difference({(self.main_character.position[0], self.main_character.position[1])})
        self.goal_text.configure(text=f"{self.collected_medals} / {self.total_medals}")

    def generate_unique_positions(self, total_positions: int, grid_size: int) -> set[tuple[int, int]]:
        max_positions = grid_size * grid_size
        if total_positions > max_positions:
            raise ValueError(
                f"total_positions ({total_positions}) cannot be greater than the total number of possible positions ({max_positions})"
            )

        unique_positions = set()
        while len(unique_positions) < total_positions:
            unique_positions.add((random.randrange(grid_size), random.randrange(grid_size)))

        return unique_positions

    def toggle_audio_recording(self):

        def on_complete(transcription: str, error):
            self.parse_audio(transcription=transcription)

            victory = self.root_frame.winfo_toplevel().victory_screen
            victory.append_user_message(transcription)

        if not self.left_frame.audio_service.is_recording():
            self.record_button.configure(
                fg_color="#E61236",
                hover_color="#BD0826",
                image=ctk.CTkImage(Image.open("./assets/icons/mic_on.png"), size=(25, 25)),
            )
            self.left_frame.audio_service.start()
        else:
            self.left_frame.audio_progress_bar.grid(padx=6)
            self.left_frame.audio_service.stop()
            self.left_frame.record_button.configure(state=ctk.DISABLED)

            self.record_button.configure(
                fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                hover_color=ctk.ThemeManager.theme["CTkButton"]["hover_color"],
                image=ctk.CTkImage(Image.open("./assets/icons/mic_off.png"), size=(25, 25))
            )

            self.left_frame.audio_service.transcribe_async(
                language=self.settings_database.get("game_language", "pt"),
                on_complete=on_complete
            )

    def parse_audio(self, transcription: str):

        def on_complete(response: list[dict[str, int]], error):           

            self.left_frame.audio_progress_bar.grid_forget()
            self.left_frame.record_button.configure(state=ctk.NORMAL)
            self.execute_movements(movements=response)

        self.command_parser.parse_async(transcription, on_complete=on_complete)

    def execute_movements(self, movements: list[dict[str, int]]) -> None:

        victory = self.root_frame.winfo_toplevel().victory_screen

        if not movements:
            victory.append_ai_message("None")
            return

        movement_sequence = self._prepare_movement_sequence(movements)
        victory.append_ai_message(f'"{movement_sequence}"')
        self._display_movement_indicators(movement_sequence)

    def _prepare_movement_sequence(self, movements: list[dict[str, int]]) -> str:
        sequence = ""
        for movement_dict in movements:
            for direction, count in movement_dict.items():
                sequence += direction * count
        return sequence

    def _display_movement_indicators(self, movement_sequence: str) -> None:
        movement_icons: list[ctk.CTkLabel] = []

        def render_icons():
            for i, direction in enumerate(movement_sequence):
                icon_name = self._get_arrow_icon_name(direction)
                icon_label = self._create_movement_icon(icon_name)
                row = i * 2
                icon_label.grid(row=row, column=0, padx=10, pady=(10, 0))
                movement_icons.append(icon_label)
                self.root_frame.winfo_toplevel().update_idletasks()

            self.root_frame.winfo_toplevel().after(
                600,
                lambda: self._execute_movement_sequence(movement_sequence, movement_icons)
            )

        self.root_frame.winfo_toplevel().after(600, render_icons)

    def _get_arrow_icon_name(self, direction: str) -> str:
        direction_map = {"L": "arrow_left", "R": "arrow_right", "U": "arrow_upward", "D": "arrow_downward"}
        if direction not in direction_map:
            raise ValueError(f"Invalid direction: {direction}")
        return direction_map[direction]

    def _create_movement_icon(self, icon_name: str) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            self.right_frame,
            corner_radius=20,
            fg_color=("gray75", "gray25"),
            height=80,
            width=80,
            image=ctk.CTkImage(
                light_image=Image.open(f"./assets/icons/{icon_name}_light.png"),
                dark_image=Image.open(f"./assets/icons/{icon_name}_dark.png"),
                size=(35, 35)
            ),
            text="",
        )

    def _execute_movement_sequence(self, movement_sequence: str, movement_icons: list[ctk.CTkLabel]) -> None:

        def step_through_movements(remaining_sequence: str, icon_index: int = 0) -> None:
            if not remaining_sequence or icon_index >= len(movement_icons):
                return

            direction = remaining_sequence[0]
            icon_label = movement_icons[icon_index]

            grid_info = icon_label.grid_info()
            row = int(grid_info["row"])
            column = int(grid_info["column"])

            progress_bar = ctk.CTkProgressBar(self.right_frame, width=icon_label.cget("width"), height=6, border_width=0, corner_radius=3)
            progress_bar.set(0)
            progress_bar.grid(row=row + 1, column=column, pady=(2, 12))

            def on_progress_complete():
                self._move_character(direction)
                icon_label.destroy()
                progress_bar.destroy()
                self.root_frame.winfo_toplevel().after(300, lambda: step_through_movements(remaining_sequence[1:], icon_index + 1))

            self._animate_progress_bar(progress_bar, duration=500, on_complete=on_progress_complete)

        step_through_movements(movement_sequence)

    def _move_character(self, direction: str) -> None:
        movement_vectors = {"L": (-1, 0), "R": (1, 0), "U": (0, -1), "D": (0, 1)}
        if direction in movement_vectors:
            self.main_character.move(movement_vectors[direction])
            self._check_medal_collision()

    def _animate_progress_bar(self, progress_bar: ctk.CTkProgressBar, duration: int = 1000, on_complete=None) -> None:
        steps = 20
        step_duration = duration // steps

        def progress_step(current_step: int) -> None:
            if current_step > steps:
                progress_bar.set(1.0)
                if on_complete:
                    on_complete()
                return

            progress_bar.set(current_step / steps)
            self.root_frame.winfo_toplevel().after(step_duration, lambda: progress_step(current_step + 1))

        progress_step(0)

    def _check_medal_collision(self) -> None:
        character_position = self.main_character.position
        collected_medal = next((m for m in self.medals if m.position == character_position), None)
        if collected_medal:
            self._collect_medal(collected_medal)

    def _collect_medal(self, medal: BlueMedal) -> None:
        """
        Handles medal collection: destroys the medal and updates the score.
        Ensures complete cleanup of all visual elements including animations and wrapper.
        """
        # Remove medal from medals list
        self.medals.remove(medal)
        
        # Update medals position set
        self.medals_position.discard(medal.position)
        
        # Complete cleanup of medal widget (including Character wrapper)
        try:
            # Stop any active animation
            medal.stop_animation()
            
            # Clear animation references
            medal._active_animation_name = None
            medal._active_image = None
            
            # Remove wrapper from layout (Character uses _wrapper)
            if hasattr(medal, '_wrapper') and medal._wrapper:
                medal._wrapper.place_forget()
                medal._wrapper.grid_forget()
                
                # Destroy all children of the wrapper
                for child in medal._wrapper.winfo_children():
                    child.destroy()
                
                # Destroy the wrapper itself
                medal._wrapper.destroy()
            
            # Destroy the label widget itself (Character inherits CTkLabel)
            medal.destroy()
            
        except Exception as e:
            print(f"[WARNING] Erro ao destruir medalha: {e}")
        
        # Force visual update to prevent artifacts
        self.middle_frame.update_idletasks()
        self.root_frame.update_idletasks()
        
        # Update collected medals counter
        self.collected_medals += 1
        
        # Update the goal display
        self.goal_text.configure(text=f"{self.collected_medals} / {self.total_medals}")
        
        # Check if all medals have been collected
        if self.collected_medals == self.total_medals:
            self._on_all_medals_collected()

    def _on_all_medals_collected(self) -> None:
        self._force_visual_cleanup()
        self.screens_manager.navigate("victory", transition=TRANSITION_SLIDE, direction=SLIDE_UP)

    def _force_visual_cleanup(self) -> None:
        self.middle_frame.update()
        self.root_frame.update()
        self.root_frame.winfo_toplevel().update_idletasks()