"""Cached cartoon landscape plus drifting clouds."""

import math
import random

import pygame

from config import GROUND_Y, HEIGHT, SKY_LOW, SKY_MID, SKY_TOP, WIDTH
from gfx import lerp_color


def _sky():
    surf = pygame.Surface((WIDTH, HEIGHT))
    split = int(HEIGHT * 0.55)
    for y in range(split):
        t = y / max(1, split - 1)
        pygame.draw.line(surf, lerp_color(SKY_TOP, SKY_MID, t), (0, y), (WIDTH, y))
    for y in range(split, HEIGHT):
        t = (y - split) / max(1, HEIGHT - split - 1)
        pygame.draw.line(surf, lerp_color(SKY_MID, SKY_LOW, t), (0, y), (WIDTH, y))
    # Soft sun
    sun = pygame.Surface((220, 220), pygame.SRCALPHA)
    pygame.draw.circle(sun, (255, 240, 150, 50), (110, 110), 100)
    pygame.draw.circle(sun, (255, 236, 130, 90), (110, 110), 70)
    pygame.draw.circle(sun, (255, 244, 170, 220), (110, 110), 42)
    surf.blit(sun, (WIDTH - 250, 18))
    return surf


def _hill(surf, peak_y, color, bumps):
    points = [(0, HEIGHT)]
    for x, amp in bumps:
        points.append((x, peak_y + amp))
    points.append((WIDTH, HEIGHT))
    pygame.draw.polygon(surf, color, points)


def _tree(surf, x, y, scale, canopy, trunk=(120, 78, 42)):
    th = int(58 * scale)
    tw = int(16 * scale)
    pygame.draw.rect(surf, trunk, (x - tw // 2, y - th, tw, th), border_radius=4)
    pygame.draw.rect(surf, (90, 56, 28), (x - tw // 2, y - th, tw, th), 2, border_radius=4)
    r = int(34 * scale)
    layers = [
        (0, -th - int(18 * scale), r + 6),
        (-int(22 * scale), -th + 4, r),
        (int(22 * scale), -th + 6, r),
        (0, -th - int(40 * scale), int(r * 0.85)),
    ]
    dark = tuple(max(0, c - 28) for c in canopy)
    light = tuple(min(255, c + 36) for c in canopy)
    for dx, dy, rad in layers:
        pygame.draw.circle(surf, dark, (x + dx + 3, y + dy + 4), rad)
        pygame.draw.circle(surf, canopy, (x + dx, y + dy), rad)
        pygame.draw.circle(surf, light, (x + dx - rad // 3, y + dy - rad // 3), max(6, rad // 3))


def _bush(surf, x, y, scale, color):
    dark = tuple(max(0, c - 30) for c in color)
    for dx, dy, r in ((-18, 6, 20), (0, 0, 26), (20, 8, 18), (8, 10, 16)):
        pygame.draw.circle(surf, dark, (int(x + dx * scale + 2), int(y + dy * scale + 3)), int(r * scale))
        pygame.draw.circle(surf, color, (int(x + dx * scale), int(y + dy * scale)), int(r * scale))


def _foreground():
    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    _hill(surf, 470, (58, 150, 78), [
        (0, 40), (160, -10), (340, 30), (540, -25), (780, 20), (1000, -15), (WIDTH, 35)
    ])
    _hill(surf, 520, (76, 176, 86), [
        (0, 20), (120, 8), (280, -18), (460, 16), (700, -22), (940, 10), (WIDTH, 18)
    ])
    _hill(surf, 560, (98, 196, 96), [
        (0, 8), (200, -6), (420, 12), (680, -10), (900, 6), (WIDTH, 4)
    ])

    tree_plan = [
        (70, 560, 1.25, (46, 150, 72)),
        (150, 575, 0.95, (40, 140, 68)),
        (240, 568, 1.1, (52, 158, 78)),
        (WIDTH - 80, 558, 1.3, (44, 148, 70)),
        (WIDTH - 170, 572, 1.0, (38, 136, 64)),
        (WIDTH - 255, 566, 1.15, (50, 156, 76)),
        (40, 600, 0.7, (60, 168, 84)),
        (WIDTH - 40, 598, 0.75, (58, 164, 82)),
    ]
    for x, y, sc, col in tree_plan:
        _tree(surf, x, y, sc, col)

    for x, y, sc in ((210, 610, 1.1), (300, 618, 0.9), (980, 612, 1.0), (1080, 618, 1.15), (1180, 622, 0.85)):
        _bush(surf, x, y, sc, (62, 168, 80))

    # Grass strip
    pygame.draw.rect(surf, (92, 188, 92), (0, GROUND_Y - 18, WIDTH, HEIGHT - (GROUND_Y - 18)))
    pygame.draw.rect(surf, (70, 158, 72), (0, GROUND_Y - 18, WIDTH, 10))
    pygame.draw.rect(surf, (126, 92, 48), (0, GROUND_Y + 36, WIDTH, HEIGHT - (GROUND_Y + 36)))
    pygame.draw.rect(surf, (150, 110, 60), (0, GROUND_Y + 36, WIDTH, 8))

    rng = random.Random(7)
    for _ in range(90):
        gx = rng.randint(0, WIDTH)
        gy = rng.randint(GROUND_Y - 16, GROUND_Y + 20)
        h = rng.randint(6, 14)
        pygame.draw.line(surf, (70, 150, 70), (gx, gy + h), (gx + rng.randint(-3, 3), gy), 2)

    # Center dirt pad for the cannon
    pygame.draw.ellipse(surf, (168, 124, 70), (WIDTH // 2 - 110, GROUND_Y + 6, 220, 36))
    pygame.draw.ellipse(surf, (140, 100, 55), (WIDTH // 2 - 110, GROUND_Y + 6, 220, 36), 3)
    return surf


class Cloud:
    def __init__(self):
        self.reset(spawn_anywhere=True)

    def reset(self, spawn_anywhere=False):
        self.x = float(random.randint(-40, WIDTH + 40)) if spawn_anywhere else -120.0
        self.y = random.randint(30, 210)
        self.speed = random.uniform(8.0, 22.0)
        self.scale = random.uniform(0.7, 1.35)
        self.alpha = random.randint(160, 220)

    def update(self, dt):
        self.x += self.speed * dt
        if self.x > WIDTH + 160:
            self.x = -180
            self.y = random.randint(30, 210)

    def draw(self, surf):
        puff = pygame.Surface((int(180 * self.scale), int(80 * self.scale)), pygame.SRCALPHA)
        col = (255, 255, 255, self.alpha)
        pygame.draw.ellipse(puff, col, (0, 20, 90, 50))
        pygame.draw.ellipse(puff, col, (40, 0, 100, 60))
        pygame.draw.ellipse(puff, col, (90, 18, 85, 48))
        surf.blit(puff, (self.x, self.y))


class Backdrop:
    def __init__(self):
        self.sky = _sky()
        self.fg = _foreground()
        self.clouds = [Cloud() for _ in range(6)]

    def update(self, dt):
        for cloud in self.clouds:
            cloud.update(dt)

    def draw(self, surf):
        surf.blit(self.sky, (0, 0))
        for cloud in self.clouds:
            cloud.draw(surf)
        surf.blit(self.fg, (0, 0))
