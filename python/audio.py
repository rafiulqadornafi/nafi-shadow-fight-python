import math
import random
from array import array

import pygame


class SoundBank:
    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self.music_on = True
        self.step = 0
        self.timer = 0.0
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.build()
        except pygame.error:
            self.enabled = False

    def tone(self, freq, seconds, volume=0.35, slide=0, noise=0.0, shape="sine"):
        rate = 22050
        frames = int(rate * seconds)
        data = array("h")
        for i in range(frames):
            t = i / rate
            f = freq + slide * (i / max(1, frames))
            if shape == "square":
                value = 1.0 if math.sin(2 * math.pi * f * t) >= 0 else -1.0
                value *= 0.45
            elif shape == "triangle":
                value = 2 * abs(2 * ((f * t) % 1) - 1) - 1
            else:
                value = math.sin(2 * math.pi * f * t)
            if noise:
                value = value * (1 - noise) + random.uniform(-1, 1) * noise
            envelope = min(1.0, i / 500) * max(0.0, 1 - i / frames) ** 1.4
            data.append(int(max(-1, min(1, value * volume * envelope)) * 32767))
        return pygame.mixer.Sound(buffer=data.tobytes())

    def build(self):
        self.sounds = {
            "punch": self.tone(150, 0.12, 0.55, -90, 0.45),
            "kick": self.tone(95, 0.18, 0.65, -55, 0.35),
            "weapon": self.tone(950, 0.16, 0.28, -650, 0.12, "triangle"),
            "block": self.tone(420, 0.12, 0.35, -180, 0.05, "square"),
            "hurt": self.tone(220, 0.16, 0.4, -120, 0.2),
            "jump": self.tone(280, 0.16, 0.25, 260),
            "magic": self.tone(520, 0.42, 0.34, 760, 0.05, "triangle"),
            "ko": self.tone(80, 0.75, 0.7, -45, 0.25),
            "select": self.tone(660, 0.08, 0.22, 180),
            "drum": self.tone(72, 0.22, 0.65, -30, 0.18),
            "bass": self.tone(55, 0.34, 0.42, 0, 0, "triangle"),
        }
        self.notes = [self.tone(f, 0.34, 0.2, 0, 0, "triangle") for f in (293.66, 349.23, 392.0, 440.0, 523.25, 587.33)]

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def update(self, dt, intense=False):
        if not self.enabled or not self.music_on:
            return
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = 0.24 if intense else 0.42
        pattern = [0, -1, 2, -1, 3, -1, 2, 1, 0, -1, 4, -1, 3, 2, 1, -1]
        note = pattern[self.step % len(pattern)]
        if self.step % 4 == 0:
            self.play("drum")
        if self.step % 8 == 0:
            self.play("bass")
        if note >= 0:
            self.notes[note].play()
        self.step += 1

    def toggle_music(self):
        self.music_on = not self.music_on
        return self.music_on
