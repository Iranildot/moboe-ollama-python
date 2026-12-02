import customtkinter as ctk
from utils.cells_grid import CellsGrid
from utils.ctk_scrollable_frame_ext import CTkScrollableFrameExt


class MiddleFrame(CTkScrollableFrameExt):
    def __init__(self, master):
        super().__init__(
            master,
            orientation="both",
            content_anchor="center",
        )

        self.board_grid = CellsGrid(
            self,
            fg_color=("gray81", "gray20"),
        )
        self.board_grid.grid()