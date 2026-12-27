import math
import random

import pygame

WIDTH = 1280
HEIGHT = 720
GROUND = 610


class Background:
    def __init__(self):
        self.petals = [(random.uniform(0, WIDTH), random.uniform(0, HEIGHT), random.uniform(12, 42), random.uniform(0, 6)) for _ in range(55)]
        self.stars = [(random.uniform(0, WIDTH), random.uniform(0, 300), random.uniform(1, 3)) for _ in range(80)]

    def draw(self, screen, time, camera_x=0):
        for y in range(0, HEIGHT, 4):
            ratio = y / HEIGHT
            if ratio < 0.55:
                color = (int(42 + ratio * 250), int(28 + ratio * 150), int(92 - ratio * 55))
            else:
                color = (int(180 - (ratio - 0.55) * 170), int(110 - (ratio - 0.55) * 110), int(62 - (ratio - 0.55) * 40))
            pygame.draw.rect(screen, color, (0, y, WIDTH, 4))
        for x, y, size in self.stars:
            alpha = 90 + int(70 * math.sin(time * 2 + x))
            pygame.draw.circle(screen, (255, 240, 210), (int(x), int(y)), int(size))
        sun = (930 - camera_x * 0.04, 255)
        glow = pygame.Surface((360, 360), pygame.SRCALPHA)
        for radius in range(170, 60, -18):
            pygame.draw.circle(glow, (255, 150, 55, 18), (180, 180), radius)
        screen.blit(glow, (sun[0] - 180, sun[1] - 180))
        pygame.draw.circle(screen, (255, 205, 105), (int(sun[0]), int(sun[1])), 72)
        self.mountains(screen, camera_x * 0.08, 455, (74, 48, 92), 150)
        self.pagoda(screen, 1050 - camera_x * 0.14, 470)
        self.mountains(screen, camera_x * 0.18 + 180, 520, (48, 34, 66), 115)
        self.torii(screen, 150 - camera_x * 0.22, 535)
        self.trees(screen, camera_x, time)
        pygame.draw.rect(screen, (43, 30, 38), (0, GROUND, WIDTH, HEIGHT - GROUND))
        for i in range(13):
            x = i * 112 - (camera_x * 0.55 % 112)
            pygame.draw.line(screen, (92, 64, 55), (x, GROUND), (x - 55, HEIGHT), 4)
        pygame.draw.line(screen, (255, 178, 92), (0, GROUND), (WIDTH, GROUND), 4)
        for x in (92, 1188):
            self.lantern(screen, x, time)
        for i, (x, y, speed, phase) in enumerate(self.petals):
            px = (x + time * speed) % (WIDTH + 40) - 20
            py = (y + time * speed * 0.55 + math.sin(time * 2 + phase) * 18) % HEIGHT
            pygame.draw.ellipse(screen, (255, 183, 205), (px, py, 9, 5))

    def mountains(self, screen, offset, base, color, height):
        points = [(-80, base)]
        for i in range(9):
            x = i * 175 - (offset % 175)
            points.append((x + 70, base - height - (i % 3) * 34))
            points.append((x + 150, base - 42 - (i % 2) * 28))
        points.append((WIDTH + 80, base))
        pygame.draw.polygon(screen, color, points)

    def pagoda(self, screen, x, base):
        color = (35, 24, 48)
        for level in range(4):
            width = 150 - level * 24
            y = base - level * 58
            pygame.draw.rect(screen, color, (x - width // 3, y - 48, width * 2 // 3, 50))
            pygame.draw.polygon(screen, color, [(x - width // 2, y - 42), (x, y - 78), (x + width // 2, y - 42)])
            pygame.draw.rect(screen, (255, 190, 85), (x - 10, y - 34, 20, 24))
        pygame.draw.line(screen, color, (x, base - 285), (x, base - 330), 6)

    def torii(self, screen, x, base):
        color = (118, 35, 45)
        pygame.draw.rect(screen, color, (x - 88, base - 190, 176, 18))
        pygame.draw.rect(screen, color, (x - 68, base - 145, 136, 13))
        pygame.draw.rect(screen, color, (x - 62, base - 190, 18, 190))
        pygame.draw.rect(screen, color, (x + 44, base - 190, 18, 190))
        pygame.draw.rect(screen, color, (x - 7, base - 190, 14, 62))

    def trees(self, screen, camera_x, time):
        for base_x in (45, 310, 1005, 1240):
            x = base_x - camera_x * 0.3
            pygame.draw.line(screen, (35, 22, 30), (x, GROUND), (x + 18, GROUND - 150), 18)
            pygame.draw.line(screen, (35, 22, 30), (x + 14, GROUND - 118), (x - 62, GROUND - 190), 11)
            pygame.draw.line(screen, (35, 22, 30), (x + 16, GROUND - 132), (x + 82, GROUND - 205), 11)
            for dx, dy, radius in ((-55, -205, 52), (5, -235, 66), (70, -210, 54), (20, -180, 48)):
                sway = math.sin(time * 1.4 + base_x + dx) * 4
                pygame.draw.circle(screen, (92, 42, 72), (int(x + dx + sway), GROUND + dy), radius)
                pygame.draw.circle(screen, (145, 66, 96), (int(x + dx - 12 + sway), GROUND + dy - 12), radius // 2)

    def lantern(self, screen, x, time):
        flicker = math.sin(time * 9 + x) * 5
        pygame.draw.line(screen, (25, 18, 28), (x, GROUND), (x, GROUND - 118), 8)
        glow = pygame.Surface((130, 130), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 165, 65, 42), (65, 65), 58 + int(flicker))
        screen.blit(glow, (x - 65, GROUND - 190))
        pygame.draw.rect(screen, (45, 28, 32), (x - 24, GROUND - 154, 48, 58), border_radius=8)
        pygame.draw.rect(screen, (255, 190, 82), (x - 17, GROUND - 146, 34, 42), border_radius=6)
        pygame.draw.polygon(screen, (35, 22, 34), [(x - 34, GROUND - 150), (x, GROUND - 178), (x + 34, GROUND - 150)])
