"""Game-wide constants and paths."""

import os
import sys

WIDTH = 1280
HEIGHT = 720
FPS = 60
TITLE = "Balloon Math Cannon"

GROUND_Y = 628
CANNON_X = WIDTH // 2
CANNON_Y = HEIGHT - 98

# Gameplay
START_LIVES = 3
CORRECT_POINTS = 100
WRONG_PENALTY = 25
QUESTIONS_PER_LEVEL = 4
SHOT_COOLDOWN = 0.32
PROJECTILE_SPEED = 900.0
PROJECTILE_GRAVITY = 210.0
MAX_PROJECTILES = 6

# Colors
WHITE = (255, 255, 255)
BLACK = (24, 28, 40)
SHADOW = (20, 24, 36)

SKY_TOP = (92, 118, 214)
SKY_MID = (108, 178, 236)
SKY_LOW = (176, 224, 248)

PANEL = (255, 250, 235)
PANEL_EDGE = (92, 58, 32)
WOOD = (166, 108, 52)
WOOD_DARK = (112, 68, 32)

GREEN_BTN = (46, 184, 96)
BLUE_BTN = (52, 140, 232)
ORANGE_BTN = (242, 154, 46)
RED_BTN = (232, 76, 80)
PURPLE_BTN = (132, 92, 230)
PINK_BTN = (236, 92, 160)

BALLOON_COLORS = [
    (232, 68, 86),
    (255, 146, 36),
    (255, 214, 18),
    (48, 196, 118),
    (36, 148, 246),
    (156, 86, 255),
    (255, 110, 178),
    (18, 204, 196),
]


def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


ASSETS_DIR = os.path.join(app_dir(), "assets")
SETTINGS_PATH = os.path.join(ASSETS_DIR, "settings.json")
