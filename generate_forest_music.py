#!/usr/bin/env python3
"""
generate_forest_music.py

Generates a 16-second loopable, upbeat fantasy woodland theme in C Major at 130 BPM
using only built-in libraries (wave, math, struct, array).

Output: ./assets/audio/woodland-theme.wav

The track features:
- Bright flute-like melody (lead)
- Plucked marimba chords (harmony)
- Bouncy bassline (low end)
"""

import math
import struct
import wave
import os
from array import array

# ---------------------------------------------------------------------------
# Synthesis parameters
# ---------------------------------------------------------------------------
SAMPLE_RATE = 44100          # Hz
BPM = 130                    # Beats per minute
BEAT_DURATION = 60.0 / BPM   # Seconds per beat
MEASURE_DURATION = BEAT_DURATION * 4  # 4/4 time
TOTAL_SECONDS = 16.0         # 4 measures
TOTAL_SAMPLES = int(SAMPLE_RATE * TOTAL_SECONDS)

# C Major scale (MIDI note numbers)
C_MAJOR = [60, 62, 64, 65, 67, 69, 71, 72]

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def midi_to_freq(midi_note: int) -> float:
    """Convert MIDI note number to frequency in Hz."""
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def apply_envelope(samples: array, attack: float = 0.01, decay: float = 0.05,
                   sustain: float = 0.7, release: float = 0.1) -> None:
    """Apply ADSR envelope in-place to an array of samples."""
    total = len(samples)
    attack_samples = int(attack * SAMPLE_RATE)
    decay_samples = int(decay * SAMPLE_RATE)
    release_samples = int(release * SAMPLE_RATE)
    sustain_end = total - release_samples

    for i in range(total):
        if i < attack_samples:
            samples[i] *= i / attack_samples
        elif i < attack_samples + decay_samples:
            decay_progress = (i - attack_samples) / decay_samples
            samples[i] *= 1.0 - decay_progress * (1.0 - sustain)
        elif i < sustain_end:
            samples[i] *= sustain
        else:
            release_progress = (i - sustain_end) / release_samples
            samples[i] *= sustain * (1.0 - release_progress)


def generate_sine_wave(freq: float, duration: float, amplitude: float = 0.5) -> array:
    """Generate a sine wave."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples
    two_pi_freq = 2.0 * math.pi * freq
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        samples[i] = amplitude * math.sin(two_pi_freq * t)
    return samples


def generate_square_wave(freq: float, duration: float, amplitude: float = 0.5) -> array:
    """Generate a square wave (for flute-like timbre)."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples
    two_pi_freq = 2.0 * math.pi * freq
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        samples[i] = amplitude if math.sin(two_pi_freq * t) > 0 else -amplitude
    return samples


def generate_sawtooth_wave(freq: float, duration: float, amplitude: float = 0.5) -> list:
    """Generate a sawtooth wave."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        value = 2.0 * (t * freq - math.floor(t * freq + 0.5))
        samples[i] = amplitude * value
    return samples


def mix_tracks(tracks: list) -> list:
    """Mix multiple tracks (lists/arrays of samples) into one."""
    max_len = max(len(t) for t in tracks)
    mixed = [0.0] * max_len
    for track in tracks:
        for i, sample in enumerate(track):
            mixed[i] += sample
    return mixed


def normalize(samples: list, peak: float = 0.7) -> list:
    """Normalize samples to a peak amplitude."""
    max_val = max(abs(s) for s in samples)
    if max_val == 0:
        return samples
    factor = peak / max_val
    return [s * factor for s in samples]


def clips_to_int16(samples: list) -> bytes:
    """Convert float samples (-1.0 to 1.0) to 16-bit PCM bytes."""
    frames = b""
    for s in samples:
        s = max(-1.0, min(1.0, s))  # Clamp
        val = int(s * 32767)
        frames += struct.pack("<h", val)
    return frames


# ---------------------------------------------------------------------------
# Instrument generators
# ---------------------------------------------------------------------------

def flute_note(freq: float, duration: float) -> array:
    """Generate a flute-like note using square wave with harmonics."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples
    two_pi_freq = 2.0 * math.pi * freq
    two_pi_freq2 = two_pi_freq * 2.0
    two_pi_freq3 = two_pi_freq * 3.0

    for i in range(num_samples):
        t = i / SAMPLE_RATE
        sine_val = math.sin(two_pi_freq * t)
        sample = 0.4 if sine_val > 0 else -0.4
        sample += 0.15 * math.sin(two_pi_freq2 * t)
        sample += 0.08 * math.sin(two_pi_freq3 * t)
        samples[i] = sample

    apply_envelope(samples, attack=0.02, decay=0.08, sustain=0.6, release=0.15)
    return samples


def marimba_chord(freqs: list, duration: float) -> array:
    """Generate a marimba-like chord (plucked sound)."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples

    for freq in freqs:
        two_pi_freq = 2.0 * math.pi * freq
        two_pi_freq2 = two_pi_freq * 1.5
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            decay_env = math.exp(-t * 8.0)
            sample = 0.25 * math.sin(two_pi_freq * t) * decay_env
            sample2 = 0.1 * math.sin(two_pi_freq2 * t) * decay_env
            samples[i] += sample + sample2

    apply_envelope(samples, attack=0.005, decay=0.2, sustain=0.1, release=0.2)
    return samples


def bassline_note(freq: float, duration: float) -> array:
    """Generate a bouncy bassline note using sawtooth wave."""
    num_samples = int(SAMPLE_RATE * duration)
    samples = array('f', [0.0]) * num_samples
    two_pi_freq = 2.0 * math.pi * freq

    for i in range(num_samples):
        t = i / SAMPLE_RATE
        value = 2.0 * (t * freq - math.floor(t * freq + 0.5))
        samples[i] = 0.35 * value

    apply_envelope(samples, attack=0.01, decay=0.15, sustain=0.4, release=0.2)
    return samples


# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------

def compose() -> list:
    """Compose the full woodland theme."""
    total_samples = int(SAMPLE_RATE * TOTAL_SECONDS)
    mix = [0.0] * total_samples

    # ---------- Bassline ----------
    bass_progression = [
        (midi_to_freq(60), MEASURE_DURATION),   # C3
        (midi_to_freq(65), MEASURE_DURATION),   # F3
        (midi_to_freq(67), MEASURE_DURATION),   # G3
        (midi_to_freq(60), MEASURE_DURATION),   # C3
    ]
    offset = 0
    for freq, dur in bass_progression:
        note_samples = bassline_note(freq, dur)
        note_len = len(note_samples)
        for i in range(note_len):
            if offset + i < total_samples:
                mix[offset + i] += note_samples[i] * 0.5
        offset += int(SAMPLE_RATE * dur)

    # ---------- Marimba chords ----------
    chord_progression = [
        [midi_to_freq(n) for n in [60, 64, 67]],  # C Major
        [midi_to_freq(n) for n in [65, 69, 72]],  # F Major
        [midi_to_freq(n) for n in [67, 71, 74]],  # G Major
        [midi_to_freq(n) for n in [60, 64, 67]],  # C Major
    ]
    offset = 0
    for freqs, dur in zip(chord_progression, [MEASURE_DURATION] * 4):
        chord_samples = marimba_chord(freqs, dur)
        note_len = len(chord_samples)
        for i in range(note_len):
            if offset + i < total_samples:
                mix[offset + i] += chord_samples[i] * 0.4
        offset += int(SAMPLE_RATE * dur)

    # ---------- Melody ----------
    melody_notes = [
        # Measure 1: C - E - G - C
        (midi_to_freq(60), BEAT_DURATION),  # C4
        (midi_to_freq(64), BEAT_DURATION),  # E4
        (midi_to_freq(67), BEAT_DURATION),  # G4
        (midi_to_freq(72), BEAT_DURATION),  # C5
        # Measure 2: G - E - D - C
        (midi_to_freq(67), BEAT_DURATION),  # G4
        (midi_to_freq(64), BEAT_DURATION),  # E4
        (midi_to_freq(62), BEAT_DURATION),  # D4
        (midi_to_freq(60), BEAT_DURATION),  # C4
        # Measure 3: E - G - A - G
        (midi_to_freq(64), BEAT_DURATION),  # E4
        (midi_to_freq(67), BEAT_DURATION),  # G4
        (midi_to_freq(69), BEAT_DURATION),  # A4
        (midi_to_freq(67), BEAT_DURATION),  # G4
        # Measure 4: F - E - D - C
        (midi_to_freq(65), BEAT_DURATION),  # F4
        (midi_to_freq(64), BEAT_DURATION),  # E4
        (midi_to_freq(62), BEAT_DURATION),  # D4
        (midi_to_freq(60), BEAT_DURATION),  # C4
    ]
    offset = 0
    for freq, dur in melody_notes:
        note_samples = flute_note(freq, dur)
        note_len = len(note_samples)
        for i in range(note_len):
            if offset + i < total_samples:
                mix[offset + i] += note_samples[i] * 0.45
        offset += int(SAMPLE_RATE * dur)

    # Normalize and return
    mix = normalize(mix, peak=0.7)
    return mix


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("Generating woodland theme...")
    samples = compose()

    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "audio")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "woodland-theme.wav")

    print(f"Writing {len(samples)} samples to {output_path}...")

    with wave.open(output_path, "wb") as wav_file:
        wav_file.setnchannels(1)          # Mono
        wav_file.setsampwidth(2)          # 16-bit
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(clips_to_int16(samples))

    print(f"Done! Woodland theme saved to: {output_path}")
    print(f"Duration: {TOTAL_SECONDS} seconds at {BPM} BPM")


if __name__ == "__main__":
    main()
