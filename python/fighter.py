import math
import random

import pygame

CHARACTERS = [
    {"name": "NAFI", "title": "Crimson Blade", "weapon": "katana", "accent": (235, 55, 65), "speed": 1.0, "power": 1.05},
    {"name": "ARIF", "title": "Storm Fist", "weapon": "claws", "accent": (55, 180, 255), "speed": 1.15, "power": 0.92},
    {"name": "MIRA", "title": "Moon Staff", "weapon": "staff", "accent": (190, 110, 255), "speed": 0.98, "power": 1.0},
    {"name": "RANA", "title": "Thunder Spear", "weapon": "spear", "accent": (255, 190, 45), "speed": 0.92, "power": 1.14},
]

ATTACKS = {
    "punch": {"duration": 0.34, "damage": 6, "range": 112, "energy": 7, "knock": 130},
    "kick": {"duration": 0.48, "damage": 9, "range": 128, "energy": 10, "knock": 220},
    "weapon": {"duration": 0.55, "damage": 13, "range": 168, "energy": 13, "knock": 300},
    "magic": {"duration": 0.7, "damage": 17, "range": 520, "energy": 12, "knock": 380},
}


def limb(screen, start, end, width, color=(12, 10, 18)):
    pygame.draw.line(screen, color, start, end, width)
    pygame.draw.circle(screen, color, (int(start[0]), int(start[1])), width // 2)
    pygame.draw.circle(screen, color, (int(end[0]), int(end[1])), width // 2)


class Fighter:
    def __init__(self, character, x, facing, ground):
        self.character = character
        self.x = float(x)
        self.y = float(ground)
        self.ground = ground
        self.vx = 0.0
        self.vy = 0.0
        self.facing = facing
        self.health = 100.0
        self.energy = 45.0
        self.state = "idle"
        self.state_time = 0.0
        self.attack = None
        self.attack_done = False
        self.blocking = False
        self.crouching = False
        self.hurt_time = 0.0
        self.combo = 0
        self.combo_timer = 0.0
        self.walk_phase = random.random() * 6
        self.ai_timer = 0.0
        self.ai_move = 0
        self.dead = False
        self.projectiles = []

    @property
    def accent(self):
        return self.character["accent"]

    def reset(self, x, facing):
        self.__init__(self.character, x, facing, self.ground)

    def busy(self):
        return self.attack is not None or self.state in ("roll", "hurt", "ko", "win")

    def start_attack(self, name):
        if self.busy() or self.dead:
            return False
        if name == "magic" and self.energy < 35:
            return False
        if name == "magic":
            self.energy -= 35
        self.attack = name
        self.state = name
        self.state_time = 0.0
        self.attack_done = False
        return True

    def jump(self):
        if self.y >= self.ground - 1 and not self.busy():
            self.vy = -760
            self.state = "jump"
            return True
        return False

    def roll(self, direction):
        if not self.busy() and self.y >= self.ground - 1:
            self.state = "roll"
            self.state_time = 0.0
            self.vx = direction * 520
            return True
        return False

    def take_damage(self, damage, knock, attacker):
        if self.dead:
            return 0
        blocked = self.blocking and self.y >= self.ground - 1
        final = damage * (0.16 if blocked else 1.0)
        self.health = max(0.0, self.health - final)
        self.energy = min(100.0, self.energy + final * 0.45)
        self.vx = attacker.facing * knock * (0.25 if blocked else 1.0)
        if not blocked:
            self.state = "hurt"
            self.state_time = 0.0
            self.hurt_time = 0.28
            self.attack = None
        if self.health <= 0:
            self.dead = True
            self.state = "ko"
            self.state_time = 0.0
            self.vy = -360
        return final

    def update(self, dt, opponent, particles, sounds):
        self.state_time += dt
        self.combo_timer = max(0.0, self.combo_timer - dt)
        if self.combo_timer == 0:
            self.combo = 0
        self.energy = min(100.0, self.energy + dt * 4.5)
        if not self.dead and self.state not in ("roll",):
            self.facing = 1 if opponent.x >= self.x else -1
        if self.y < self.ground or self.vy < 0:
            self.vy += 1850 * dt
            self.y += self.vy * dt
            if self.y >= self.ground:
                self.y = self.ground
                self.vy = 0
                if self.state == "jump":
                    self.state = "idle"
                for _ in range(8):
                    particles.append(Particle(self.x + random.uniform(-28, 28), self.ground, random.uniform(-45, 45), random.uniform(-55, -8), (210, 180, 150), random.uniform(2, 5), 0.45))
        self.x += self.vx * dt
        self.vx *= max(0.0, 1 - dt * 7)
        self.x = max(75, min(1205, self.x))
        if abs(opponent.x - self.x) < 62 and abs(opponent.y - self.y) < 120 and not self.dead:
            push = 62 - abs(opponent.x - self.x)
            self.x -= (1 if opponent.x > self.x else -1) * push * 0.5
        if self.attack:
            data = ATTACKS[self.attack]
            phase = self.state_time / data["duration"]
            hit_at = 0.42 if self.attack != "magic" else 0.48
            if not self.attack_done and phase >= hit_at:
                self.attack_done = True
                sounds.play(self.attack if self.attack in sounds.sounds else "punch")
                if self.attack == "magic":
                    self.projectiles.append({"x": self.x + self.facing * 55, "y": self.y - 118, "vx": self.facing * 620, "life": 1.2})
                else:
                    reach = data["range"]
                    dx = (opponent.x - self.x) * self.facing
                    if 0 < dx < reach and abs(opponent.y - self.y) < 135:
                        dealt = opponent.take_damage(data["damage"] * self.character["power"], data["knock"], self)
                        if dealt:
                            self.combo += 1
                            self.combo_timer = 1.4
                            self.energy = min(100, self.energy + data["energy"])
                            sounds.play("block" if opponent.blocking else "hurt")
                            for _ in range(18):
                                particles.append(Particle(opponent.x, opponent.y - 112, random.uniform(-190, 190), random.uniform(-180, 40), self.accent, random.uniform(2, 6), 0.55))
                            return dealt
            if phase >= 1:
                self.attack = None
                self.state = "idle"
                self.state_time = 0
        if self.state == "roll" and self.state_time > 0.42:
            self.state = "idle"
            self.state_time = 0
        if self.state == "hurt" and self.state_time > 0.3 and not self.dead:
            self.state = "idle"
            self.state_time = 0
        alive = []
        for projectile in self.projectiles:
            projectile["x"] += projectile["vx"] * dt
            projectile["life"] -= dt
            particles.append(Particle(projectile["x"], projectile["y"], random.uniform(-35, 35), random.uniform(-35, 35), self.accent, random.uniform(3, 7), 0.35))
            if abs(projectile["x"] - opponent.x) < 42 and abs(projectile["y"] - (opponent.y - 105)) < 92:
                dealt = opponent.take_damage(ATTACKS["magic"]["damage"] * self.character["power"], ATTACKS["magic"]["knock"], self)
                self.combo += 1
                self.combo_timer = 1.4
                sounds.play("hurt")
                return dealt
            if projectile["life"] > 0 and 0 < projectile["x"] < 1280:
                alive.append(projectile)
        self.projectiles = alive
        return 0

    def pose(self, time):
        f = self.facing
        crouch = 34 if self.crouching else 0
        bob = math.sin(time * 5 + self.walk_phase) * 3 if self.state == "idle" else 0
        hip = (self.x, self.y - 88 + crouch + bob)
        chest = (self.x + f * 8, self.y - 148 + crouch + bob)
        head = (self.x + f * 14, self.y - 184 + crouch + bob)
        walk = math.sin(self.walk_phase) * 34 if self.state == "walk" else 10
        front_knee = (self.x + f * (24 + walk * 0.35), self.y - 48 + crouch * 0.35)
        front_foot = (self.x + f * (38 + walk), self.y - (8 if self.state == "walk" else 0))
        back_knee = (self.x - f * (18 + walk * 0.25), self.y - 46 + crouch * 0.35)
        back_foot = (self.x - f * (40 + walk * 0.7), self.y)
        shoulder = chest
        front_elbow = (self.x + f * 38, self.y - 126 + crouch)
        front_hand = (self.x + f * 58, self.y - 108 + crouch)
        back_elbow = (self.x - f * 28, self.y - 122 + crouch)
        back_hand = (self.x - f * 12, self.y - 96 + crouch)
        lean = 0
        if self.attack:
            phase = min(1.0, self.state_time / ATTACKS[self.attack]["duration"])
            strike = math.sin(min(1.0, phase / 0.55) * math.pi) if phase < 0.75 else max(0, 1 - (phase - 0.75) * 4)
            if self.attack == "punch":
                front_hand = (self.x + f * (58 + strike * 72), self.y - 142 + crouch)
                front_elbow = (self.x + f * (42 + strike * 34), self.y - 132 + crouch)
                lean = strike * 13
            elif self.attack == "kick":
                front_knee = (self.x + f * (34 + strike * 42), self.y - 96)
                front_foot = (self.x + f * (46 + strike * 92), self.y - 82 - strike * 34)
                lean = -strike * 12
            elif self.attack == "weapon":
                angle = -2.2 + strike * 3.4
                front_hand = (self.x + f * (48 + strike * 52), self.y - 140 + strike * 48)
                front_elbow = (self.x + f * 38, self.y - 128)
                lean = strike * 16
            elif self.attack == "magic":
                front_hand = (self.x + f * 72, self.y - 126)
                back_hand = (self.x + f * 58, self.y - 104)
                lean = strike * 8
        if self.blocking:
            front_elbow = (self.x + f * 34, self.y - 112)
            front_hand = (self.x + f * 38, self.y - 154)
            back_hand = (self.x + f * 26, self.y - 96)
        if self.state == "hurt":
            lean = -18
            head = (head[0] - f * 14, head[1] + 8)
        if self.state == "win":
            front_hand = (self.x + f * 42, self.y - 226)
            back_hand = (self.x - f * 42, self.y - 218)
        if self.state == "ko":
            fall = min(1.0, self.state_time * 2.2)
            hip = (self.x, self.y - 88 + fall * 62)
            chest = (self.x - f * fall * 72, self.y - 148 + fall * 112)
            head = (self.x - f * fall * 112, self.y - 184 + fall * 154)
            front_foot = (self.x + f * 76, self.y - 4)
            back_foot = (self.x + f * 48, self.y - 18)
        chest = (chest[0] + f * lean, chest[1])
        head = (head[0] + f * lean, head[1])
        return hip, chest, head, front_knee, front_foot, back_knee, back_foot, front_elbow, front_hand, back_elbow, back_hand

    def draw(self, screen, time):
        f = self.facing
        shadow_w = max(42, 118 - (self.ground - self.y) * 0.22)
        shadow = pygame.Surface((int(shadow_w * 2), 28), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 105), shadow.get_rect())
        screen.blit(shadow, (self.x - shadow_w, self.ground - 13))
        hip, chest, head, fk, ff, bk, bf, fe, fh, be, bh = self.pose(time)
        if self.state == "roll":
            angle = self.state_time * 14 * f
            center = (self.x, self.y - 58)
            pygame.draw.circle(screen, (12, 10, 18), center, 52)
            pygame.draw.arc(screen, self.accent, (center[0] - 52, center[1] - 52, 104, 104), angle, angle + 2.2, 7)
            pygame.draw.circle(screen, (12, 10, 18), (center[0] + math.cos(angle) * 38, center[1] + math.sin(angle) * 38), 20)
            return
        robe = [(hip[0] - 25, hip[1] - 8), (hip[0] + 28, hip[1] - 6), (hip[0] + f * 44, self.y - 8), (hip[0] - f * 38, self.y - 4)]
        pygame.draw.polygon(screen, (18, 14, 28), robe)
        limb(screen, hip, bk, 19)
        limb(screen, bk, bf, 16)
        limb(screen, hip, fk, 20)
        limb(screen, fk, ff, 17)
        limb(screen, hip, chest, 30)
        pygame.draw.line(screen, self.accent, (hip[0] - 24, hip[1] - 4), (hip[0] + 25, hip[1] - 8), 9)
        sash_end = (hip[0] - f * (58 + math.sin(time * 7) * 10), hip[1] + 34 + math.cos(time * 6) * 8)
        pygame.draw.line(screen, self.accent, hip, sash_end, 8)
        limb(screen, chest, be, 16)
        limb(screen, be, bh, 14)
        self.draw_weapon(screen, bh, time, back=True)
        limb(screen, chest, fe, 17)
        limb(screen, fe, fh, 15)
        pygame.draw.circle(screen, (12, 10, 18), (int(head[0]), int(head[1])), 24)
        band_y = head[1] - 8
        pygame.draw.line(screen, self.accent, (head[0] - 23, band_y), (head[0] + 23, band_y - 3), 8)
        tail = (head[0] - f * (54 + math.sin(time * 8) * 9), band_y + 24 + math.cos(time * 7) * 7)
        pygame.draw.line(screen, self.accent, (head[0] - f * 20, band_y), tail, 6)
        eye = (head[0] + f * 13, head[1] - 1)
        pygame.draw.circle(screen, (255, 255, 255), (int(eye[0]), int(eye[1])), 3)
        self.draw_weapon(screen, fh, time)
        if self.blocking:
            bubble = pygame.Surface((150, 210), pygame.SRCALPHA)
            pygame.draw.ellipse(bubble, (*self.accent, 55), bubble.get_rect(), 5)
            screen.blit(bubble, (self.x - 75 + f * 18, self.y - 218))
        for projectile in self.projectiles:
            pygame.draw.circle(screen, self.accent, (int(projectile["x"]), int(projectile["y"])), 17)
            pygame.draw.circle(screen, (255, 255, 255), (int(projectile["x"]), int(projectile["y"])), 7)

    def draw_weapon(self, screen, hand, time, back=False):
        if back and self.character["weapon"] != "claws":
            return
        f = self.facing
        weapon = self.character["weapon"]
        glow = pygame.Surface((240, 240), pygame.SRCALPHA)
        if weapon == "katana":
            angle = -0.65
            if self.attack == "weapon":
                angle = -2.0 + min(1, self.state_time / 0.55) * 3.1
            end = (hand[0] + math.cos(angle) * 112 * f, hand[1] + math.sin(angle) * 112)
            pygame.draw.line(glow, (*self.accent, 80), (120, 120), (120 + (end[0] - hand[0]), 120 + (end[1] - hand[1])), 13)
            screen.blit(glow, (hand[0] - 120, hand[1] - 120))
            pygame.draw.line(screen, (225, 235, 245), hand, end, 6)
            pygame.draw.line(screen, self.accent, hand, (hand[0] - f * 20, hand[1] + 12), 8)
        elif weapon == "spear":
            end = (hand[0] + f * 132, hand[1] - 42)
            pygame.draw.line(screen, (105, 70, 42), (hand[0] - f * 48, hand[1] + 18), end, 7)
            pygame.draw.polygon(screen, (235, 240, 245), [end, (end[0] - f * 28, end[1] - 10), (end[0] - f * 24, end[1] + 13)])
            pygame.draw.circle(screen, self.accent, (int(end[0] - f * 24), int(end[1])), 7)
        elif weapon == "staff":
            top = (hand[0] + f * 28, hand[1] - 104)
            bottom = (hand[0] - f * 18, hand[1] + 82)
            pygame.draw.line(screen, (92, 58, 38), bottom, top, 8)
            pygame.draw.circle(screen, self.accent, (int(top[0]), int(top[1])), 15)
            pygame.draw.circle(screen, (255, 255, 255), (int(top[0]), int(top[1])), 6)
        else:
            for offset in (-12, 0, 12):
                end = (hand[0] + f * 58, hand[1] + offset)
                pygame.draw.line(screen, (230, 238, 245), hand, end, 5)


class Particle:
    def __init__(self, x, y, vx, vy, color, size, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 420 * dt
        return self.life > 0

    def draw(self, screen):
        alpha = max(0, min(255, int(255 * self.life / self.max_life)))
        surf = pygame.Surface((int(self.size * 2 + 2), int(self.size * 2 + 2)), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha), (int(self.size + 1), int(self.size + 1)), int(self.size))
        screen.blit(surf, (self.x - self.size, self.y - self.size))
