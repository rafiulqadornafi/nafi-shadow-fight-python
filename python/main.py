import math
import os
import random
import sys

import pygame

from audio import SoundBank
from background import Background, GROUND, HEIGHT, WIDTH
from fighter import CHARACTERS, Fighter, Particle

DIFFICULTIES = [
    {"name": "EASY", "reaction": 0.62, "aggression": 0.32, "block": 0.12, "damage": 0.72},
    {"name": "NORMAL", "reaction": 0.42, "aggression": 0.55, "block": 0.28, "damage": 0.92},
    {"name": "HARD", "reaction": 0.27, "aggression": 0.76, "block": 0.46, "damage": 1.08},
    {"name": "SHADOW MASTER", "reaction": 0.16, "aggression": 0.94, "block": 0.68, "damage": 1.25},
]


class Game:
    def __init__(self, preview=False):
        pygame.init()
        self.preview = preview
        flags = 0 if preview else pygame.SCALED
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        pygame.display.set_caption("Nafi Shadow Fight - Python Edition")
        self.clock = pygame.time.Clock()
        self.fonts = {
            "small": pygame.font.SysFont("arial", 20, bold=True),
            "body": pygame.font.SysFont("arial", 26, bold=True),
            "title": pygame.font.SysFont("arial", 76, bold=True),
            "subtitle": pygame.font.SysFont("arial", 30, bold=True),
            "huge": pygame.font.SysFont("arial", 104, bold=True),
        }
        self.background = Background()
        self.sounds = SoundBank()
        self.state = "menu"
        self.hero_index = 0
        self.enemy_index = 1
        self.difficulty_index = 1
        self.selecting = "hero"
        self.particles = []
        self.floaters = []
        self.shake = 0.0
        self.time = 0.0
        self.round_number = 1
        self.hero_wins = 0
        self.enemy_wins = 0
        self.round_timer = 60.0
        self.banner = ""
        self.banner_time = 0.0
        self.slowmo = 1.0
        self.setup_fighters()

    def setup_fighters(self):
        self.hero = Fighter(CHARACTERS[self.hero_index], 360, 1, GROUND)
        self.enemy = Fighter(CHARACTERS[self.enemy_index], 920, -1, GROUND)

    def start_match(self):
        self.hero_wins = 0
        self.enemy_wins = 0
        self.round_number = 1
        self.start_round()

    def start_round(self):
        self.setup_fighters()
        self.particles.clear()
        self.floaters.clear()
        self.round_timer = 60.0
        self.state = "fight"
        self.banner = f"ROUND {self.round_number}"
        self.banner_time = 1.15
        self.slowmo = 1.0

    def text(self, value, font, color, center, shadow=True):
        if shadow:
            rendered = self.fonts[font].render(value, True, (0, 0, 0))
            self.screen.blit(rendered, rendered.get_rect(center=(center[0] + 3, center[1] + 3)))
        rendered = self.fonts[font].render(value, True, color)
        self.screen.blit(rendered, rendered.get_rect(center=center))
        return rendered.get_rect(center=center)

    def button(self, rect, label, active=False, color=(235, 55, 65)):
        pygame.draw.rect(self.screen, (18, 14, 28, 220), rect, border_radius=14)
        pygame.draw.rect(self.screen, color if active else (120, 105, 130), rect, 3, border_radius=14)
        self.text(label, "body", (255, 255, 255), rect.center)
        return rect

    def menu(self):
        self.background.draw(self.screen, self.time, math.sin(self.time * 0.25) * 35)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 5, 18, 88))
        self.screen.blit(overlay, (0, 0))
        self.text("NAFI SHADOW FIGHT", "title", (255, 244, 230), (WIDTH // 2, 82))
        self.text("PYTHON EDITION", "subtitle", (255, 190, 70), (WIDTH // 2, 137))
        self.text("Choose your fighter", "body", (255, 255, 255), (320, 190))
        self.text("Choose your enemy", "body", (255, 255, 255), (960, 190))
        for side, selected in (("hero", self.hero_index), ("enemy", self.enemy_index)):
            base_x = 95 if side == "hero" else 735
            for i, character in enumerate(CHARACTERS):
                rect = pygame.Rect(base_x + i * 112, 225, 100, 142)
                active = selected == i and self.selecting == side
                pygame.draw.rect(self.screen, (14, 11, 24), rect, border_radius=14)
                pygame.draw.rect(self.screen, character["accent"] if selected == i else (105, 92, 118), rect, 4 if active else 2, border_radius=14)
                demo = Fighter(character, 110, 1 if side == "hero" else -1, 248)
                demo.walk_phase = self.time * 5
                demo.state = "idle"
                card = pygame.Surface((220, 260), pygame.SRCALPHA)
                pygame.draw.circle(card, (255, 190, 105, 70), (110, 118), 82)
                demo.draw(card, self.time)
                card = pygame.transform.smoothscale(card, (132, 156))
                self.screen.blit(card, (rect.centerx - 66, rect.y - 4))
                self.text(character["name"], "small", (255, 255, 255), (rect.centerx, rect.bottom + 18))
        hero = CHARACTERS[self.hero_index]
        enemy = CHARACTERS[self.enemy_index]
        self.text(f"{hero['name']} - {hero['title']}   VS   {enemy['name']} - {enemy['title']}", "body", (255, 230, 190), (WIDTH // 2, 438))
        for i, difficulty in enumerate(DIFFICULTIES):
            rect = pygame.Rect(255 + i * 198, 478, 182, 52)
            self.button(rect, difficulty["name"], self.difficulty_index == i, (255, 165, 55))
        self.button(pygame.Rect(490, 562, 300, 72), "FIGHT", True)
        self.text("TAB select side  |  A/D or arrows choose  |  1-4 difficulty  |  ENTER fight  |  M music", "small", (235, 225, 235), (WIDTH // 2, 675))

    def bar(self, x, y, width, value, color, flip=False):
        pygame.draw.rect(self.screen, (18, 14, 26), (x, y, width, 24), border_radius=8)
        fill = max(0, min(width, width * value / 100))
        fill_x = x + width - fill if flip else x
        pygame.draw.rect(self.screen, color, (fill_x, y, fill, 24), border_radius=8)
        pygame.draw.rect(self.screen, (255, 240, 220), (x, y, width, 24), 2, border_radius=8)

    def hud(self):
        self.bar(45, 38, 470, self.hero.health, (238, 62, 72))
        self.bar(765, 38, 470, self.enemy.health, (238, 62, 72), True)
        self.bar(45, 72, 340, self.hero.energy, (60, 190, 255))
        self.bar(895, 72, 340, self.enemy.energy, (60, 190, 255), True)
        self.text(self.hero.character["name"], "body", (255, 255, 255), (120, 24))
        self.text(self.enemy.character["name"], "body", (255, 255, 255), (1160, 24))
        self.text(str(max(0, math.ceil(self.round_timer))), "subtitle", (255, 220, 130), (WIDTH // 2, 48))
        for i in range(2):
            pygame.draw.circle(self.screen, (255, 190, 55) if i < self.hero_wins else (80, 70, 90), (560 + i * 34, 88), 11)
            pygame.draw.circle(self.screen, (255, 190, 55) if i < self.enemy_wins else (80, 70, 90), (720 - i * 34, 88), 11)
        if self.hero.combo > 1:
            self.text(f"{self.hero.combo} HIT COMBO", "subtitle", (255, 205, 70), (170, 145))
        if self.enemy.combo > 1:
            self.text(f"{self.enemy.combo} HIT COMBO", "subtitle", (255, 205, 70), (1110, 145))
        self.text("A/D move  W jump  S crouch  SHIFT roll  J punch  K kick  L weapon  U block  I magic  ESC pause", "small", (245, 238, 245), (WIDTH // 2, 695))

    def ai(self, dt):
        enemy = self.enemy
        difficulty = DIFFICULTIES[self.difficulty_index]
        enemy.ai_timer -= dt
        distance = self.hero.x - enemy.x
        direction = 1 if distance > 0 else -1
        enemy.blocking = False
        enemy.crouching = False
        if enemy.dead or self.hero.dead or self.banner_time > 0:
            return
        if self.hero.attack and abs(distance) < 190 and random.random() < difficulty["block"] * dt * 8:
            enemy.blocking = True
            return
        if enemy.ai_timer <= 0:
            enemy.ai_timer = difficulty["reaction"] * random.uniform(0.7, 1.35)
            roll = random.random()
            if abs(distance) > 430:
                enemy.ai_move = direction
                if enemy.energy >= 35 and roll < difficulty["aggression"] * 0.45:
                    enemy.start_attack("magic")
                elif roll < 0.22:
                    enemy.jump()
            elif abs(distance) > 155:
                enemy.ai_move = direction if roll < 0.82 else -direction
                if roll < difficulty["aggression"] * 0.28:
                    enemy.start_attack("weapon")
            else:
                enemy.ai_move = 0
                if roll < difficulty["aggression"]:
                    enemy.start_attack(random.choice(["punch", "punch", "kick", "weapon"]))
                elif roll < difficulty["aggression"] + 0.16:
                    enemy.blocking = True
                    enemy.ai_timer = 0.38
                elif roll < difficulty["aggression"] + 0.25:
                    enemy.roll(-direction)
                elif roll < difficulty["aggression"] + 0.34:
                    enemy.crouching = True
                    enemy.ai_timer = 0.35
        if enemy.ai_move and not enemy.busy():
            enemy.state = "walk"
            enemy.walk_phase += dt * 11
            enemy.x += enemy.ai_move * 255 * enemy.character["speed"] * dt
        elif enemy.state == "walk":
            enemy.state = "idle"

    def player_input(self, dt, keys):
        hero = self.hero
        hero.blocking = bool(keys[pygame.K_u]) and not hero.busy()
        hero.crouching = bool(keys[pygame.K_s]) and hero.y >= GROUND - 1 and not hero.busy()
        move = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
        if move and not hero.busy() and not hero.blocking and not hero.crouching and self.banner_time <= 0:
            hero.state = "walk"
            hero.walk_phase += dt * 12
            hero.x += move * 330 * hero.character["speed"] * dt
        elif hero.state == "walk":
            hero.state = "idle"

    def add_damage(self, amount, fighter):
        if amount:
            self.floaters.append({"x": fighter.x, "y": fighter.y - 215, "value": f"-{amount:.0f}", "life": 0.85, "color": (255, 220, 90)})
            self.shake = min(14, 4 + amount * 0.45)

    def update_fight(self, dt):
        if self.banner_time > 0:
            self.banner_time -= dt
            if self.banner_time <= 0 and self.banner.startswith("ROUND"):
                self.banner = "FIGHT!"
                self.banner_time = 0.55
                self.sounds.play("drum")
            elif self.banner_time <= 0:
                self.banner = ""
        keys = pygame.key.get_pressed()
        if not self.hero.dead and not self.enemy.dead:
            self.round_timer -= dt
            self.player_input(dt, keys)
            self.ai(dt)
        hero_damage = self.hero.update(dt, self.enemy, self.particles, self.sounds)
        enemy_damage = self.enemy.update(dt, self.hero, self.particles, self.sounds)
        difficulty = DIFFICULTIES[self.difficulty_index]
        if enemy_damage:
            extra = enemy_damage * (difficulty["damage"] - 1)
            if extra > 0:
                self.hero.health = max(0, self.hero.health - extra)
            self.add_damage(enemy_damage * difficulty["damage"], self.hero)
        if hero_damage:
            self.add_damage(hero_damage, self.enemy)
        if (self.hero.dead or self.enemy.dead or self.round_timer <= 0) and self.state == "fight":
            self.state = "round_end"
            self.banner_time = 2.3
            self.slowmo = 0.35
            if self.enemy.dead or (self.round_timer <= 0 and self.hero.health > self.enemy.health):
                self.hero_wins += 1
                self.banner = "K.O." if self.enemy.dead else "TIME UP"
                if not self.hero.dead:
                    self.hero.state = "win"
            elif self.hero.dead or (self.round_timer <= 0 and self.enemy.health > self.hero.health):
                self.enemy_wins += 1
                self.banner = "K.O." if self.hero.dead else "TIME UP"
                if not self.enemy.dead:
                    self.enemy.state = "win"
            else:
                self.banner = "DRAW"
            self.sounds.play("ko")
            for _ in range(55):
                winner = self.hero if self.enemy.dead else self.enemy
                self.particles.append(Particle(winner.x, winner.y - 150, random.uniform(-330, 330), random.uniform(-360, 30), winner.accent, random.uniform(3, 8), random.uniform(0.6, 1.3)))
        elif self.state == "round_end":
            self.banner_time -= dt / max(self.slowmo, 0.01) * 0.35
            if self.banner_time <= 0:
                if self.hero_wins >= 2 or self.enemy_wins >= 2:
                    self.state = "match_end"
                    self.banner = "YOU WIN!" if self.hero_wins > self.enemy_wins else "YOU LOSE"
                else:
                    self.round_number += 1
                    self.start_round()

    def draw_fight(self):
        camera_x = (self.hero.x + self.enemy.x) / 2 - WIDTH / 2
        camera_x = max(-90, min(90, camera_x * 0.22))
        shake_x = random.uniform(-self.shake, self.shake) if self.shake > 0.2 else 0
        shake_y = random.uniform(-self.shake, self.shake) * 0.55 if self.shake > 0.2 else 0
        canvas = pygame.Surface((WIDTH, HEIGHT))
        original = self.screen
        self.screen = canvas
        self.background.draw(canvas, self.time, camera_x)
        self.enemy.draw(canvas, self.time)
        self.hero.draw(canvas, self.time)
        for particle in self.particles:
            particle.draw(canvas)
        for floater in self.floaters:
            self.text(floater["value"], "subtitle", floater["color"], (floater["x"], floater["y"]))
        self.hud()
        if self.banner:
            scale = 1 + max(0, self.banner_time - 0.8) * 0.18
            self.text(self.banner, "huge", (255, 238, 210), (WIDTH // 2, 300))
        if self.state == "pause":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 4, 14, 165))
            canvas.blit(overlay, (0, 0))
            self.text("PAUSED", "title", (255, 255, 255), (WIDTH // 2, 250))
            self.text("ESC resume   |   R restart match   |   Q main menu   |   M music", "body", (255, 230, 190), (WIDTH // 2, 360))
        if self.state == "match_end":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 4, 14, 130))
            canvas.blit(overlay, (0, 0))
            self.text(self.banner, "huge", (255, 205, 70), (WIDTH // 2, 255))
            self.text(f"{self.hero.character['name']}  {self.hero_wins} - {self.enemy_wins}  {self.enemy.character['name']}", "subtitle", (255, 255, 255), (WIDTH // 2, 355))
            self.button(pygame.Rect(340, 430, 270, 64), "REMATCH", True)
            self.button(pygame.Rect(670, 430, 270, 64), "MAIN MENU", False)
            self.text("ENTER rematch   |   ESC main menu", "small", (255, 255, 255), (WIDTH // 2, 545))
        self.screen = original
        self.screen.fill((0, 0, 0))
        self.screen.blit(canvas, (shake_x, shake_y))

    def handle_key(self, key):
        if key == pygame.K_m:
            self.sounds.toggle_music()
            return
        if self.state == "menu":
            if key == pygame.K_TAB:
                self.selecting = "enemy" if self.selecting == "hero" else "hero"
                self.sounds.play("select")
            elif key in (pygame.K_a, pygame.K_LEFT):
                if self.selecting == "hero":
                    self.hero_index = (self.hero_index - 1) % len(CHARACTERS)
                else:
                    self.enemy_index = (self.enemy_index - 1) % len(CHARACTERS)
                self.setup_fighters()
                self.sounds.play("select")
            elif key in (pygame.K_d, pygame.K_RIGHT):
                if self.selecting == "hero":
                    self.hero_index = (self.hero_index + 1) % len(CHARACTERS)
                else:
                    self.enemy_index = (self.enemy_index + 1) % len(CHARACTERS)
                self.setup_fighters()
                self.sounds.play("select")
            elif pygame.K_1 <= key <= pygame.K_4:
                self.difficulty_index = key - pygame.K_1
                self.sounds.play("select")
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_match()
        elif self.state in ("fight", "round_end"):
            if key == pygame.K_ESCAPE:
                self.state = "pause"
            elif self.state == "fight" and self.banner_time <= 0:
                if key == pygame.K_w:
                    if self.hero.jump():
                        self.sounds.play("jump")
                elif key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    keys = pygame.key.get_pressed()
                    direction = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
                    self.hero.roll(direction or -self.hero.facing)
                elif key == pygame.K_j:
                    self.hero.start_attack("punch")
                elif key == pygame.K_k:
                    self.hero.start_attack("kick")
                elif key == pygame.K_l:
                    self.hero.start_attack("weapon")
                elif key == pygame.K_i:
                    self.hero.start_attack("magic")
        elif self.state == "pause":
            if key == pygame.K_ESCAPE:
                self.state = "fight"
            elif key == pygame.K_r:
                self.start_match()
            elif key == pygame.K_q:
                self.state = "menu"
                self.setup_fighters()
        elif self.state == "match_end":
            if key == pygame.K_RETURN:
                self.start_match()
            elif key == pygame.K_ESCAPE:
                self.state = "menu"
                self.setup_fighters()

    def handle_click(self, pos):
        if self.state == "menu":
            for side in ("hero", "enemy"):
                base_x = 95 if side == "hero" else 735
                for i in range(4):
                    if pygame.Rect(base_x + i * 112, 225, 100, 142).collidepoint(pos):
                        self.selecting = side
                        if side == "hero":
                            self.hero_index = i
                        else:
                            self.enemy_index = i
                        self.setup_fighters()
                        self.sounds.play("select")
                        return
            for i in range(4):
                if pygame.Rect(255 + i * 198, 478, 182, 52).collidepoint(pos):
                    self.difficulty_index = i
                    self.sounds.play("select")
                    return
            if pygame.Rect(490, 562, 300, 72).collidepoint(pos):
                self.start_match()
        elif self.state == "match_end":
            if pygame.Rect(340, 430, 270, 64).collidepoint(pos):
                self.start_match()
            elif pygame.Rect(670, 430, 270, 64).collidepoint(pos):
                self.state = "menu"
                self.setup_fighters()

    def step(self, dt):
        self.time += dt
        self.shake = max(0, self.shake - dt * 34)
        self.particles = [particle for particle in self.particles if particle.update(dt)]
        for floater in self.floaters:
            floater["y"] -= dt * 58
            floater["life"] -= dt
        self.floaters = [floater for floater in self.floaters if floater["life"] > 0]
        if self.state in ("fight", "round_end"):
            self.update_fight(dt * self.slowmo)
        self.sounds.update(dt, intense=self.state in ("fight", "round_end"))

    def draw(self):
        if self.state == "menu":
            self.menu()
        else:
            self.draw_fight()
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = min(0.033, self.clock.tick(60) / 1000)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
            self.step(dt)
            self.draw()
        pygame.quit()


def preview(path, frames=180):
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    game = Game(preview=True)
    game.start_match()
    game.banner = ""
    game.banner_time = 0
    actions = [(18, "hero", "weapon"), (48, "enemy", "kick"), (82, "hero", "magic"), (118, "hero", "punch"), (142, "enemy", "weapon")]
    for frame in range(frames):
        for at, who, attack in actions:
            if frame == at:
                fighter = game.hero if who == "hero" else game.enemy
                if attack == "magic":
                    fighter.energy = 100
                fighter.start_attack(attack)
        if frame < 42:
            game.hero.x += 2.2
            game.hero.state = "walk"
            game.hero.walk_phase += 0.22
        if 58 < frame < 92:
            game.enemy.x -= 1.8
            game.enemy.state = "walk"
            game.enemy.walk_phase += 0.2
        game.step(1 / 30)
        game.draw()
        if frame == frames - 1:
            pygame.image.save(game.screen, path)
    pygame.quit()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sys.argv[2])
    else:
        Game().run()
