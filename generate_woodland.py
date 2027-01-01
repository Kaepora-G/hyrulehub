import wave
import math
import struct
import os

def create_woodland_theme(filename="woodland-theme.wav"):
    # Audio specifications
    sample_rate = 44100
    bpm = 130
    duration_sec = 16.0
    total_samples = int(sample_rate * duration_sec) # 705,600 samples
    
    # Musical timing
    beat_duration = 60.0 / bpm  # ~0.4615 seconds per beat
    total_beats = duration_sec / beat_duration  # ~34.66 beats (roughly 8.5 bars of 4/4)
    
    # Scale: C Major / C Lydian flavor (Kokiri Forest vibes)
    # C4=60, D4=62, E4=64, F4=65, F#4=66 (Lydian color), G4=67, A4=69, B4=71, C5=72, D5=74, E5=76, G5=79, A5=81
    def midi_to_freq(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    # Instruments and voice generation helper functions
    def note(midi, t, dur, inst_type, t_abs):
        if midi == 0:
            return 0.0
        freq = midi_to_freq(midi)
        phase = 2.0 * math.pi * freq * t
        
        if inst_type == "flute":
            # Bright, chirpy folk flute / ocarina with natural breath vibrato & air noise
            vib = 1.0 + 0.015 * math.sin(2.0 * math.pi * 6.5 * t)
            # Complex wind timbre with mild overtones
            wave_val = (
                0.65 * math.sin(phase * vib) +
                0.22 * math.sin(phase * 2 * vib) +
                0.08 * math.sin(phase * 3 * vib) +
                0.04 * math.sin(phase * 4 * vib)
            )
            # Breath noise (high frequency flutter)
            noise = (math.sin(phase * 12.3) * 0.02) * math.sin(phase)
            # Envelope (soft attack, sustained, slight ornament transient)
            atk = min(1.0, t / 0.035)
            dec = 1.0 - math.exp(-t / 0.01)
            rel = max(0.0, 1.0 - (t - dur + 0.04) / 0.04) if t > dur - 0.04 else 1.0
            return (wave_val + noise) * atk * rel * 0.28
            
        elif inst_type == "marimba":
            # Percussive, hollow wooden mallet
            # Fast attack, natural exponential decay, wooden overtones (1:3.01:5.8:8.2)
            env = math.exp(-t / 0.12) if t < dur else math.exp(-t / 0.12) * max(0.0, 1.0 - (t - dur)/0.02)
            wave_val = (
                0.70 * math.sin(phase) +
                0.24 * math.sin(phase * 3.01) +
                0.12 * math.sin(phase * 5.8) +
                0.06 * math.sin(phase * 8.2)
            )
            return wave_val * env * 0.20
            
        elif inst_type == "bass":
            # Bouncy, pluck acoustic/upright wood bass with fast pluck decay
            env = math.exp(-t / 0.18) * max(0.0, 1.0 - (t - dur)/0.04)
            wave_val = (
                0.80 * math.sin(phase) +
                0.35 * math.sin(phase * 2) +
                0.10 * math.sin(phase * 3)
            )
            return wave_val * env * 0.35
            
        elif inst_type == "glock":
            # Shimmering crystal bells / glockenspiel
            env = math.exp(-t / 0.08)
            wave_val = (
                0.75 * math.sin(phase) +
                0.35 * math.sin(phase * 2.01) +
                0.20 * math.sin(phase * 3.98)
            )
            return wave_val * env * 0.12
            
        return 0.0

    # Percussion generators
    def woodblock(t, is_high=True):
        f = 1200 if is_high else 750
        env = math.exp(-t / 0.025)
        return math.sin(2.0 * math.pi * f * t + 0.3 * math.sin(2.0 * math.pi * f * 2.1 * t)) * env * 0.14

    def shaker(t):
        # High-pass filtered burst
        env = math.exp(-t / 0.03)
        noise = math.sin(t * 12345.6) * math.sin(t * 23456.7)
        return noise * env * 0.07

    def chime(t):
        env = math.exp(-t / 0.25)
        # Metallic overtone cluster
        val = sum(math.sin(2.0 * math.pi * f * t) for f in [2100, 2640, 3180, 4220]) / 4.0
        return val * env * 0.06

    # Score definition (notes in [pitch, beat_start, beat_duration])
    melody_score = [
        # Phrase 1: Playful bouncy theme hook (bars 1-2)
        [72, 0.0, 0.5], [74, 0.5, 0.5], [76, 1.0, 0.75], [72, 1.75, 0.25],
        [76, 2.0, 0.5], [79, 2.5, 0.5], [76, 3.0, 0.75], [74, 3.75, 0.25],
        [72, 4.0, 0.5], [74, 4.5, 0.5], [76, 5.0, 0.75], [72, 5.75, 0.25],
        [67, 6.0, 0.5], [69, 6.5, 0.5], [72, 7.0, 1.0],
        # Phrase 2: Triplet/staccato dance pattern (bars 3-4)
        [74, 8.0, 0.5], [76, 8.5, 0.5], [77, 9.0, 0.5], [79, 9.5, 0.5],
        [81, 10.0, 0.5], [79, 10.5, 0.5], [76, 11.0, 0.75], [74, 11.75, 0.25],
        [72, 12.0, 0.5], [74, 12.5, 0.5], [76, 13.0, 0.5], [79, 13.5, 0.5],
        [84, 14.0, 0.75], [81, 14.75, 0.25], [79, 15.0, 1.0],
        # Phrase 3: Woodwind skipping counterpoint (bars 5-6)
        [76, 16.0, 0.5], [79, 16.5, 0.5], [81, 17.0, 0.5], [84, 17.5, 0.5],
        [83, 18.0, 0.5], [79, 18.5, 0.5], [76, 19.0, 1.0],
        [74, 20.0, 0.5], [77, 20.5, 0.5], [79, 21.0, 0.5], [81, 21.5, 0.5],
        [79, 22.0, 0.5], [76, 22.5, 0.5], [74, 23.0, 1.0],
        # Phrase 4: Bouncy climb & turnaround (bars 7-8)
        [72, 24.0, 0.5], [74, 24.5, 0.5], [76, 25.0, 0.5], [72, 25.5, 0.5],
        [79, 26.0, 0.5], [76, 26.5, 0.5], [81, 27.0, 0.5], [79, 27.5, 0.5],
        [84, 28.0, 0.5], [83, 28.5, 0.5], [81, 29.0, 0.5], [79, 29.5, 0.5],
        [77, 30.0, 0.5], [76, 30.5, 0.5], [74, 31.0, 0.5], [72, 31.5, 0.5],
        # Turnaround phrase to seamless loop
        [74, 32.0, 0.5], [76, 32.5, 0.5], [79, 33.0, 0.5], [81, 33.5, 0.5],
        [79, 34.0, 0.6], [74, 34.6, 0.4]
    ]

    # Marimba Chord Syncopations (Roots, 3rds, 5ths bouncing rhythm)
    marimba_score = []
    chords = [
        # Bar 1-2: C Maj -> G Maj -> C Maj
        (0, [48, 52, 55]), (1.5, [48, 52, 55]), (2, [50, 55, 59]), (3.5, [50, 55, 59]),
        (4, [48, 52, 55]), (5.5, [48, 52, 55]), (6, [50, 55, 59]), (7.5, [50, 55, 59]),
        # Bar 3-4: F Maj -> C Maj -> G Maj
        (8, [45, 48, 52]), (9.5, [45, 48, 52]), (10, [48, 52, 55]), (11.5, [48, 52, 55]),
        (12, [50, 55, 59]), (13.5, [50, 55, 59]), (14, [48, 52, 55]), (15.5, [48, 52, 55]),
        # Bar 5-6: Am -> Em -> F -> C
        (16, [45, 48, 52]), (17.5, [45, 48, 52]), (18, [43, 47, 50]), (19.5, [43, 47, 50]),
        (20, [45, 48, 52]), (21.5, [45, 48, 52]), (22, [48, 52, 55]), (23.5, [48, 52, 55]),
        # Bar 7-8: F -> G -> C -> G
        (24, [45, 48, 52]), (25.5, [45, 48, 52]), (26, [50, 55, 59]), (27.5, [50, 55, 59]),
        (28, [48, 52, 55]), (29.5, [48, 52, 55]), (30, [50, 55, 59]), (31.5, [50, 55, 59]),
        # Final loop turn
        (32, [48, 52, 55]), (33.5, [48, 52, 55]), (34, [50, 55, 59]), (34.5, [50, 55, 59])
    ]
    for beat_pos, notes in chords:
        for n in notes:
            marimba_score.append([n, beat_pos, 0.4])

    # Bouncy Bass (Walking/hopping root-fifth Kokiri bassline)
    bass_score = []
    bass_pattern = [
        # Bar 1-2
        (0.0, 36), (0.5, 43), (1.0, 36), (1.5, 43), (2.0, 38), (2.5, 45), (3.0, 38), (3.5, 45),
        (4.0, 36), (4.5, 43), (5.0, 36), (5.5, 43), (6.0, 38), (6.5, 45), (7.0, 36), (7.5, 43),
        # Bar 3-4
        (8.0, 41), (8.5, 48), (9.0, 41), (9.5, 48), (10.0, 36), (10.5, 43), (11.0, 36), (11.5, 43),
        (12.0, 38), (12.5, 45), (13.0, 38), (13.5, 45), (14.0, 36), (14.5, 43), (15.0, 36), (15.5, 43),
        # Bar 5-6
        (16.0, 33), (16.5, 40), (17.0, 33), (17.5, 40), (18.0, 31), (18.5, 38), (19.0, 31), (19.5, 38),
        (20.0, 41), (20.5, 48), (21.0, 41), (21.5, 48), (22.0, 36), (22.5, 43), (23.0, 36), (23.5, 43),
        # Bar 7-8
        (24.0, 41), (24.5, 48), (25.0, 41), (25.5, 48), (26.0, 38), (26.5, 45), (27.0, 38), (27.5, 45),
        (28.0, 36), (28.5, 43), (29.0, 36), (29.5, 43), (30.0, 38), (30.5, 45), (31.0, 36), (31.5, 43),
        # Turnaround
        (32.0, 36), (32.5, 43), (33.0, 38), (33.5, 45), (34.0, 36), (34.5, 43)
    ]
    for b_pos, pitch in bass_pattern:
        bass_score.append([pitch, b_pos, 0.35])

    # Glockenspiel counter-melody highlights
    glock_score = [
        [79, 2.0, 0.4], [84, 2.5, 0.4], [86, 3.0, 0.4],
        [88, 6.0, 0.4], [91, 6.5, 0.4], [88, 7.0, 0.4],
        [79, 10.0, 0.4], [84, 10.5, 0.4], [86, 11.0, 0.4],
        [88, 14.0, 0.4], [91, 14.5, 0.4], [96, 15.0, 0.5],
        [88, 18.0, 0.4], [86, 18.5, 0.4], [84, 19.0, 0.4],
        [83, 26.0, 0.4], [81, 26.5, 0.4], [79, 27.0, 0.4],
        [84, 30.0, 0.4], [86, 30.5, 0.4], [88, 31.0, 0.4]
    ]

    print("Synthesizing Kokiri Forest-style woodland theme (16.0s, 130 BPM)...")
    
    # Render loop into audio buffer
    raw_audio = [0.0] * total_samples
    
    # Process instruments into sample array
    for score, inst_type in [(melody_score, "flute"), (marimba_score, "marimba"), (bass_score, "bass"), (glock_score, "glock")]:
        for pitch, b_start, b_dur in score:
            t_start = b_start * beat_duration
            t_end = t_start + (b_dur * beat_duration)
            s_start = max(0, int(t_start * sample_rate))
            s_end = min(total_samples, int(t_end * sample_rate))
            
            for s in range(s_start, s_end):
                t = (s / sample_rate) - t_start
                val = note(pitch, t, b_dur * beat_duration, inst_type, s / sample_rate)
                raw_audio[s] += val

    # Add Forest Percussion track
    for b in range(int(total_beats * 2)): # eighth note grid
        b_pos = b * 0.5
        t_start = b_pos * beat_duration
        s_start = int(t_start * sample_rate)
        if s_start >= total_samples:
            break
            
        # Downbeat chime on bars (every 4 beats)
        if b % 8 == 0:
            for s in range(s_start, min(total_samples, s_start + int(0.5 * sample_rate))):
                raw_audio[s] += chime((s - s_start) / sample_rate) * 0.4
        
        # High and low woodblocks (Kokiri tick-tock groove)
        if b % 2 == 0: # on beat
            for s in range(s_start, min(total_samples, s_start + int(0.1 * sample_rate))):
                raw_audio[s] += woodblock((s - s_start) / sample_rate, is_high=True)
        else: # offbeat
            for s in range(s_start, min(total_samples, s_start + int(0.1 * sample_rate))):
                raw_audio[s] += woodblock((s - s_start) / sample_rate, is_high=False)
                
        # Shaker on 16th syncopations
        if b % 1 == 0:
            for s in range(s_start, min(total_samples, s_start + int(0.08 * sample_rate))):
                raw_audio[s] += shaker((s - s_start) / sample_rate) * 0.45

    # Apply 300ms smooth looping crossfade at the boundary
    fade_samples = int(0.3 * sample_rate)
    for i in range(fade_samples):
        alpha = i / fade_samples
        # Blend the very end smoothly into the beginning
        end_idx = total_samples - fade_samples + i
        raw_audio[i] = raw_audio[i] * alpha + raw_audio[end_idx] * (1.0 - alpha)
        raw_audio[end_idx] = raw_audio[i]

    # Convert to 16-bit Stereo PCM
    wav_file = wave.open(filename, "wb")
    wav_file.setnchannels(2)  # Stereo
    wav_file.setsampwidth(2)  # 16-bit PCM
    wav_file.setframerate(sample_rate)

    packed_data = []
    for sample in raw_audio:
        # Soft limiter / clipping protection
        sample = max(-0.98, min(0.98, sample))
        int_sample = int(sample * 32767)
        # Stereo duplication with subtle panning delay
        packed_data.append(struct.pack("<hh", int_sample, int_sample))

    wav_file.writeframes(b"".join(packed_data))
    wav_file.close()
    print(f"Success! Saved: {os.path.abspath(filename)}")
    print(f"Size: {os.path.getsize(filename) / (1024*1024):.2f} MB, Duration: {duration_sec}s, 44.1kHz Stereo")

if __name__ == "__main__":
    create_woodland_theme()