# Balloon Math Cannon

A standalone **Windows desktop** arcade game. Aim a cartoon cannon, shoot the balloon that solves the math equation, and climb through harder levels.

This is a **native Python / Pygame** game. It is **not** a website. It runs completely offline.

Resolution: **1280×720** at **60 FPS**.

![Main menu](assets/preview_menu.png)

![Gameplay](assets/preview_game.png)

## Run

```bash
pip install pygame
python main.py
```

On this PC, if `python` is not on PATH:

```bat
run.bat
```

or:

```bat
%USERPROFILE%\anaconda3\python.exe main.py
```

## How to play

- Move the mouse to aim the cannon.
- Left click (or Space) to fire.
- Solve the equation at the top (`6 + ? = 16`) and shoot the balloon with the answer (`10`).
- **Correct:** balloon pops, **+100** points, new question.
- **Wrong:** **WRONG!**, **−25** points, lose 1 heart. The question stays.
- You have **3 hearts**. Game over at 0.
- Every **4** correct answers you **level up**.
- Levels 1–2: simple addition and subtraction.
- **From level 3:** two-step problems, brackets, × and ÷, then squares and mixed equations.
- **AUTO PLAY** (menu button, or press **A**): the cannon solves and shoots by itself. Click or press A again to take control.
- **ESC** pauses. **F11** toggles fullscreen.

## Project layout

```text
balloon_math_cannon/
├── main.py              # entry point and screens
├── game.py              # score, lives, collisions, rounds
├── balloon.py           # floating numbered balloons
├── cannon.py            # mouse aiming, recoil, firing
├── projectile.py        # cannonballs
├── math_questions.py    # generated integer equations
├── ui.py                # menus, HUD, pause, game over
├── particles.py         # pops, stars, muzzle flash
├── background.py        # sky, hills, trees, clouds
├── sounds.py            # procedural offline audio
├── gfx.py               # drawing helpers
├── config.py            # constants
├── assets/              # saved settings (created at runtime)
├── requirements.txt
├── run.bat
├── build_exe.bat
└── README.md
```

All art and sound is generated in code. No internet and no downloaded sprites.

## Build a Windows .exe (PyInstaller)

```bash
pip install pygame pyinstaller
pyinstaller --noconfirm --onefile --windowed --name BalloonMathCannon main.py
```

The exe is written to `dist\BalloonMathCannon.exe`.

Or double-click `build_exe.bat`.

Copy the whole `dist` folder (or just the exe). Settings are stored next to the exe in `assets\settings.json`.

## Requirements

- Python 3.10+ (tested with 3.13)
- pygame 2.5+
- Windows

Optional: PyInstaller, only if you want an `.exe`.
