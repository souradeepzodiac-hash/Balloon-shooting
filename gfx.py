"""Small drawing helpers used across the game."""

import math
import pygame


def clamp(value, lo, hi):
    return lo if value < lo else hi if value > hi else value


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    t = clamp(t, 0.0, 1.0)
    return (
        int(lerp(c1[0], c2[0], t)),
        int(lerp(c1[1], c2[1], t)),
        int(lerp(c1[2], c2[2], t)),
    )


def load_font(size, bold=False):
    names = ("Comic Sans MS", "Segoe UI", "Arial Rounded MT Bold", "Arial", "Calibri")
    for name in names:
        path = pygame.font.match_font(name, bold=bold)
        if path:
            font = pygame.font.Font(path, size)
            font.bold = bold
            return font
        try:
            font = pygame.font.SysFont(name, size, bold=bold)
            if font:
                return font
        except pygame.error:
            continue
    return pygame.font.Font(None, size)


def draw_text(surf, font, text, pos, color, center=False, topright=False):
    img = font.render(str(text), True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    elif topright:
        rect.topright = pos
    else:
        rect.topleft = pos
    surf.blit(img, rect)
    return rect


def draw_outlined_text(surf, font, text, pos, color, outline=(24, 28, 40),
                       center=False, topright=False, width=2):
    img = font.render(str(text), True, color)
    ol = font.render(str(text), True, outline)
    rect = img.get_rect()
    if center:
        rect.center = pos
    elif topright:
        rect.topright = pos
    else:
        rect.topleft = pos
    for dx, dy in ((-width, 0), (width, 0), (0, -width), (0, width),
                   (-width, -width), (width, width), (-width, width), (width, -width)):
        surf.blit(ol, (rect.x + dx, rect.y + dy))
    surf.blit(img, rect)
    return rect


def draw_shadow_rect(surf, rect, color, radius=16, shadow=6, shadow_color=(0, 0, 0, 70)):
    rect = pygame.Rect(rect)
    shade = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shade, shadow_color, shade.get_rect(), border_radius=radius)
    surf.blit(shade, (rect.x, rect.y + shadow))
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    return rect


def draw_panel(surf, rect, fill=(255, 250, 235), edge=(92, 58, 32), radius=18, width=4):
    rect = pygame.Rect(rect)
    draw_shadow_rect(surf, rect, fill, radius=radius, shadow=8)
    pygame.draw.rect(surf, edge, rect, width=width, border_radius=radius)
    inner = rect.inflate(-14, -14)
    pygame.draw.rect(surf, (255, 236, 190), inner, width=2, border_radius=max(6, radius - 8))
    return rect


def draw_heart(surf, cx, cy, size, color, outline=(80, 18, 28)):
    """Cartoon heart made from two circles and a triangle."""
    r = size * 0.32
    left = (cx - size * 0.22, cy - size * 0.12)
    right = (cx + size * 0.22, cy - size * 0.12)
    pygame.draw.circle(surf, color, (int(left[0]), int(left[1])), int(r))
    pygame.draw.circle(surf, color, (int(right[0]), int(right[1])), int(r))
    points = [
        (cx - size * 0.48, cy - size * 0.02),
        (cx + size * 0.48, cy - size * 0.02),
        (cx, cy + size * 0.52),
    ]
    pygame.draw.polygon(surf, color, points)
    pygame.draw.circle(surf, outline, (int(left[0]), int(left[1])), int(r), 2)
    pygame.draw.circle(surf, outline, (int(right[0]), int(right[1])), int(r), 2)
    pygame.draw.polygon(surf, outline, points, 2)
    shine = pygame.Surface((int(size), int(size)), pygame.SRCALPHA)
    pygame.draw.circle(shine, (255, 255, 255, 90), (int(size * 0.32), int(size * 0.28)), int(size * 0.12))
    surf.blit(shine, (cx - size * 0.5, cy - size * 0.5))


def vertical_gradient(size, top_color, bottom_color):
    width, height = size
    surf = pygame.Surface((width, height))
    for y in range(height):
        t = y / max(1, height - 1)
        pygame.draw.line(surf, lerp_color(top_color, bottom_color, t), (0, y), (width, y))
    return surf


def make_window_icon():
    surf = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (232, 68, 86), (8, 4, 48, 46))
    pygame.draw.ellipse(surf, (255, 170, 180), (16, 10, 16, 14))
    pygame.draw.polygon(surf, (180, 40, 60), [(32, 48), (26, 56), (38, 56)])
    pygame.draw.line(surf, (90, 70, 50), (32, 56), (32, 62), 2)
    return surf


def draw_crosshair(surf, pos, color=(255, 255, 255)):
    x, y = pos
    pygame.draw.circle(surf, color, (x, y), 16, 2)
    pygame.draw.circle(surf, (255, 220, 80), (x, y), 4)
    pygame.draw.line(surf, color, (x - 22, y), (x - 8, y), 2)
    pygame.draw.line(surf, color, (x + 8, y), (x + 22, y), 2)
    pygame.draw.line(surf, color, (x, y - 22), (x, y - 8), 2)
    pygame.draw.line(surf, color, (x, y + 8), (x, y + 22), 2)
