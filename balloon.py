"""Floating cartoon balloons drawn procedurally in Pygame."""

import math
import random

import pygame

from config import BALLOON_COLORS, WIDTH
from gfx import load_font

_SURFACE_CACHE = {}
_FONT = None


def _font():
    global _FONT
    if _FONT is None:
        _FONT = load_font(32, bold=True)
    return _FONT


def _balloon_surface(color, number, radius):
    key = (color, number, radius)
    cached = _SURFACE_CACHE.get(key)
    if cached is not None:
        return cached

    w = radius * 2 + 12
    h = int(radius * 2.45) + 10
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    cx, cy = w // 2, int(radius * 1.05)

    # Soft drop shadow
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 50), (8, 10, radius * 2 - 4, int(radius * 2.15)))
    surf.blit(shadow, (0, 0))

    body = pygame.Rect(cx - radius, cy - int(radius * 1.08), radius * 2, int(radius * 2.22))
    pygame.draw.ellipse(surf, color, body)

    dark = tuple(max(0, c - 40) for c in color)
    pygame.draw.ellipse(surf, dark, body, 3)

    # Gloss highlight
    pygame.draw.ellipse(
        surf, (255, 255, 255, 0),
        (cx - radius + 10, cy - radius + 6, int(radius * 0.7), int(radius * 0.55)),
    )
    highlight = pygame.Surface((int(radius * 0.85), int(radius * 0.7)), pygame.SRCALPHA)
    pygame.draw.ellipse(highlight, (255, 255, 255, 120), highlight.get_rect())
    surf.blit(highlight, (cx - radius + 10, cy - radius + 4))

    # Tiny specular dot
    pygame.draw.circle(surf, (255, 255, 255, 180), (cx - radius // 3, cy - radius // 2), max(3, radius // 9))

    # Knot
    knot_y = body.bottom - 2
    pygame.draw.polygon(
        surf, dark,
        [(cx, knot_y - 4), (cx - 8, knot_y + 12), (cx + 8, knot_y + 12)],
    )
    pygame.draw.circle(surf, dark, (cx, knot_y + 12), 5)

    # Number
    label = str(number)
    font = _font() if len(label) < 3 else load_font(24, bold=True)
    outline = font.render(label, True, (40, 20, 30))
    fill = font.render(label, True, (255, 255, 255))
    tr = fill.get_rect(center=(cx, cy - 2))
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        surf.blit(outline, (tr.x + dx, tr.y + dy))
    surf.blit(fill, tr)

    _SURFACE_CACHE[key] = surf
    return surf


class Balloon:
    def __init__(self, x, y, number, color=None, level=1):
        self.x = float(x)
        self.y = float(y)
        self.number = int(number)
        self.color = color or random.choice(BALLOON_COLORS)
        self.radius = random.randint(38, 46)
        self.hit_radius = self.radius * 0.86
        self.alive = True
        self.popping = False
        self.phase = random.uniform(0, math.tau)
        self.bob_speed = random.uniform(1.4, 2.2)
        self.drift = random.choice((-1, 1)) * (22 + level * 7) * random.uniform(0.75, 1.2)
        self.rise = -(8 + level * 2.2) * random.uniform(0.6, 1.1)
        self.time = random.uniform(0, 10)
        self.string_len = random.randint(46, 64)
        self.body = _balloon_surface(self.color, self.number, self.radius)

    @property
    def cx(self):
        return self.x

    @property
    def cy(self):
        return self.y + math.sin(self.time * self.bob_speed + self.phase) * 10

    def pop(self):
        self.alive = False
        self.popping = True

    def update(self, dt):
        if not self.alive:
            return
        self.time += dt
        self.x += self.drift * dt
        self.y += self.rise * dt
        # Gentle bounce off the play area
        if self.x < 70:
            self.x = 70
            self.drift = abs(self.drift)
        elif self.x > WIDTH - 70:
            self.x = WIDTH - 70
            self.drift = -abs(self.drift)
        if self.y < 92:
            self.y = 92
            self.rise = abs(self.rise) * 0.4
        elif self.y > 470:
            self.y = 470
            self.rise = -abs(self.rise)

    def collide(self, px, py, pr):
        if not self.alive:
            return False
        dx = px - self.cx
        dy = py - self.cy
        limit = self.hit_radius + pr
        return dx * dx + dy * dy <= limit * limit

    def draw(self, surf):
        if not self.alive:
            return
        cx, cy = self.cx, self.cy
        knot_x, knot_y = cx, cy + self.radius * 1.12
        points = []
        for i in range(9):
            p = i / 8
            sway = math.sin(self.time * 2.3 + self.phase + p * 3.2) * (9 * p)
            points.append((knot_x + sway, knot_y + 8 + p * self.string_len))
        if len(points) >= 2:
            pygame.draw.lines(surf, (92, 64, 42), False, points, 2)
            pygame.draw.lines(surf, (160, 120, 80), False, [(x + 1, y) for x, y in points], 1)

        img = self.body
        rect = img.get_rect(center=(int(cx), int(cy)))
        surf.blit(img, rect)


def spread_positions(count):
    """Place balloons in one or two rows, clear of the HUD."""
    positions = []
    rows = 1 if count <= 5 else 2
    remaining = count
    for row in range(rows):
        n = remaining if rows == 1 else (count + 1) // 2 if row == 0 else count // 2
        remaining -= n
        margin = 100
        usable = WIDTH - margin * 2
        y = 210 if rows == 1 else (190 if row == 0 else 340)
        for i in range(n):
            x = margin + (i + 0.5) * (usable / n) + random.uniform(-22, 22)
            yy = y + random.uniform(-28, 32)
            positions.append((x, min(430, max(175, yy))))
    random.shuffle(positions)
    return positions
