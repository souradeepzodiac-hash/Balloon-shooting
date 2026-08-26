"""Balloon Math Cannon — standalone Pygame desktop game."""

import os
import sys

# Headless smoke test must set SDL drivers before pygame initialises.
if "--smoke" in sys.argv:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from background import Backdrop
from balloon import Balloon
from config import ASSETS_DIR, BALLOON_COLORS, FPS, HEIGHT, TITLE, WIDTH
from game import Game
from gfx import draw_crosshair, draw_outlined_text, make_window_icon
from sounds import SoundManager, load_settings, save_settings
from ui import UI


class App:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption(TITLE)
        try:
            pygame.display.set_icon(make_window_icon())
        except pygame.error:
            pass

        self.settings = load_settings()
        self.screen = self._make_screen(self.settings.get("fullscreen", False))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"
        self.ui = UI()
        self.ui.sync_settings(self.settings)
        self.sounds = SoundManager(self.settings)
        self.backdrop = Backdrop()
        self.game = None
        self.menu_balloons = self._menu_balloons()
        self.sounds.start_music()

    def _make_screen(self, fullscreen):
        flags = pygame.SCALED | pygame.DOUBLEBUF
        if fullscreen:
            flags |= pygame.FULLSCREEN
        try:
            return pygame.display.set_mode((WIDTH, HEIGHT), flags)
        except pygame.error:
            return pygame.display.set_mode((WIDTH, HEIGHT))

    def _menu_balloons(self):
        plan = [
            (110, 180, 7, 0),
            (200, 320, 12, 1),
            (90, 470, 3, 2),
            (WIDTH - 110, 170, 9, 3),
            (WIDTH - 190, 330, 15, 4),
            (WIDTH - 90, 500, 4, 5),
        ]
        balloons = []
        for x, y, number, idx in plan:
            balloons.append(Balloon(x, y, number, color=BALLOON_COLORS[idx % len(BALLOON_COLORS)], level=1))
        return balloons

    def _start_game(self, autoplay=False):
        self.game = Game(self.sounds, autoplay=autoplay)
        self.state = "play"
        pygame.mouse.set_visible(False)

    def _to_menu(self):
        self.game = None
        self.state = "menu"
        pygame.mouse.set_visible(True)

    def toggle_fullscreen(self):
        self.settings["fullscreen"] = not self.settings.get("fullscreen", False)
        self.screen = self._make_screen(self.settings["fullscreen"])
        self.ui.sync_settings(self.settings)
        save_settings(self.settings)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.key == pygame.K_ESCAPE:
                    if self.state == "play":
                        self.state = "pause"
                        pygame.mouse.set_visible(True)
                    elif self.state == "pause":
                        self.state = "play"
                        pygame.mouse.set_visible(False)
                    elif self.state in ("how", "settings"):
                        self.state = "menu"
                    elif self.state == "menu":
                        self.running = False
                        return

            if self.state == "menu":
                self._menu_events(event)
            elif self.state == "how":
                if self.ui.how_back.handle_event(event):
                    self.sounds.play("click")
                    self.state = "menu"
            elif self.state == "settings":
                self._settings_events(event)
            elif self.state == "play":
                if self.game:
                    self.game.handle_event(event)
            elif self.state == "pause":
                self._pause_events(event)
            elif self.state == "gameover":
                self._over_events(event)

    def _menu_events(self, event):
        play = self.ui.menu_play.handle_event(event)
        auto = self.ui.menu_auto.handle_event(event)
        how = self.ui.menu_how.handle_event(event)
        settings = self.ui.menu_settings.handle_event(event)
        quit_clicked = self.ui.menu_quit.handle_event(event)
        if play:
            self.sounds.play("click")
            self._start_game(autoplay=False)
        elif auto:
            self.sounds.play("click")
            self._start_game(autoplay=True)
        elif how:
            self.sounds.play("click")
            self.state = "how"
        elif settings:
            self.sounds.play("click")
            self.ui.sync_settings(self.settings)
            self.state = "settings"
        elif quit_clicked:
            self.sounds.play("click")
            self.running = False

    def _settings_events(self, event):
        changed = False
        if self.ui.set_sfx.handle_event(event):
            self.settings["sfx"] = self.ui.set_sfx.value
            changed = True
        if self.ui.set_music.handle_event(event):
            self.settings["music"] = self.ui.set_music.value
            changed = True
        if changed:
            self.sounds.settings = self.settings
            self.sounds.apply_volume()
            save_settings(self.settings)
        if self.ui.set_full.handle_event(event):
            self.sounds.play("click")
            self.toggle_fullscreen()
        if self.ui.set_back.handle_event(event):
            self.sounds.play("click")
            save_settings(self.settings)
            self.state = "menu"

    def _pause_events(self, event):
        resume = self.ui.pause_resume.handle_event(event)
        auto = self.ui.pause_auto.handle_event(event)
        restart = self.ui.pause_restart.handle_event(event)
        menu = self.ui.pause_menu.handle_event(event)
        if resume:
            self.sounds.play("click")
            self.state = "play"
            pygame.mouse.set_visible(False)
        elif auto:
            self.sounds.play("click")
            if self.game:
                self.game.toggle_autoplay()
        elif restart:
            self.sounds.play("click")
            keep_auto = bool(self.game and self.game.autoplay)
            self._start_game(autoplay=keep_auto)
        elif menu:
            self.sounds.play("click")
            self._to_menu()

    def _over_events(self, event):
        restart = self.ui.over_restart.handle_event(event)
        menu = self.ui.over_menu.handle_event(event)
        if restart:
            self.sounds.play("click")
            keep_auto = bool(self.game and self.game.autoplay)
            self._start_game(autoplay=keep_auto)
        elif menu:
            self.sounds.play("click")
            self._to_menu()

    def update(self, dt):
        self.backdrop.update(dt)
        if self.state == "menu":
            for balloon in self.menu_balloons:
                balloon.update(dt)
        if self.state == "play" and self.game:
            self.game.update(dt, pygame.mouse.get_pos())
            if self.game.over_ready:
                self.state = "gameover"
                pygame.mouse.set_visible(True)

    def draw(self):
        self.backdrop.draw(self.screen)
        if self.state == "menu":
            for balloon in self.menu_balloons:
                balloon.draw(self.screen)
            self.ui.draw_main_menu(self.screen)
        elif self.state == "how":
            self.ui.draw_how(self.screen)
        elif self.state == "settings":
            self.ui.draw_settings(self.screen)
        elif self.state in ("play", "pause", "gameover") and self.game:
            self.game.draw(self.screen)
            self.ui.draw_hud(
                self.screen, self.game.level, self.game.score, self.game.lives,
                self.game.equation, autoplay=self.game.autoplay,
            )
            if self.state == "play":
                if self.game.autoplay and self.game.auto.aim_pos:
                    ax, ay = self.game.auto.aim_pos
                    draw_crosshair(self.screen, (int(ax), int(ay)))
                elif not self.game.autoplay:
                    draw_crosshair(self.screen, pygame.mouse.get_pos())
                if self.game.autoplay:
                    draw_outlined_text(
                        self.screen, self.ui.small,
                        "AUTO PLAY  •  Press A or click to take control",
                        (WIDTH // 2, HEIGHT - 28), (255, 255, 255),
                        outline=(40, 20, 70), center=True,
                    )
            elif self.state == "pause":
                self.ui.draw_pause(self.screen, autoplay=self.game.autoplay)
            elif self.state == "gameover":
                self.ui.draw_game_over(self.screen, self.game.score, self.game.level)
        pygame.display.flip()

    def run(self, smoke=False):
        frames = 0
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
            frames += 1
            if smoke:
                os.makedirs(ASSETS_DIR, exist_ok=True)
                if frames == 1:
                    pygame.image.save(self.screen, os.path.join(ASSETS_DIR, "preview_menu.png"))
                    self._start_game()
                    if self.game and self.game.balloons:
                        target = self.game.balloons[len(self.game.balloons) // 2]
                        self.game.cannon.aim_at(target.cx, target.cy)
                        self.game.cannon._got_mouse = True
                elif frames == 2:
                    pygame.image.save(self.screen, os.path.join(ASSETS_DIR, "preview_game.png"))
                    self.state = "pause"
                    pygame.mouse.set_visible(True)
                elif frames == 3:
                    pygame.image.save(self.screen, os.path.join(ASSETS_DIR, "preview_pause.png"))
                    self.state = "how"
                elif frames == 4:
                    pygame.image.save(self.screen, os.path.join(ASSETS_DIR, "preview_how.png"))
                    self.ui.sync_settings(self.settings)
                    self.state = "settings"
                elif frames == 5:
                    pygame.image.save(self.screen, os.path.join(ASSETS_DIR, "preview_settings.png"))
                    break
        save_settings(self.settings)
        pygame.quit()


def main():
    smoke = "--smoke" in sys.argv
    app = App()
    app.run(smoke=smoke)


if __name__ == "__main__":
    main()
