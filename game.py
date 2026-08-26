"""Playable round: questions, balloons, cannon, scoring, lives."""

import math
import random

import pygame

from balloon import Balloon, spread_positions
from cannon import Cannon
from config import (
    BALLOON_COLORS,
    CORRECT_POINTS,
    GROUND_Y,
    HEIGHT,
    MAX_PROJECTILES,
    PROJECTILE_GRAVITY,
    PROJECTILE_SPEED,
    QUESTIONS_PER_LEVEL,
    START_LIVES,
    WHITE,
    WIDTH,
    WRONG_PENALTY,
)
from gfx import draw_outlined_text, load_font
from math_questions import balloon_count_for_level, generate_options, generate_question
from particles import ParticleSystem


class Floater:
    def __init__(self, text, pos, color, life=1.1):
        self.text = text
        self.x, self.y = pos
        self.color = color
        self.life = life
        self.max_life = life


class AutoPilot:
    """Aims the cannon at the correct balloon and fires."""

    def __init__(self):
        self.think = 0.6
        self.aim_pos = None

    def on_new_round(self, level):
        self.think = 0.4 + min(1.1, 0.1 * level) + random.uniform(0.0, 0.25)
        self.aim_pos = None

    def lead_point(self, balloon, cannon):
        tx, ty = balloon.cx, balloon.cy
        angle = math.atan2(ty - cannon.y, tx - cannon.x)
        for _ in range(4):
            mx = cannon.x + math.cos(angle) * cannon.tip_len
            my = cannon.y + math.sin(angle) * cannon.tip_len
            dist = max(40.0, math.hypot(tx - mx, ty - my))
            t = dist / PROJECTILE_SPEED
            drop = 0.5 * PROJECTILE_GRAVITY * t * t
            tx = balloon.cx + balloon.drift * t
            ty = balloon.cy + balloon.rise * t - drop
            angle = math.atan2(ty - cannon.y, tx - cannon.x)
        return tx, ty

    def target_balloon(self, game):
        if not game.question:
            return None
        for balloon in game.balloons:
            if balloon.alive and balloon.number == game.question.answer:
                return balloon
        return None


class Game:
    def __init__(self, sounds, autoplay=False):
        self.sounds = sounds
        self.autoplay = bool(autoplay)
        self.auto = AutoPilot()
        self.font_big = load_font(52, bold=True)
        self.font_med = load_font(36, bold=True)
        self.reset()

    def reset(self):
        self.score = 0
        self.lives = START_LIVES
        self.level = 1
        self.corrects = 0
        self.cannon = Cannon()
        self.balloons = []
        self.projectiles = []
        self.particles = ParticleSystem()
        self.floaters = []
        self.question = None
        self.lock = 0.0
        self.over = False
        self.over_ready = False
        self.flash = 0.0
        self.flash_color = (255, 255, 255)
        self.shake = 0.0
        self.feedback = ""
        self.feedback_color = WHITE
        self.feedback_time = 0.0
        self.awaiting_next = False
        self.new_round()

    def toggle_autoplay(self):
        self.autoplay = not self.autoplay
        if self.autoplay:
            self.auto.on_new_round(self.level)
        return self.autoplay

    def new_round(self, keep_question=False):
        if not keep_question or self.question is None:
            self.question = generate_question(self.level)
        self.spawn_balloons()
        self.lock = 0.0
        self.auto.on_new_round(self.level)

    def spawn_balloons(self):
        count = balloon_count_for_level(self.level)
        numbers = generate_options(self.question.answer, count)
        spots = spread_positions(count)
        colors = BALLOON_COLORS[:]
        random.shuffle(colors)
        self.balloons = []
        for i, number in enumerate(numbers):
            x, y = spots[i % len(spots)]
            color = colors[i % len(colors)]
            self.balloons.append(Balloon(x, y, number, color=color, level=self.level))

    def try_fire(self):
        if self.lock > 0 or self.over:
            return
        if len(self.projectiles) >= MAX_PROJECTILES:
            return
        result = self.cannon.fire()
        if not result:
            return
        projectile, (mx, my, angle) = result
        self.projectiles.append(projectile)
        self.particles.emit_muzzle(mx, my, angle)
        self.shake = max(self.shake, 5.0)
        self.sounds.play("shot")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_a:
            self.toggle_autoplay()
            return
        if self.autoplay:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.autoplay = False
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.try_fire()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
            self.try_fire()

    def _banner(self, text, color, life=1.0):
        self.feedback = text
        self.feedback_color = color
        self.feedback_time = life

    def _on_correct(self, balloon):
        self.score += CORRECT_POINTS
        self.corrects += 1
        self.particles.emit_pop(balloon.cx, balloon.cy, balloon.color)
        self.particles.emit_stars(balloon.cx, balloon.cy)
        self.floaters.append(Floater("+100", (balloon.cx, balloon.cy - 20), (255, 230, 80)))
        self._banner("CORRECT!  +100", (80, 230, 120), 1.15)
        self.flash = 0.25
        self.flash_color = (120, 255, 150)
        self.sounds.play("correct")
        self.lock = 0.95
        self.awaiting_next = True
        for extra in self.balloons:
            if extra is not balloon and extra.alive:
                extra.alive = False
                self.particles.emit_pop(extra.cx, extra.cy, extra.color, count=10)
        if self.corrects % QUESTIONS_PER_LEVEL == 0:
            self.level += 1
            self.floaters.append(Floater("LEVEL UP!", (WIDTH // 2, HEIGHT // 2 - 40), (255, 210, 70), 1.4))
            self.sounds.play("level")

    def _on_wrong(self, balloon):
        self.score = max(0, self.score - WRONG_PENALTY)
        self.lives -= 1
        self.particles.emit_pop(balloon.cx, balloon.cy, balloon.color)
        self.floaters.append(Floater("-25", (balloon.cx, balloon.cy - 16), (255, 90, 90)))
        self._banner("WRONG!", (255, 80, 90), 0.9)
        self.flash = 0.28
        self.flash_color = (255, 70, 80)
        self.shake = 10.0
        self.sounds.play("wrong")
        if self.lives <= 0:
            self.over = True
            self.lock = 1.1
            self.sounds.play("over")

    def update(self, dt, mouse_pos):
        self.lock = max(0.0, self.lock - dt)
        self.flash = max(0.0, self.flash - dt)
        self.shake = max(0.0, self.shake - dt * 28.0)
        self.feedback_time = max(0.0, self.feedback_time - dt)
        if self.feedback_time <= 0:
            self.feedback = ""

        auto_point = None
        if self.autoplay and not self.over:
            self.auto.think = max(0.0, self.auto.think - dt)
            target = self.auto.target_balloon(self)
            if target and self.auto.think <= 0 and self.lock <= 0:
                auto_point = self.auto.lead_point(target, self.cannon)
                self.auto.aim_pos = auto_point
            else:
                self.auto.aim_pos = None
            self.cannon.update(dt, auto_point=auto_point)
            if (
                auto_point
                and self.lock <= 0
                and not self.projectiles
                and self.cannon.can_fire()
            ):
                error = self.cannon.aim_smooth(auto_point[0], auto_point[1], dt, speed=14.0)
                if error < 0.05:
                    self.try_fire()
        else:
            self.cannon.update(dt, mouse_pos=mouse_pos)
        if self.lock <= 0 and not self.over:
            for balloon in self.balloons:
                balloon.update(dt)

        for projectile in self.projectiles:
            projectile.update(dt)
            if projectile.hit_ground:
                self.particles.emit_dust(projectile.x, GROUND_Y)

        if self.lock <= 0 and not self.over:
            for projectile in self.projectiles:
                if not projectile.alive:
                    continue
                for balloon in self.balloons:
                    if balloon.collide(projectile.x, projectile.y, projectile.radius):
                        projectile.alive = False
                        balloon.pop()
                        self.sounds.play("pop")
                        if balloon.number == self.question.answer:
                            self._on_correct(balloon)
                        else:
                            self._on_wrong(balloon)
                        break

        self.balloons = [b for b in self.balloons if b.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        self.particles.update(dt)

        live_floaters = []
        for floater in self.floaters:
            floater.life -= dt
            floater.y -= 46 * dt
            if floater.life > 0:
                live_floaters.append(floater)
        self.floaters = live_floaters

        if self.over and self.lock <= 0:
            self.over_ready = True
            return

        if not self.over and self.lock <= 0 and self.awaiting_next:
            self.awaiting_next = False
            self.new_round(keep_question=False)
        elif not self.over and self.lock <= 0 and not self.balloons:
            self.new_round(keep_question=True)

    def draw(self, surf):
        ox = int((random.random() - 0.5) * self.shake * 2) if self.shake > 0 else 0
        oy = int((random.random() - 0.5) * self.shake * 2) if self.shake > 0 else 0
        target = surf
        if ox or oy:
            target = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        for balloon in sorted(self.balloons, key=lambda b: b.cy):
            balloon.draw(target)
        if self.autoplay and self.auto.aim_pos:
            tracked = self.auto.target_balloon(self)
            if tracked:
                pygame.draw.circle(
                    target, (255, 220, 70),
                    (int(tracked.cx), int(tracked.cy)),
                    int(tracked.radius + 10), 3,
                )
        self.particles.draw(target)
        for projectile in self.projectiles:
            projectile.draw(target)
        self.cannon.draw(target)

        for floater in self.floaters:
            draw_outlined_text(
                target, self.font_med, floater.text, (floater.x, floater.y),
                floater.color, center=True,
            )
        if self.feedback:
            draw_outlined_text(
                target, self.font_big, self.feedback, (WIDTH // 2, 160),
                self.feedback_color, center=True, width=3,
            )

        if ox or oy:
            surf.blit(target, (ox, oy))

        if self.flash > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            alpha = int(90 * (self.flash / 0.28))
            overlay.fill((*self.flash_color[:3], max(0, min(120, alpha))))
            surf.blit(overlay, (0, 0))

    @property
    def equation(self):
        return self.question.text if self.question else ""
