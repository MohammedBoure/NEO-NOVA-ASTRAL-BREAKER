"""
Procedural Audio & Dynamic Synthesizer Engine 2.0
Generates retro arcade sound effects and multi-track dynamic music in real-time
without requiring any external audio files. Includes FM synthesis, volume scaling,
and multiple music tracks (Title, Arcade, Boss, Training Dojo, Victory).
"""
import math
import struct
import random
import pygame
from src.config import SAMPLE_RATE

class SoundManager:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.enabled = True
        self.sfx_volume = 0.8
        self.music_volume = 0.65
        self.current_track = None
        
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(32)
            self.sounds = {}
            self.tracks = {}
            self._generate_all_sfx()
            self.music_channel = pygame.mixer.Channel(0)
            self._generate_all_music_tracks()
        except Exception as e:
            print(f"[Audio] Audio initialization error: {e}. Running in silent mode.")
            self.enabled = False

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0.0, min(1.0, volume))
        for snd in self.sounds.values():
            try:
                snd.set_volume(self.sfx_volume)
            except Exception:
                pass

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, volume))
        if self.enabled and self.music_channel:
            try:
                self.music_channel.set_volume(self.music_volume)
            except Exception:
                pass

    def _create_sound_from_samples(self, samples, default_vol=0.7):
        """Convert a list of floating point samples (-1.0 to 1.0) to a stereo pygame.mixer.Sound"""
        raw_bytes = bytearray()
        for s in samples:
            val = int(max(-1.0, min(1.0, s)) * 32767)
            raw_bytes.extend(struct.pack('<hh', val, val))
        snd = pygame.mixer.Sound(buffer=bytes(raw_bytes))
        snd.set_volume(default_vol * self.sfx_volume)
        return snd

    def _generate_all_sfx(self):
        if not self.enabled:
            return

        # 1. Player Laser Shoot
        def laser_samples():
            dur = 0.12
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 920 * math.exp(-t * 26.0) + 140
                env = math.exp(-t * 20.0)
                phase = (t * freq) % 1.0
                wave = 2.0 * abs(2.0 * phase - 1.0) - 1.0
                samples.append(wave * env * 0.4)
            return samples
        self.sounds['shoot'] = self._create_sound_from_samples(laser_samples(), 0.5)

        # 2. Player Heavy Shot (Titan Vulcan)
        def heavy_shot_samples():
            dur = 0.16
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 400 * math.exp(-t * 18.0) + 80
                env = math.exp(-t * 14.0)
                phase = (t * freq) % 1.0
                wave = (1.0 if phase < 0.5 else -1.0) * 0.6 + math.sin(2 * math.pi * freq * t) * 0.4
                samples.append(wave * env * 0.5)
            return samples
        self.sounds['heavy_shoot'] = self._create_sound_from_samples(heavy_shot_samples(), 0.6)

        # 3. Wave Laser (Solaris)
        def wave_laser_samples():
            dur = 0.14
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 700 + 300 * math.sin(t * 120)
                env = math.exp(-t * 15.0)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.35)
            return samples
        self.sounds['wave_laser'] = self._create_sound_from_samples(wave_laser_samples(), 0.5)

        # 4. Drone Shoot
        def drone_shoot_samples():
            dur = 0.08
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 1100 * math.exp(-t * 30.0) + 300
                env = math.exp(-t * 25.0)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.25)
            return samples
        self.sounds['drone_shoot'] = self._create_sound_from_samples(drone_shoot_samples(), 0.35)

        # 5. Enemy Shoot
        def enemy_shoot_samples():
            dur = 0.09
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 550 * math.exp(-t * 32.0) + 180
                env = math.exp(-t * 28.0)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.22)
            return samples
        self.sounds['enemy_shoot'] = self._create_sound_from_samples(enemy_shoot_samples(), 0.4)

        # 6. Small Explosion
        def small_explosion_samples():
            dur = 0.24
            n = int(SAMPLE_RATE * dur)
            samples = []
            rng = random.Random(42)
            for i in range(n):
                t = i / SAMPLE_RATE
                noise = rng.uniform(-1.0, 1.0)
                low_rumble = math.sin(2 * math.pi * (150 * (1.0 - t / dur)) * t)
                env = (1.0 - t / dur) ** 2.2
                samples.append((noise * 0.7 + low_rumble * 0.3) * env * 0.55)
            return samples
        self.sounds['small_boom'] = self._create_sound_from_samples(small_explosion_samples(), 0.6)

        # 7. Large Boss Explosion
        def big_explosion_samples():
            dur = 0.75
            n = int(SAMPLE_RATE * dur)
            samples = []
            rng = random.Random(1337)
            for i in range(n):
                t = i / SAMPLE_RATE
                noise = rng.uniform(-1.0, 1.0)
                low_rumble = math.sin(2 * math.pi * (95 * (1.0 - t / dur * 0.8)) * t)
                env = math.exp(-t * 4.2)
                samples.append((noise * 0.6 + low_rumble * 0.55) * env * 0.85)
            return samples
        self.sounds['big_boom'] = self._create_sound_from_samples(big_explosion_samples(), 0.8)

        # 8. Graze Chime (Ascending harmonic)
        def graze_samples():
            dur = 0.09
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 1500 + 600 * (t / dur)
                env = math.exp(-t * 32.0)
                wave = math.sin(2 * math.pi * freq * t) * 0.7 + math.sin(4 * math.pi * freq * t) * 0.3
                samples.append(wave * env * 0.32)
            return samples
        self.sounds['graze'] = self._create_sound_from_samples(graze_samples(), 0.45)

        # 9. Powerup Pickup (Upward arpeggio)
        def powerup_samples():
            dur = 0.20
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 650 if t < 0.06 else (980 if t < 0.13 else 1318)
                env = 1.0 - (t / dur)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.4)
            return samples
        self.sounds['powerup'] = self._create_sound_from_samples(powerup_samples(), 0.55)

        # 10. Repair / Shield Nanite Restore
        def repair_samples():
            dur = 0.22
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 523 if t < 0.07 else (659 if t < 0.14 else 784)
                env = math.exp(-t * 12.0)
                wave = math.sin(2 * math.pi * freq * t) + math.sin(4 * math.pi * freq * t) * 0.3
                samples.append(wave * env * 0.45)
            return samples
        self.sounds['repair'] = self._create_sound_from_samples(repair_samples(), 0.6)

        # 11. Nova Super Bomb Detonation
        def bomb_samples():
            dur = 1.1
            n = int(SAMPLE_RATE * dur)
            samples = []
            rng = random.Random(999)
            for i in range(n):
                t = i / SAMPLE_RATE
                noise = rng.uniform(-1.0, 1.0)
                sweep = math.sin(2 * math.pi * (320 * math.exp(-t * 2.0) + 40) * t)
                sub = math.sin(2 * math.pi * 50 * t)
                env = math.exp(-t * 2.5)
                samples.append((noise * 0.5 + sweep * 0.4 + sub * 0.4) * env * 0.9)
            return samples
        self.sounds['bomb'] = self._create_sound_from_samples(bomb_samples(), 0.85)

        # 12. Hyper Drive Activation Fanfare
        def hyper_activate_samples():
            dur = 0.45
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 400 + 1200 * (t / dur) ** 2
                env = min(1.0, t * 15.0) * (1.0 - t / dur)
                phase = (t * freq) % 1.0
                wave = math.sin(2 * math.pi * freq * t) * 0.6 + (2.0 * abs(2.0 * phase - 1.0) - 1.0) * 0.4
                samples.append(wave * env * 0.65)
            return samples
        self.sounds['hyper'] = self._create_sound_from_samples(hyper_activate_samples(), 0.75)

        # 13. Teleport Dash
        def dash_samples():
            dur = 0.16
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 1200 * math.exp(-t * 22.0) + 180
                env = math.exp(-t * 16.0)
                phase = (t * freq) % 1.0
                wave = (1.0 if phase < 0.5 else -1.0) * 0.4 + math.sin(2 * math.pi * freq * t) * 0.6
                samples.append(wave * env * 0.5)
            return samples
        self.sounds['dash'] = self._create_sound_from_samples(dash_samples(), 0.55)

        # 14. Boss Warning Siren / Alarm
        def alarm_samples():
            dur = 0.38
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 780 if int(t * 14) % 2 == 0 else 1150
                env = 0.85
                wave = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
                samples.append(wave * env * 0.35)
            return samples
        self.sounds['alarm'] = self._create_sound_from_samples(alarm_samples(), 0.65)

        # 15. Laser Charge Telegraph
        def laser_charge_samples():
            dur = 0.30
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 300 + 900 * (t / dur)
                env = min(1.0, t * 10.0)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.3)
            return samples
        self.sounds['laser_charge'] = self._create_sound_from_samples(laser_charge_samples(), 0.45)

        # 16. Player Hit / Shield Impact
        def hit_samples():
            dur = 0.16
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 220 * math.exp(-t * 18.0)
                env = math.exp(-t * 16.0)
                wave = math.sin(2 * math.pi * freq * t)
                samples.append(wave * env * 0.65)
            return samples
        self.sounds['hit'] = self._create_sound_from_samples(hit_samples(), 0.7)

        # 17. UI Move & Select
        def ui_move_samples():
            dur = 0.05
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 800
                env = math.exp(-t * 50.0)
                samples.append(math.sin(2 * math.pi * freq * t) * env * 0.3)
            return samples
        self.sounds['menu_move'] = self._create_sound_from_samples(ui_move_samples(), 0.4)

        def ui_select_samples():
            dur = 0.12
            n = int(SAMPLE_RATE * dur)
            samples = []
            for i in range(n):
                t = i / SAMPLE_RATE
                freq = 1200 if t > 0.05 else 800
                env = math.exp(-t * 25.0)
                samples.append(math.sin(2 * math.pi * freq * t) * env * 0.4)
            return samples
        self.sounds['menu_select'] = self._create_sound_from_samples(ui_select_samples(), 0.55)

    def _generate_all_music_tracks(self):
        if not self.enabled:
            return

        def note_to_freq(midi_num):
            return 440.0 * (2.0 ** ((midi_num - 69) / 12.0))

        # --- Track 1: Arcade Battle Theme ("Astral Overdrive") ---
        bpm = 132
        beat_dur = 60.0 / bpm
        sixteenth = beat_dur / 4.0
        total_beats = 32  # 8 bars
        total_dur = total_beats * beat_dur
        n_samples = int(SAMPLE_RATE * total_dur)
        arcade_samples = [0.0] * n_samples

        bass_roots = [
            41, 41, 41, 41, 41, 41, 41, 41,  # F2
            37, 37, 37, 37, 37, 37, 37, 37,  # Db2
            39, 39, 39, 39, 39, 39, 39, 39,  # Eb2
            36, 36, 36, 36, 48, 46, 44, 43   # C2 / turnaround
        ]
        arp_pattern = [0, 7, 12, 15, 12, 7, 15, 19, 0, 7, 12, 15, 12, 7, 19, 24]

        # Bass
        for step, root_note in enumerate(bass_roots):
            start_t = step * beat_dur
            freq = note_to_freq(root_note)
            step_samples = int(beat_dur * SAMPLE_RATE)
            offset = int(start_t * SAMPLE_RATE)
            for i in range(step_samples):
                idx = offset + i
                if idx >= n_samples:
                    break
                t = i / SAMPLE_RATE
                env = math.exp(-t * 3.6)
                phase = (t * freq) % 1.0
                saw = 2.0 * phase - 1.0
                sub = math.sin(2 * math.pi * (freq * 0.5) * t)
                arcade_samples[idx] += (saw * 0.35 + sub * 0.4) * env * 0.28

        # Arp Lead
        total_16ths = int(total_dur / sixteenth)
        for s in range(total_16ths):
            bar_idx = (s // 16) % 4
            root = [53, 49, 51, 48][bar_idx]
            note_offset = arp_pattern[s % len(arp_pattern)]
            freq = note_to_freq(root + note_offset)
            start_t = s * sixteenth
            offset = int(start_t * SAMPLE_RATE)
            step_samples = int(sixteenth * SAMPLE_RATE)
            for i in range(step_samples):
                idx = offset + i
                if idx >= n_samples:
                    break
                t = i / SAMPLE_RATE
                env = math.exp(-t * 16.0)
                phase = (t * freq) % 1.0
                sqr = 1.0 if phase < 0.35 else -1.0
                arcade_samples[idx] += sqr * env * 0.08

        # Drums (Kick & Snare)
        for b in range(total_beats):
            offset = int(b * beat_dur * SAMPLE_RATE)
            # Kick
            kick_samples = int(0.18 * SAMPLE_RATE)
            for i in range(kick_samples):
                idx = offset + i
                if idx >= n_samples:
                    break
                t = i / SAMPLE_RATE
                kfreq = 150 * math.exp(-t * 26.0) + 40
                env = math.exp(-t * 14.0)
                arcade_samples[idx] += math.sin(2 * math.pi * kfreq * t) * env * 0.32

            # Snare
            if b % 2 == 1:
                snare_samples = int(0.20 * SAMPLE_RATE)
                rng = random.Random(b * 101)
                for i in range(snare_samples):
                    idx = offset + i
                    if idx >= n_samples:
                        break
                    t = i / SAMPLE_RATE
                    noise = rng.uniform(-1.0, 1.0)
                    tone = math.sin(2 * math.pi * 180 * t)
                    env = math.exp(-t * 18.0)
                    arcade_samples[idx] += (noise * 0.7 + tone * 0.3) * env * 0.22

        self.tracks['arcade'] = self._create_sound_from_samples(arcade_samples, 0.7)

        # --- Track 2: Boss Battle Theme ("Dreadnought Crisis" - Fast 144 BPM Driving Cyberpunk) ---
        boss_bpm = 144
        b_beat_dur = 60.0 / boss_bpm
        b_sixteenth = b_beat_dur / 4.0
        b_total_beats = 32
        b_total_dur = b_total_beats * b_beat_dur
        b_n_samples = int(SAMPLE_RATE * b_total_dur)
        boss_samples = [0.0] * b_n_samples

        boss_bass = [
            38, 38, 38, 38, 38, 38, 41, 43,  # D2 / D2 / F2 / G2
            38, 38, 38, 38, 44, 43, 41, 40,  # D2 / Ab2 / G2 / F2 / E2
            36, 36, 36, 36, 36, 36, 39, 41,  # C2
            45, 45, 43, 43, 41, 41, 40, 39   # A2 -> down run
        ]

        for step, root_note in enumerate(boss_bass):
            start_t = step * b_beat_dur
            freq = note_to_freq(root_note)
            step_samples = int(b_beat_dur * SAMPLE_RATE)
            offset = int(start_t * SAMPLE_RATE)
            for i in range(step_samples):
                idx = offset + i
                if idx >= b_n_samples:
                    break
                t = i / SAMPLE_RATE
                env = math.exp(-t * 4.5)
                phase = (t * freq) % 1.0
                saw = 2.0 * phase - 1.0
                boss_samples[idx] += saw * env * 0.35

        # Double Kick + Fast Hi-hat
        for b in range(b_total_beats):
            offset = int(b * b_beat_dur * SAMPLE_RATE)
            # Kick on every beat + eighth note kick
            for kick_offset_t in [0.0, b_beat_dur * 0.5]:
                k_offset = int((b * b_beat_dur + kick_offset_t) * SAMPLE_RATE)
                kick_samples = int(0.14 * SAMPLE_RATE)
                for i in range(kick_samples):
                    idx = k_offset + i
                    if idx >= b_n_samples:
                        break
                    t = i / SAMPLE_RATE
                    kfreq = 180 * math.exp(-t * 30.0) + 45
                    env = math.exp(-t * 16.0)
                    boss_samples[idx] += math.sin(2 * math.pi * kfreq * t) * env * 0.30

            # Snare on 2 & 4
            if b % 2 == 1:
                snare_samples = int(0.18 * SAMPLE_RATE)
                rng = random.Random(b * 333)
                for i in range(snare_samples):
                    idx = offset + i
                    if idx >= b_n_samples:
                        break
                    t = i / SAMPLE_RATE
                    noise = rng.uniform(-1.0, 1.0)
                    env = math.exp(-t * 22.0)
                    boss_samples[idx] += noise * env * 0.28

        self.tracks['boss'] = self._create_sound_from_samples(boss_samples, 0.75)

        # --- Track 3: Training Dojo Theme ("Cyber Zen" - Chill Atmospheric Synth) ---
        dojo_bpm = 110
        d_beat_dur = 60.0 / dojo_bpm
        d_sixteenth = d_beat_dur / 4.0
        d_total_beats = 32
        d_total_dur = d_total_beats * d_beat_dur
        d_n_samples = int(SAMPLE_RATE * d_total_dur)
        dojo_samples = [0.0] * d_n_samples

        dojo_chords = [
            (57, 60, 64), # A minor
            (53, 57, 60), # F major
            (55, 59, 62), # G major
            (52, 55, 59)  # E minor
        ]

        for bar in range(4):
            chord = dojo_chords[bar]
            bar_start_t = bar * 8 * d_beat_dur
            bar_samples = int(8 * d_beat_dur * SAMPLE_RATE)
            offset = int(bar_start_t * SAMPLE_RATE)
            for i in range(bar_samples):
                idx = offset + i
                if idx >= d_n_samples:
                    break
                t = i / SAMPLE_RATE
                val = 0.0
                for n_idx, midi_n in enumerate(chord):
                    freq = note_to_freq(midi_n)
                    val += math.sin(2 * math.pi * freq * t) * 0.08
                # Smooth slow pulsing envelope
                pulse = 0.5 + 0.5 * math.sin(2 * math.pi * (1.0 / (4 * d_beat_dur)) * t)
                dojo_samples[idx] += val * pulse

        self.tracks['dojo'] = self._create_sound_from_samples(dojo_samples, 0.6)

    def play(self, sound_name):
        if not self.enabled:
            return
        snd = self.sounds.get(sound_name)
        if snd:
            snd.play()

    def start_track(self, track_name="arcade"):
        if not self.enabled:
            return
        snd = self.tracks.get(track_name)
        if snd and self.current_track != track_name:
            self.current_track = track_name
            try:
                self.music_channel.play(snd, loops=-1)
                self.music_channel.set_volume(self.music_volume)
            except Exception:
                pass

    def start_music(self):
        self.start_track("arcade")

    def stop_music(self):
        if not self.enabled:
            return
        self.current_track = None
        try:
            self.music_channel.stop()
        except Exception:
            pass
