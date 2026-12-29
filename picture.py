"""Draws LED Hearts: a table with cards of light."""
import pygame

from panel import BLACK, RED
from tricks import TrickPanel


class Board(TrickPanel):
    CASE, TRIM = (58, 28, 38), (240, 130, 140)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (90, 34, 48), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (90, 90, 844, 844), border_radius=80)
    board = Board()
    board.pip(big, "H", (512, 500), 270, RED)
