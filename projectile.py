"""Cannonballs with a short motion trail and circular hitboxes."""

import pygame

from config import GROUND_Y, HEIGHT, PROJECTILE_GRAVITY, WIDTH


class Projectile:
    def __init__(self, x, y, vx, vy):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = 11
        self.alive = True
        self.trail = []
        self.hit_ground = False

    def update(self, dt):
        if not self.alive:
            return
        self.trail.append((self.x, self.y))
        if len(self.trail) > 7:
            self.trail.pop(0)
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += PROJECTILE_GRAVITY * dt
        if self.y - self.radius >= GROUND_Y:
            self.y = GROUND_Y - self.radius
            self.alive = False
            self.hit_ground = True
            return
        if self.x < -40 or self.x > WIDTH + 40 or self.y < -40 or self.y > HEIGHT + 40:
            self.alive = False

    def draw(self, surf):
        for i, (tx, ty) in enumerate(self.trail):
            t = (i + 1) / (len(self.trail) + 1)
            pygame.draw.circle(surf, (40, 42, 48), (int(tx), int(ty)), max(2, int(self.radius * t * 0.55)))
        pygame.draw.circle(surf, (28, 30, 38), (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, (70, 74, 86), (int(self.x), int(self.y)), self.radius, 2)
        pygame.draw.circle(surf, (210, 214, 224), (int(self.x - 3), int(self.y - 4)), 4)
