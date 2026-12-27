# Nafi Shadow Fight - Python Edition

A standalone Python fighting game built with Pygame. It features original silhouette fighters, articulated skeletal animation, a sunset dojo arena, procedural music and sound effects, enemy AI, combos, magic attacks, particles, and best-of-three rounds.

This Python edition is separate from the Android/browser edition and runs locally on desktop.

## Features

- Four original fighters: Nafi, Arif, Mira, and Rana
- Hero and enemy character selection
- Four AI difficulties: Easy, Normal, Hard, and Shadow Master
- Punch, kick, weapon, block, jump, crouch, roll, and magic attacks
- Articulated head, torso, arms, legs, robe, sash, and headband animation
- Sunset dojo with parallax mountains, pagoda, torii gate, lanterns, trees, and falling petals
- Health and energy bars, combo counter, damage numbers, particles, camera shake, and slow-motion K.O.
- Procedural background music and fight sound effects generated in code
- Best-of-three rounds with a 60-second timer
- Pause, rematch, and main-menu flow
- No external image or audio assets required

## Tech Stack

- Python 3.10+
- Pygame 2.5+
- Object-oriented modular architecture
- Procedural 2D rendering and audio synthesis

## Project Structure

```text
python/
  main.py        Game loop, menus, HUD, AI, rounds, and input
  fighter.py     Character data, skeletal poses, combat, projectiles, particles
  background.py  Sunset dojo environment and parallax scenery
  audio.py       Procedural music and sound effects
  requirements.txt
```

## Run Locally

```bash
cd python
pip install -r requirements.txt
python main.py
```

## Controls

| Action | Key |
| --- | --- |
| Move | A / D |
| Jump | W |
| Crouch | S |
| Roll | Shift + A/D |
| Punch | J |
| Kick | K |
| Weapon attack | L |
| Block | U |
| Magic attack | I |
| Pause | Esc |
| Music on/off | M |
| Select hero/enemy side in menu | Tab |
| Choose character | A/D or Left/Right |
| Difficulty | 1-4 |
| Start / rematch | Enter |

## Architecture Notes

The game uses a small entity-style structure. `Fighter` owns combat state, health, energy, animation pose generation, projectiles, and rendering. `Background` owns the layered arena. `SoundBank` synthesizes tones, drums, bass, melody, and combat effects without audio files. `Game` coordinates state transitions, input, AI decisions, round flow, HUD, particles, and screen effects.

This structure makes the project easy to extend for portfolio use: new fighters can be added through character data, new attacks through the attack table, and new arenas through additional background classes.

## Roadmap

- More fighters, weapons, costumes, and arenas
- Story mode with chapters and boss fights
- Local two-player mode
- Online multiplayer with lobby and matchmaking
- Training mode with move list and combo challenges
- Tournament ladder and ranked progression
- Save system for unlocks, coins, and player profile
- Controller support and remappable controls
- Sprite-sheet or skeletal asset pipeline for richer animation
- Desktop packaging for Windows, macOS, and Linux

## Portfolio Value

This project demonstrates Python game architecture, real-time input handling, AI decision logic, procedural animation, particle systems, UI/HUD design, audio synthesis, state management, and modular object-oriented code in a complete playable product.
