"""Menus, buttons, HUD, pause and game-over screens."""

import pygame

from config import (
    BLUE_BTN,
    GREEN_BTN,
    HEIGHT,
    ORANGE_BTN,
    PANEL,
    PURPLE_BTN,
    RED_BTN,
    WHITE,
    WIDTH,
)
from gfx import draw_heart, draw_outlined_text, draw_panel, draw_shadow_rect, draw_text, load_font


class Button:
    def __init__(self, rect, text, color, text_color=WHITE):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover = False
        self.pressed = False
        self.enabled = True

    def handle_event(self, event):
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was = self.pressed and self.rect.collidepoint(event.pos)
            self.pressed = False
            return was
        return False

    def draw(self, surf, font):
        rect = self.rect.copy()
        if self.pressed:
            rect.y += 3
        color = self.color
        if self.hover and not self.pressed:
            color = tuple(min(255, c + 28) for c in self.color)
        if not self.enabled:
            color = tuple(int(c * 0.55 + 80) for c in self.color)
        draw_shadow_rect(surf, rect, color, radius=18, shadow=6 if not self.pressed else 2)
        pygame.draw.rect(surf, (255, 255, 255), rect, 3, border_radius=18)
        inner = rect.inflate(-10, -10)
        pygame.draw.rect(surf, (255, 255, 255, 0), inner, 1, border_radius=14)
        # Top gloss
        gloss = pygame.Surface((rect.width - 16, max(8, rect.height // 3)), pygame.SRCALPHA)
        gloss.fill((255, 255, 255, 40))
        surf.blit(gloss, (rect.x + 8, rect.y + 6))
        draw_outlined_text(surf, font, self.text, rect.center, self.text_color, center=True, width=2)


class Slider:
    def __init__(self, rect, value=0.8):
        self.rect = pygame.Rect(rect)
        self.value = max(0.0, min(1.0, value))
        self.dragging = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.inflate(8, 16).collidepoint(event.pos):
                self.dragging = True
                self._set_from_mouse(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                return True
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_mouse(event.pos[0])
            return True
        return False

    def _set_from_mouse(self, mx):
        t = (mx - self.rect.x) / max(1, self.rect.width)
        self.value = max(0.0, min(1.0, t))

    def draw(self, surf, font, label):
        draw_text(surf, font, label, (self.rect.x, self.rect.y - 36), (80, 50, 30))
        pygame.draw.rect(surf, (210, 190, 150), self.rect, border_radius=10)
        fill = pygame.Rect(self.rect.x, self.rect.y, int(self.rect.width * self.value), self.rect.height)
        pygame.draw.rect(surf, (72, 168, 230), fill, border_radius=10)
        pygame.draw.rect(surf, (92, 58, 32), self.rect, 3, border_radius=10)
        knob_x = self.rect.x + int(self.rect.width * self.value)
        pygame.draw.circle(surf, WHITE, (knob_x, self.rect.centery), 14)
        pygame.draw.circle(surf, (92, 58, 32), (knob_x, self.rect.centery), 14, 3)


class UI:
    def __init__(self):
        self.title = load_font(64, bold=True)
        self.big = load_font(48, bold=True)
        self.med = load_font(32, bold=True)
        self.body = load_font(24, bold=True)
        self.small = load_font(20, bold=True)
        self.hud = load_font(28, bold=True)
        self.eq = load_font(46, bold=True)
        self.eq_small = load_font(32, bold=True)
        self._build_menu()
        self._build_pause()
        self._build_gameover()
        self._build_how()
        self._build_settings()

    def _center_col(self, y0, n, w=320, h=64, gap=18):
        x = WIDTH // 2 - w // 2
        return [pygame.Rect(x, y0 + i * (h + gap), w, h) for i in range(n)]

    def _build_menu(self):
        r = self._center_col(228, 5, w=320, h=56, gap=12)
        self.menu_play = Button(r[0], "PLAY", GREEN_BTN)
        self.menu_auto = Button(r[1], "AUTO PLAY", PURPLE_BTN)
        self.menu_how = Button(r[2], "HOW TO PLAY", BLUE_BTN)
        self.menu_settings = Button(r[3], "SETTINGS", ORANGE_BTN)
        self.menu_quit = Button(r[4], "QUIT", RED_BTN)
        self.menu_buttons = [
            self.menu_play, self.menu_auto, self.menu_how, self.menu_settings, self.menu_quit,
        ]

    def _build_pause(self):
        r = self._center_col(230, 4, w=300, h=56, gap=14)
        self.pause_resume = Button(r[0], "RESUME", GREEN_BTN)
        self.pause_auto = Button(r[1], "AUTO PLAY: OFF", PURPLE_BTN)
        self.pause_restart = Button(r[2], "RESTART", ORANGE_BTN)
        self.pause_menu = Button(r[3], "MAIN MENU", BLUE_BTN)
        self.pause_buttons = [
            self.pause_resume, self.pause_auto, self.pause_restart, self.pause_menu,
        ]

    def _build_gameover(self):
        r = self._center_col(400, 2, w=300)
        self.over_restart = Button(r[0], "PLAY AGAIN", GREEN_BTN)
        self.over_menu = Button(r[1], "MAIN MENU", BLUE_BTN)
        self.over_buttons = [self.over_restart, self.over_menu]

    def _build_how(self):
        self.how_back = Button(pygame.Rect(WIDTH // 2 - 140, 610, 280, 56), "BACK", BLUE_BTN)

    def _build_settings(self):
        self.set_sfx = Slider(pygame.Rect(WIDTH // 2 - 200, 280, 400, 22), 0.85)
        self.set_music = Slider(pygame.Rect(WIDTH // 2 - 200, 380, 400, 22), 0.35)
        self.set_full = Button(pygame.Rect(WIDTH // 2 - 160, 460, 320, 56), "FULLSCREEN: OFF", PURPLE_BTN)
        self.set_back = Button(pygame.Rect(WIDTH // 2 - 140, 610, 280, 56), "BACK", BLUE_BTN)

    def sync_settings(self, settings):
        self.set_sfx.value = settings.get("sfx", 0.85)
        self.set_music.value = settings.get("music", 0.35)
        on = settings.get("fullscreen", False)
        self.set_full.text = "FULLSCREEN: ON" if on else "FULLSCREEN: OFF"

    def draw_hud(self, surf, level, score, lives, equation, autoplay=False):
        # Level
        badge = pygame.Rect(24, 16, 190, 58)
        draw_shadow_rect(surf, badge, (52, 140, 232), radius=16, shadow=5)
        pygame.draw.rect(surf, WHITE, badge, 3, border_radius=16)
        draw_outlined_text(surf, self.hud, f"LEVEL: {level}", badge.center, WHITE, center=True)

        # Equation plaque — wider, smaller type for long mixed problems
        eq_rect = pygame.Rect(WIDTH // 2 - 310, 12, 620, 70)
        draw_panel(surf, eq_rect, fill=(255, 244, 210), radius=18)
        eq_font = self.eq_small if len(str(equation)) > 16 else self.eq
        draw_outlined_text(
            surf, eq_font, equation, eq_rect.center,
            (70, 36, 16), outline=(255, 255, 255), center=True, width=2,
        )
        if autoplay:
            auto = pygame.Rect(24, 86, 190, 40)
            draw_shadow_rect(surf, auto, (132, 92, 230), radius=12, shadow=3)
            pygame.draw.rect(surf, WHITE, auto, 2, border_radius=12)
            draw_outlined_text(surf, self.small, "AUTO PLAY", auto.center, WHITE, center=True)

        # Score
        score_rect = pygame.Rect(WIDTH - 214, 16, 190, 58)
        draw_shadow_rect(surf, score_rect, (242, 154, 46), radius=16, shadow=5)
        pygame.draw.rect(surf, WHITE, score_rect, 3, border_radius=16)
        draw_outlined_text(surf, self.hud, f"SCORE: {score}", score_rect.center, WHITE, center=True)

        # Lives, tucked under the score badge so balloons stay clear
        for i in range(3):
            hx = WIDTH - 168 + i * 38
            hy = 98
            if i < lives:
                draw_heart(surf, hx, hy, 26, (232, 64, 86))
            else:
                draw_heart(surf, hx, hy, 26, (90, 70, 80))

    def draw_main_menu(self, surf):
        banner = pygame.Rect(WIDTH // 2 - 420, 70, 840, 150)
        draw_panel(surf, banner, fill=(255, 248, 220), radius=24)
        draw_outlined_text(
            surf, self.title, "BALLOON MATH CANNON", (WIDTH // 2, 118),
            (255, 90, 110), outline=(80, 30, 40), center=True, width=3,
        )
        draw_outlined_text(
            surf, self.body, "Aim, shoot, and solve!", (WIDTH // 2, 178),
            (80, 50, 30), outline=(255, 255, 255), center=True, width=2,
        )
        for btn in self.menu_buttons:
            btn.draw(surf, self.med)
        draw_outlined_text(
            surf, self.small, "Mouse to aim  •  Click to shoot  •  A for auto play  •  ESC to pause",
            (WIDTH // 2, HEIGHT - 28), WHITE, outline=(30, 40, 70), center=True,
        )

    def draw_how(self, surf):
        panel = pygame.Rect(180, 70, 920, 520)
        draw_panel(surf, panel, radius=24)
        draw_outlined_text(
            surf, self.big, "HOW TO PLAY", (WIDTH // 2, 110),
            (52, 120, 210), outline=(255, 255, 255), center=True,
        )
        lines = [
            "Move the mouse to aim. Left click (or Space) fires a cannonball.",
            "Solve the equation and shoot the balloon with the missing number.",
            "Correct: +100 and a new question.  Wrong: −25 and lose a heart.",
            "Levels 1–2 are simple + and −. From level 3 the math gets harder:",
            "two-step sums, brackets, × and ÷, then squares and mixed problems.",
            "AUTO PLAY lets the cannon solve and shoot by itself.",
            "Press A any time to turn auto play on or off, or click to take over.",
            "You have 3 hearts. Press ESC to pause.",
        ]
        y = 168
        for line in lines:
            draw_text(surf, self.body, line, (WIDTH // 2, y), (70, 44, 28), center=True)
            y += 42
        self.how_back.draw(surf, self.med)

    def draw_settings(self, surf):
        panel = pygame.Rect(240, 80, 800, 520)
        draw_panel(surf, panel, radius=24)
        draw_outlined_text(
            surf, self.big, "SETTINGS", (WIDTH // 2, 130),
            (210, 120, 40), outline=(255, 255, 255), center=True,
        )
        self.set_sfx.draw(surf, self.body, "Sound Effects")
        self.set_music.draw(surf, self.body, "Music")
        self.set_full.draw(surf, self.med)
        self.set_back.draw(surf, self.med)

    def draw_pause(self, surf, autoplay=False):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((20, 24, 40, 150))
        surf.blit(dim, (0, 0))
        panel = pygame.Rect(WIDTH // 2 - 240, 110, 480, 500)
        draw_panel(surf, panel, radius=24)
        draw_outlined_text(
            surf, self.big, "PAUSED", (WIDTH // 2, 168),
            (70, 40, 20), outline=(255, 255, 255), center=True,
        )
        self.pause_auto.text = "AUTO PLAY: ON" if autoplay else "AUTO PLAY: OFF"
        for btn in self.pause_buttons:
            btn.draw(surf, self.med)

    def draw_game_over(self, surf, score, level):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((20, 24, 40, 160))
        surf.blit(dim, (0, 0))
        panel = pygame.Rect(WIDTH // 2 - 280, 120, 560, 500)
        draw_panel(surf, panel, radius=24)
        draw_outlined_text(
            surf, self.title, "GAME OVER", (WIDTH // 2, 190),
            (232, 70, 80), outline=(80, 20, 30), center=True, width=3,
        )
        draw_text(surf, self.med, f"Final Score: {score}", (WIDTH // 2, 280), (70, 44, 28), center=True)
        draw_text(surf, self.body, f"Level reached: {level}", (WIDTH // 2, 330), (90, 60, 40), center=True)
        for btn in self.over_buttons:
            btn.draw(surf, self.med)
