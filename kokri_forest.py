import wave
import math
import struct
import os

def generate_kokiri_forest(filename="kokiri_forest_theme.wav"):
    sample_rate = 44100
    bpm = 135
    beat_duration = 60.0 / bpm  # ~0.44444 sec per beat
    
    # 36 beats total = 9 bars of 4/4 at 135 BPM = 16.0 seconds exactly!
    # Bar 0 (intro pickup) + Bars 1-8 (32 beats) = 36 beats = 16.0s
    duration_sec = 16.0
    total_samples = int(sample_rate * duration_sec)
    
    def midi_to_freq(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    # Instruments:
    # 1. Folk Flute / Recorder / Ocarina
    def flute(freq, t, dur):
        if freq <= 0: return 0.0
        vib_strength = 0.015 * (1.0 - math.exp(-t / 0.15))
        vib = 1.0 + vib_strength * math.sin(2.0 * math.pi * 6.5 * t)
        phase = 2.0 * math.pi * freq * vib * t
        
        val = (
            0.75 * math.sin(phase) +
            0.20 * math.sin(phase * 2) +
            0.15 * math.sin(phase * 3) +
            0.08 * math.sin(phase * 4) +
            0.04 * math.sin(phase * 5)
        )
        
        breath = (math.sin(t * 14200.0) * math.cos(t * 19300.0)) * 0.035 * (1.0 + 0.3 * math.sin(phase))
        chiff = 0.08 * math.exp(-t / 0.015) * math.sin(phase * 1.6)
        
        atk = min(1.0, t / 0.022)
        rel = max(0.0, 1.0 - (t - (dur - 0.04)) / 0.04) if t > dur - 0.04 else 1.0
        return (val + breath + chiff) * atk * rel * 0.32

    # 2. Marimba / Wooden Mallet
    def marimba(freq, t, dur):
        if freq <= 0: return 0.0
        phase = 2.0 * math.pi * freq * t
        val = (
            0.82 * math.sin(phase) +
            0.28 * math.sin(phase * 3.01) +
            0.15 * math.sin(phase * 5.92) +
            0.06 * math.sin(phase * 8.4)
        )
        env = math.exp(-t / 0.10)
        if t > dur:
            env *= max(0.0, 1.0 - (t - dur) / 0.015)
        return val * env * 0.20

    # 3. Acoustic Guitar / Ukulele Strum
    def acoustic(freq, t, dur):
        if freq <= 0: return 0.0
        phase = 2.0 * math.pi * freq * t
        val = (
            0.70 * math.sin(phase) +
            0.25 * math.sin(phase * 2) +
            0.18 * math.sin(phase * 3) +
            0.10 * math.sin(phase * 4)
        )
        env = math.exp(-t / 0.18)
        if t > dur:
            env *= max(0.0, 1.0 - (t - dur) / 0.02)
        return val * env * 0.15

    # 4. Bouncy Walking Acoustic Bass
    def bass(freq, t, dur):
        if freq <= 0: return 0.0
        phase = 2.0 * math.pi * freq * t
        val = (
            0.85 * math.sin(phase) +
            0.38 * math.sin(phase * 2) +
            0.12 * math.sin(phase * 3)
        )
        env = math.exp(-t / 0.16)
        if t > dur:
            env *= max(0.0, 1.0 - (t - dur) / 0.03)
        return val * env * 0.42

    # 5. Bells / Glockenspiel
    def glock(freq, t, dur):
        if freq <= 0: return 0.0
        phase = 2.0 * math.pi * freq * t
        val = (
            0.75 * math.sin(phase) +
            0.40 * math.sin(phase * 2.01) +
            0.25 * math.sin(phase * 3.97) +
            0.15 * math.sin(phase * 6.02)
        )
        env = math.exp(-t / 0.08)
        return val * env * 0.12

    # 6. Woodblocks & Shaker
    def woodblock(t, high=True):
        f = 1350 if high else 850
        env = math.exp(-t / 0.022)
        return math.sin(2.0 * math.pi * f * t + 0.3 * math.sin(2.0 * math.pi * f * 2.08 * t)) * env * 0.16

    def shaker(t):
        env = math.exp(-t / 0.025)
        noise = math.sin(t * 19200.0) * math.cos(t * 26300.0)
        return noise * env * 0.06

    def chime(t):
        env = math.exp(-t / 0.20)
        f = 2800
        val = sum(math.sin(2.0 * math.pi * f * m * t) for m in [1.0, 1.25, 1.5, 1.85]) / 4.0
        return val * env * 0.07

    # Score Layout (Melody in C Major):
    melody = [
        (67, 3.5, 0.5),    # G4 Pickup
        # Bar 1
        (72, 4.0, 0.75),   # C5
        (67, 4.75, 0.25),  # G4
        (64, 5.0, 0.5),    # E4
        (62, 5.5, 0.5),    # D4
        (64, 6.0, 0.5),    # E4
        (65, 6.5, 0.5),    # F4
        (67, 7.0, 0.5),    # G4
        (69, 7.5, 0.5),    # A4
        # Bar 2
        (67, 8.0, 0.5),    # G4
        (65, 8.5, 0.5),    # F4
        (67, 9.0, 0.5),    # G4
        (65, 9.5, 0.5),    # F4
        (64, 10.0, 0.5),   # E4
        (62, 10.5, 0.5),   # D4
        (64, 11.0, 0.5),   # E4
        (60, 11.5, 0.5),   # C4
        # Bar 3
        (62, 12.0, 0.5),   # D4
        (64, 12.5, 0.5),   # E4
        (65, 13.0, 0.5),   # F4
        (67, 13.5, 0.5),   # G4
        (69, 14.0, 0.5),   # A4
        (71, 14.5, 0.5),   # B4
        (72, 15.0, 0.5),   # C5
        (74, 15.5, 0.5),   # D5
        # Bar 4
        (76, 16.0, 0.75),  # E5
        (74, 16.75, 0.25), # D5
        (72, 17.0, 0.75),  # C5
        (67, 17.75, 0.25), # G4
        (67, 18.0, 1.0),   # G4 (held)
        (71, 19.5, 0.5),   # B4
        # Bar 5
        (72, 20.0, 0.75),  # C5
        (74, 20.75, 0.25), # D5
        (76, 21.0, 0.5),   # E5
        (79, 21.5, 0.5),   # G5
        (76, 22.0, 0.5),   # E5
        (74, 22.5, 0.5),   # D5
        (72, 23.0, 0.5),   # C5
        (67, 23.5, 0.5),   # G4
        # Bar 6
        (69, 24.0, 0.5),   # A4
        (72, 24.5, 0.5),   # C5
        (74, 25.0, 0.5),   # D5
        (76, 25.5, 0.5),   # E5
        (74, 26.0, 0.5),   # D5
        (72, 26.5, 0.5),   # C5
        (69, 27.0, 0.5),   # A4
        (67, 27.5, 0.5),   # G4
        # Bar 7
        (72, 28.0, 0.5),   # C5
        (74, 28.5, 0.5),   # D5
        (76, 29.0, 0.5),   # E5
        (79, 29.5, 0.5),   # G5
        (81, 30.0, 0.5),   # A5
        (79, 30.5, 0.5),   # G5
        (76, 31.0, 0.5),   # E5
        (74, 31.5, 0.5),   # D5
        # Bar 8 (Turnaround)
        (72, 32.0, 0.5),   # C5
        (69, 32.5, 0.5),   # A4
        (67, 33.0, 0.5),   # G4
        (64, 33.5, 0.5),   # E4
        (62, 34.0, 0.5),   # D4
        (64, 34.5, 0.5),   # E4
        (67, 35.0, 0.5),   # G4
        (67, 35.5, 0.5),   # G4 loop back
    ]

    # Chord progression (C -> C -> G -> F -> G -> C -> F -> G -> C)
    chord_seq = [
        (0.0, [48, 52, 55]), (1.5, [48, 52, 55]), (2.0, [48, 52, 55]), (3.5, [48, 52, 55]),
        (4.0, [60, 64, 67]), (5.0, [60, 64, 67]), (6.0, [60, 64, 67]), (7.0, [60, 64, 67]),
        (8.0, [60, 64, 67]), (9.0, [60, 64, 67]), (10.0, [55, 59, 62]), (11.0, [55, 59, 62]),
        (12.0, [53, 57, 60]), (13.0, [53, 57, 60]), (14.0, [55, 59, 62]), (15.0, [55, 59, 62]),
        (16.0, [60, 64, 67]), (17.0, [60, 64, 67]), (18.0, [60, 64, 67]), (19.0, [60, 64, 67]),
        (20.0, [60, 64, 67]), (21.0, [60, 64, 67]), (22.0, [60, 64, 67]), (23.0, [60, 64, 67]),
        (24.0, [53, 57, 60]), (25.0, [53, 57, 60]), (26.0, [55, 59, 62]), (27.0, [55, 59, 62]),
        (28.0, [60, 64, 67]), (29.0, [60, 64, 67]), (30.0, [60, 64, 67]), (31.0, [60, 64, 67]),
        (32.0, [55, 59, 62]), (33.0, [55, 59, 62]), (34.0, [60, 64, 67]), (35.0, [60, 64, 67]),
    ]

    marimba_score, guitar_score = [], []
    for b_pos, pitches in chord_seq:
        for p in pitches:
            marimba_score.append((p, b_pos, 0.22))
            guitar_score.append((p - 12, b_pos + 0.04, 0.35))

    # Bouncy Root-Fifth Walking Bass
    bass_pattern = [
        (36, 0.0, 0.35), (43, 0.5, 0.2), (36, 1.0, 0.35), (43, 1.5, 0.2),
        (36, 2.0, 0.35), (43, 2.5, 0.2), (36, 3.0, 0.35), (43, 3.5, 0.2),
        (36, 4.0, 0.35), (43, 4.5, 0.2), (36, 5.0, 0.35), (43, 5.5, 0.2),
        (36, 6.0, 0.35), (43, 6.5, 0.2), (36, 7.0, 0.35), (43, 7.5, 0.2),
        (36, 8.0, 0.35), (43, 8.5, 0.2), (36, 9.0, 0.35), (43, 9.5, 0.2),
        (31, 10.0, 0.35), (38, 10.5, 0.2), (31, 11.0, 0.35), (38, 11.5, 0.2),
        (29, 12.0, 0.35), (36, 12.5, 0.2), (29, 13.0, 0.35), (36, 13.5, 0.2),
        (31, 14.0, 0.35), (38, 14.5, 0.2), (31, 15.0, 0.35), (38, 15.5, 0.2),
        (36, 16.0, 0.35), (43, 16.5, 0.2), (36, 17.0, 0.35), (43, 17.5, 0.2),
        (36, 18.0, 0.35), (43, 18.5, 0.2), (36, 19.0, 0.35), (43, 19.5, 0.2),
        (36, 20.0, 0.35), (43, 20.5, 0.2), (36, 21.0, 0.35), (43, 21.5, 0.2),
        (36, 22.0, 0.35), (43, 22.5, 0.2), (36, 23.0, 0.35), (43, 23.5, 0.2),
        (29, 24.0, 0.35), (36, 24.5, 0.2), (29, 25.0, 0.35), (36, 25.5, 0.2),
        (31, 26.0, 0.35), (38, 26.5, 0.2), (31, 27.0, 0.35), (38, 27.5, 0.2),
        (36, 28.0, 0.35), (43, 28.5, 0.2), (36, 29.0, 0.35), (43, 29.5, 0.2),
        (36, 30.0, 0.35), (43, 30.5, 0.2), (36, 31.0, 0.35), (43, 31.5, 0.2),
        (31, 32.0, 0.35), (38, 32.5, 0.2), (31, 33.0, 0.35), (38, 33.5, 0.2),
        (36, 34.0, 0.35), (43, 34.5, 0.2), (36, 35.0, 0.35), (43, 35.5, 0.2),
    ]

    glock_notes = [
        (79, 5.0, 0.3), (84, 5.5, 0.3), (86, 6.0, 0.3), (88, 6.5, 0.3),
        (88, 12.0, 0.3), (91, 12.5, 0.3), (93, 13.0, 0.3), (96, 13.5, 0.3),
        (79, 21.0, 0.3), (84, 21.5, 0.3), (86, 22.0, 0.3), (88, 22.5, 0.3),
        (88, 28.0, 0.3), (91, 28.5, 0.3), (96, 29.0, 0.4), (98, 29.5, 0.3),
    ]

    audio_buffer = [0.0] * total_samples

    def add_track(score, synth_func):
        for pitch, b_start, b_dur in score:
            t_start = b_start * beat_duration
            t_end = t_start + (b_dur * beat_duration)
            s_start = max(0, int(t_start * sample_rate))
            s_end = min(total_samples, int(t_end * sample_rate))
            freq = midi_to_freq(pitch)
            for s in range(s_start, s_end):
                t = (s / sample_rate) - t_start
                audio_buffer[s] += synth_func(freq, t, b_dur * beat_duration)

    add_track(melody, flute)
    add_track(marimba_score, marimba)
    add_track(guitar_score, acoustic)
    add_track(bass_pattern, bass)
    add_track(glock_notes, glock)

    # Percussion
    for b in range(0, int(36 * 4)):
        b_pos = b * 0.25
        t_start = b_pos * beat_duration
        s_start = int(t_start * sample_rate)
        if s_start >= total_samples:
            break
        
        # Woodblock on beats 1 & 3, 2 & 4
        if b % 4 == 0:
            for s in range(s_start, min(total_samples, s_start + int(0.08 * sample_rate))):
                audio_buffer[s] += woodblock((s - s_start) / sample_rate, high=True) * 0.40
        elif b % 4 == 2:
            for s in range(s_start, min(total_samples, s_start + int(0.08 * sample_rate))):
                audio_buffer[s] += woodblock((s - s_start) / sample_rate, high=False) * 0.32
                
        # Shaker on 16ths
        if b % 2 == 1:
            for s in range(s_start, min(total_samples, s_start + int(0.04 * sample_rate))):
                audio_buffer[s] += shaker((s - s_start) / sample_rate) * 0.16

        # Triangle downbeats
        if b % 16 == 0:
            for s in range(s_start, min(total_samples, s_start + int(0.25 * sample_rate))):
                audio_buffer[s] += chime((s - s_start) / sample_rate) * 0.28

    # Smooth crossfade boundary
    fade_samples = int(0.30 * sample_rate)
    for i in range(fade_samples):
        alpha = i / fade_samples
        end_idx = total_samples - fade_samples + i
        audio_buffer[i] = audio_buffer[i] * alpha + audio_buffer[end_idx] * (1.0 - alpha)
        audio_buffer[end_idx] = audio_buffer[i]

    # Normalize
    max_val = max(abs(x) for x in audio_buffer)
    if max_val > 0.95:
        scale = 0.95 / max_val
        audio_buffer = [x * scale for x in audio_buffer]

    wav_file = wave.open(filename, "wb")
    wav_file.setnchannels(2)
    wav_file.setsampwidth(2)
    wav_file.setframerate(sample_rate)

    packed_data = []
    for sample in audio_buffer:
        int_sample = int(sample * 32767)
        left = max(-32768, min(32767, int(int_sample * 0.96)))
        right = max(-32768, min(32767, int(int_sample * 1.04)))
        packed_data.append(struct.pack("<hh", left, right))

    wav_file.writeframes(b"".join(packed_data))
    wav_file.close()
    print(f"Success! Saved {filename} ({duration_sec}s, {os.path.getsize(filename)/1024/1024:.2f} MB)")

if __name__ == "__main__":
    generate_kokiri_forest()