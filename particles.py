"""Lightweight particle bursts for pops, muzzle flash, and celebrations."""

import math
import random

import pygame


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "radius", "gravity", "kind")

    def __init__(self, x, y, vx, vy, life, color, radius, gravity=420.0, kind="dot"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.radius = radius
        self.gravity = gravity
        self.kind = kind


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit_pop(self, x, y, color, count=22):
        for _ in range(count):
            ang = random.uniform(0.0, math.tau)
            spd = random.uniform(80.0, 340.0)
            shard = random.random() < 0.3
            self.particles.append(Particle(
                x, y,
                math.cos(ang) * spd,
                math.sin(ang) * spd - 40,
                random.uniform(0.35, 0.7),
                color if not shard else (255, 255, 255),
                random.uniform(3.0, 8.0 if shard else 11.0),
                gravity=480.0,
                kind="shard" if shard else "dot",
            ))
        for _ in range(6):
            self.particles.append(Particle(
                x + random.uniform(-8, 8),
                y + random.uniform(10, 28),
                random.uniform(-30, 30),
                random.uniform(40, 90),
                0.45,
                (90, 70, 50),
                random.uniform(1.4, 2.4),
                gravity=80.0,
                kind="string",
            ))

    def emit_stars(self, x, y, count=12):
        golds = ((255, 220, 70), (255, 255, 180), (255, 170, 40))
        for _ in range(count):
            ang = random.uniform(-math.pi, 0)
            spd = random.uniform(70.0, 220.0)
            self.particles.append(Particle(
                x, y,
                math.cos(ang) * spd,
                math.sin(ang) * spd,
                random.uniform(0.5, 0.9),
                random.choice(golds),
                random.uniform(3.0, 6.0),
                gravity=180.0,
                kind="star",
            ))

    def emit_muzzle(self, x, y, angle):
        for _ in range(10):
            spread = angle + random.uniform(-0.25, 0.25)
            spd = random.uniform(60.0, 220.0)
            self.particles.append(Particle(
                x, y,
                math.cos(spread) * spd,
                math.sin(spread) * spd,
                random.uniform(0.12, 0.28),
                random.choice(((255, 220, 80), (255, 160, 40), (255, 255, 220))),
                random.uniform(3.0, 7.0),
                gravity=40.0,
            ))

    def emit_dust(self, x, y):
        for _ in range(8):
            self.particles.append(Particle(
                x, y,
                random.uniform(-50, 50),
                random.uniform(-80, -20),
                0.35,
                (160, 140, 90),
                random.uniform(2.0, 5.0),
                gravity=200.0,
            ))

    def update(self, dt):
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.vy += p.gravity * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vx *= 0.99
            alive.append(p)
        self.particles = alive

    def draw(self, surf):
        for p in self.particles:
            t = max(0.0, p.life / p.max_life)
            radius = max(1, int(p.radius * (0.35 + 0.65 * t)))
            col = p.color
            if p.kind == "star":
                _draw_star(surf, p.x, p.y, radius + 2, col)
            elif p.kind == "string":
                pygame.draw.line(
                    surf, col,
                    (p.x, p.y), (p.x + p.vx * 0.04, p.y + 10),
                    max(1, radius),
                )
            else:
                pygame.draw.circle(surf, col, (int(p.x), int(p.y)), radius)


def _draw_star(surf, x, y, r, color):
    points = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        points.append((x + math.cos(ang) * rad, y + math.sin(ang) * rad))
    pygame.draw.polygon(surf, color, points)
