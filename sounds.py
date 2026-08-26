"""Procedural sound effects and a short looping melody. Fully offline."""

import array
import json
import math
import os
import random

import pygame

from config import ASSETS_DIR, SETTINGS_PATH

SAMPLE_RATE = 22050


class DummySound:
    def play(self, *args, **kwargs):
        return None

    def set_volume(self, *_args):
        return None

    def stop(self):
        return None


def _envelope(i, n, attack, release):
    attack_n = max(1, int(n * attack))
    release_n = max(1, int(n * release))
    if i < attack_n:
        return i / attack_n
    if i > n - release_n:
        return max(0.0, (n - i) / release_n)
    return 1.0


def _tone(freq, duration, volume=0.32, wave="sine", attack=0.04, release=0.18):
    n = max(1, int(SAMPLE_RATE * duration))
    samples = array.array("h")
    two_pi = 2.0 * math.pi
    for i in range(n):
        t = i / SAMPLE_RATE
        env = _envelope(i, n, attack, release)
        phase = two_pi * freq * t
        if wave == "square":
            val = 1.0 if math.sin(phase) >= 0 else -1.0
        elif wave == "noise":
            val = random.uniform(-1.0, 1.0)
        else:
            val = math.sin(phase)
        samples.append(int(max(-1.0, min(1.0, val * env * volume)) * 32000))
    return samples


def _mix(*clips):
    length = max(len(c) for c in clips)
    out = array.array("h", [0] * length)
    for clip in clips:
        for i, sample in enumerate(clip):
            mixed = out[i] + sample
            if mixed > 32767:
                mixed = 32767
            elif mixed < -32768:
                mixed = -32768
            out[i] = mixed
    return out


def _shift(clip, delay_sec):
    pad = array.array("h", [0] * int(SAMPLE_RATE * delay_sec))
    pad.extend(clip)
    return pad


def _sound_from(samples):
    try:
        return pygame.mixer.Sound(buffer=samples)
    except (pygame.error, ValueError, TypeError):
        return DummySound()


def load_settings():
    defaults = {"sfx": 0.85, "music": 0.35, "fullscreen": False}
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        defaults.update(data)
    except (OSError, json.JSONDecodeError, TypeError):
        pass
    defaults["sfx"] = float(max(0.0, min(1.0, defaults.get("sfx", 0.85))))
    defaults["music"] = float(max(0.0, min(1.0, defaults.get("music", 0.35))))
    defaults["fullscreen"] = bool(defaults.get("fullscreen", False))
    return defaults


def save_settings(settings):
    os.makedirs(ASSETS_DIR, exist_ok=True)
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as handle:
            json.dump(settings, handle, indent=2)
    except OSError:
        pass


def _melody():
    """Short cheerful pentatonic loop."""
    notes = [
        (659.25, 0.00, 0.22),
        (587.33, 0.22, 0.22),
        (659.25, 0.44, 0.22),
        (783.99, 0.66, 0.28),
        (880.00, 1.00, 0.22),
        (783.99, 1.22, 0.22),
        (659.25, 1.44, 0.22),
        (587.33, 1.66, 0.28),
        (523.25, 2.00, 0.22),
        (659.25, 2.22, 0.22),
        (783.99, 2.44, 0.22),
        (659.25, 2.66, 0.28),
        (587.33, 3.00, 0.44),
        (523.25, 3.50, 0.50),
    ]
    bass = [
        (130.81, 0.00, 0.90),
        (196.00, 1.00, 0.90),
        (164.81, 2.00, 0.90),
        (196.00, 3.00, 0.90),
    ]
    clips = []
    for freq, start, dur in notes:
        clips.append(_shift(_tone(freq, dur, volume=0.11, wave="sine", attack=0.02, release=0.4), start))
    for freq, start, dur in bass:
        clips.append(_shift(_tone(freq, dur, volume=0.08, wave="sine", attack=0.01, release=0.5), start))
    return _mix(*clips)


class SoundManager:
    def __init__(self, settings):
        self.settings = settings
        self.enabled = pygame.mixer.get_init() is not None
        self.music = DummySound()
        self._bank = {}
        if not self.enabled:
            return
        pygame.mixer.set_num_channels(16)
        self._bank = {
            "shot": _sound_from(_mix(
                _tone(90, 0.18, 0.4, "sine", 0.01, 0.5),
                _tone(180, 0.12, 0.2, "noise", 0.01, 0.6),
            )),
            "pop": _sound_from(_mix(
                _tone(620, 0.12, 0.28, "sine", 0.01, 0.5),
                _tone(1400, 0.07, 0.18, "noise", 0.005, 0.7),
            )),
            "correct": _sound_from(_mix(
                _shift(_tone(523.25, 0.16, 0.28), 0.00),
                _shift(_tone(659.25, 0.16, 0.28), 0.12),
                _shift(_tone(783.99, 0.28, 0.32), 0.24),
            )),
            "wrong": _sound_from(_mix(
                _shift(_tone(220, 0.22, 0.28, "square"), 0.00),
                _shift(_tone(146, 0.30, 0.30, "square"), 0.16),
            )),
            "click": _sound_from(_tone(880, 0.06, 0.22, "sine", 0.01, 0.4)),
            "level": _sound_from(_mix(
                _shift(_tone(392, 0.14, 0.24), 0.00),
                _shift(_tone(523, 0.14, 0.24), 0.12),
                _shift(_tone(659, 0.14, 0.24), 0.24),
                _shift(_tone(784, 0.28, 0.28), 0.36),
            )),
            "over": _sound_from(_mix(
                _shift(_tone(392, 0.25, 0.24), 0.00),
                _shift(_tone(311, 0.28, 0.24), 0.20),
                _shift(_tone(247, 0.45, 0.28), 0.42),
            )),
        }
        self.music = _sound_from(_melody())
        self.apply_volume()

    def apply_volume(self):
        if not self.enabled:
            return
        sfx = float(self.settings.get("sfx", 0.85))
        music = float(self.settings.get("music", 0.35))
        for key, sound in self._bank.items():
            sound.set_volume(sfx)
        self.music.set_volume(music)

    def play(self, name):
        if not self.enabled:
            return
        sound = self._bank.get(name)
        if sound:
            sound.play()

    def start_music(self):
        if not self.enabled:
            return
        self.music.stop()
        try:
            self.music.play(-1)
        except pygame.error:
            pass

    def stop_music(self):
        self.music.stop()
