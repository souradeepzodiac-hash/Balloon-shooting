"""Mouse-aimed cartoon cannon with recoil."""

import math

import pygame

from config import CANNON_X, CANNON_Y, PROJECTILE_SPEED, SHOT_COOLDOWN
from projectile import Projectile


def _make_barrel(length=168, height=54):
    surf = pygame.Surface((length, height), pygame.SRCALPHA)
    pygame.draw.rect(surf, (42, 44, 56), (0, 10, length - 10, height - 20), border_radius=12)
    pygame.draw.rect(surf, (78, 82, 98), (8, 14, length - 36, 12), border_radius=6)
    for x in (22, 64, 108):
        pygame.draw.rect(surf, (218, 168, 52), (x, 8, 10, height - 16), border_radius=3)
        pygame.draw.rect(surf, (255, 220, 120), (x + 2, 11, 4, 12))
    pygame.draw.rect(surf, (32, 34, 44), (length - 28, 4, 28, height - 8), border_radius=8)
    pygame.draw.rect(surf, (90, 94, 112), (length - 22, 12, 16, height - 24), border_radius=5)
    pygame.draw.circle(surf, (16, 16, 20), (length - 4, height // 2), 9)
    return surf


def _blit_rotated(surf, image, pos, pivot, angle_deg):
    """Draw `image` rotated CCW around `pivot` (local px) placed at `pos`."""
    image_rect = image.get_rect(topleft=(pos[0] - pivot[0], pos[1] - pivot[1]))
    offset = pygame.Vector2(pos) - image_rect.center
    rotated_offset = offset.rotate(-angle_deg)
    rotated = pygame.transform.rotozoom(image, angle_deg, 1.0)
    rect = rotated.get_rect(center=pos - rotated_offset)
    surf.blit(rotated, rect)
    return rect


class Cannon:
    def __init__(self, x=CANNON_X, y=CANNON_Y):
        self.x = x
        self.y = y
        self.angle = -math.pi / 2
        self.recoil = 0.0
        self.cooldown = 0.0
        self.flash = 0.0
        self.barrel = _make_barrel()
        self.pivot = (36, self.barrel.get_height() / 2)
        self.tip_len = self.barrel.get_width() - 10 - self.pivot[0]
        self._got_mouse = False

    def desired_angle(self, mx, my):
        dx = mx - self.x
        dy = my - self.y
        angle = math.atan2(dy, dx)
        min_a = math.radians(-168)
        max_a = math.radians(-12)
        if angle > 0:
            angle = max_a if dx >= 0 else min_a
        return max(min_a, min(max_a, angle))

    def aim_at(self, mx, my):
        self.angle = self.desired_angle(mx, my)
        self._got_mouse = True

    def aim_smooth(self, mx, my, dt, speed=9.0):
        target = self.desired_angle(mx, my)
        self.angle += (target - self.angle) * min(1.0, speed * dt)
        self._got_mouse = True
        return abs(target - self.angle)

    def update(self, dt, mouse_pos=None, auto_point=None):
        if auto_point is not None:
            self.aim_smooth(auto_point[0], auto_point[1], dt)
        elif mouse_pos is not None:
            mx, my = mouse_pos
            if self._got_mouse or mx != 0 or my != 0:
                self.aim_at(mx, my)
        self.cooldown = max(0.0, self.cooldown - dt)
        self.flash = max(0.0, self.flash - dt)
        self.recoil = max(0.0, self.recoil - dt * 55.0)

    def can_fire(self):
        return self.cooldown <= 0.0

    def muzzle_pos(self):
        dist = self.tip_len - self.recoil
        return (
            self.x + math.cos(self.angle) * dist,
            self.y + math.sin(self.angle) * dist,
        )

    def fire(self):
        if not self.can_fire():
            return None
        self.cooldown = SHOT_COOLDOWN
        self.recoil = 18.0
        self.flash = 0.09
        mx, my = self.muzzle_pos()
        vx = math.cos(self.angle) * PROJECTILE_SPEED
        vy = math.sin(self.angle) * PROJECTILE_SPEED
        return Projectile(mx, my, vx, vy), (mx, my, self.angle)

    def draw(self, surf):
        pygame.draw.ellipse(surf, (36, 58, 32), (self.x - 62, self.y + 34, 124, 22))

        body = pygame.Rect(int(self.x - 48), int(self.y - 6), 96, 44)
        pygame.draw.rect(surf, (186, 58, 52), body, border_radius=12)
        pygame.draw.rect(surf, (120, 32, 30), body, 3, border_radius=12)
        pygame.draw.rect(surf, (220, 96, 72), (self.x - 36, self.y, 72, 12), border_radius=5)

        for dx in (-40, 40):
            wx, wy = int(self.x + dx), int(self.y + 28)
            pygame.draw.circle(surf, (48, 30, 16), (wx, wy), 26)
            pygame.draw.circle(surf, (176, 118, 56), (wx, wy), 21)
            pygame.draw.circle(surf, (90, 56, 28), (wx, wy), 21, 3)
            for i in range(6):
                ang = i * math.pi / 3 + 0.3
                pygame.draw.line(
                    surf, (90, 56, 28),
                    (wx, wy),
                    (wx + math.cos(ang) * 17, wy + math.sin(ang) * 17),
                    2,
                )
            pygame.draw.circle(surf, (228, 186, 86), (wx, wy), 7)

        recoil_x = -math.cos(self.angle) * self.recoil
        recoil_y = -math.sin(self.angle) * self.recoil
        degrees = -math.degrees(self.angle)
        _blit_rotated(
            surf, self.barrel,
            (self.x + recoil_x, self.y + recoil_y),
            self.pivot, degrees,
        )

        pygame.draw.circle(surf, (40, 42, 52), (int(self.x), int(self.y)), 10)
        pygame.draw.circle(surf, (228, 186, 80), (int(self.x), int(self.y)), 6)

        if self.flash > 0:
            mx, my = self.muzzle_pos()
            glow = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 230, 120, 170), (40, 40), 26)
            pygame.draw.circle(glow, (255, 255, 240, 210), (40, 40), 11)
            surf.blit(glow, (mx - 40, my - 40))
