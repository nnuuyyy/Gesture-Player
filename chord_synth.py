import numpy as np
import pygame
import time
import threading

class ChordSynthesizer:
    """
    Advanced Polyphonic Audio Engine:
    - 4 Sound Presets: HEAVY_METAL, CLEAN_GUITAR, CYBER_SYNTH, JAZZ_ORGAN.
    - Whammy Bar / Pitch Bend Modulation.
    - Drum Beat Metronome Generator (Kick, Snare, Hi-Hat).
    - Chord Looper Engine (Record & Loop Playback).
    """
    NOTE_FREQS = {
        'C': 261.63,
        'D': 293.66,
        'E': 329.63,
        'F': 349.23,
        'G': 392.00,
        'A': 440.00,
        'B': 493.88
    }

    CHORD_INTERVALS = {
        'Major': [0, 4, 7],
        'Minor': [0, 3, 7],
        '7th': [0, 4, 7, 10],
        'Maj7': [0, 4, 7, 11],
        'Min7': [0, 3, 7, 10]
    }

    PRESETS = ['HEAVY_METAL', 'CLEAN_GUITAR', 'CYBER_SYNTH', 'JAZZ_ORGAN']

    def __init__(self, sample_rate=44100, preset='HEAVY_METAL'):
        self.sample_rate = sample_rate
        self.preset = preset
        self.active_chord = None
        self.current_sound = None

        # Initialize Pygame Mixer with 4 channels
        pygame.mixer.pre_init(frequency=self.sample_rate, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(8)

        self.ch_chord = pygame.mixer.Channel(0)  # Main Chord Channel
        self.ch_drum = pygame.mixer.Channel(1)   # Drum Beat Channel
        self.ch_loop = pygame.mixer.Channel(2)   # Looper Channel

        # Drum Machine State
        self.beat_enabled = False
        self.bpm = 110
        self.drum_sound = None

        # Looper State ('OFF', 'RECORDING', 'PLAYING')
        self.looper_state = 'OFF'
        self.loop_events = []
        self.rec_start_time = None
        self.loop_thread = None
        self.stop_loop_flag = False

    def set_preset(self, preset_name):
        """Sets sound FX preset profile."""
        if preset_name in self.PRESETS:
            self.preset = preset_name
            self.active_chord = None

    def cycle_preset(self):
        """Cycles to the next preset."""
        idx = (self.PRESETS.index(self.preset) + 1) % len(self.PRESETS)
        self.set_preset(self.PRESETS[idx])
        return self.preset

    def _semitone_to_freq(self, base_freq, semitones):
        return base_freq * (2.0 ** (semitones / 12.0))

    # =========================================================================
    # WAVEFORM GENERATORS FOR SOUND PRESETS
    # =========================================================================
    def _generate_heavy_metal_wave(self, freqs, duration=2.5, drive=6.5):
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed = np.zeros(len(t))

        for f in freqs:
            fund = np.sin(2 * np.pi * f * t)
            h2 = 0.65 * np.sin(2 * np.pi * (f * 2) * t)
            h3 = 0.45 * np.sin(2 * np.pi * (f * 3) * t)
            h4 = 0.25 * np.sin(2 * np.pi * (f * 4) * t)
            mixed += (fund + h2 + h3 + h4)

        distorted = np.tanh(drive * mixed)

        # Cabinet speaker low-pass filter
        alpha = 0.35
        filtered = np.zeros_like(distorted)
        prev = 0.0
        for i in range(len(distorted)):
            prev = prev + alpha * (distorted[i] - prev)
            filtered[i] = prev

        # Envelope
        env = np.linspace(1.0, 0.4, len(t))
        return filtered * env

    def _generate_clean_guitar_wave(self, freqs, duration=2.5):
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed = np.zeros(len(t))

        for f in freqs:
            fund = np.sin(2 * np.pi * f * t)
            h2 = 0.4 * np.sin(2 * np.pi * (f * 2) * t)
            mixed += (fund + h2)

        # Natural acoustic decay
        env = np.exp(-3.5 * t)
        return mixed * env

    def _generate_cyber_synth_wave(self, freqs, duration=2.5):
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed = np.zeros(len(t))

        for f in freqs:
            # Sawtooth wave approximation
            saw = 2.0 * (t * f - np.floor(0.5 + t * f))
            mixed += saw

        env = np.exp(-1.5 * t)
        return mixed * env

    def _generate_jazz_organ_wave(self, freqs, duration=2.5):
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed = np.zeros(len(t))

        for f in freqs:
            fund = np.sin(2 * np.pi * f * t)
            sub = 0.5 * np.sin(2 * np.pi * (f * 0.5) * t)
            h2 = 0.3 * np.sin(2 * np.pi * (f * 2) * t)
            mixed += (fund + sub + h2)

        return mixed

    # =========================================================================
    # CHORD PLAYBACK WITH WHAMMY & OCTAVE SHIFT
    # =========================================================================
    def play_chord(self, root_note, chord_type, octave_shift=0, whammy_bend=0.0):
        """
        Plays chord with active preset, optional octave shift (-1, 0, +1), and whammy bend.
        """
        chord_id = f"{root_note}_{chord_type}_{octave_shift}_{whammy_bend:.2f}_{self.preset}"

        if self.active_chord == chord_id and self.ch_chord.get_busy():
            return

        if root_note not in self.NOTE_FREQS or chord_type not in self.CHORD_INTERVALS:
            self.stop()
            return

        # Handle Recording in Looper
        if self.looper_state == 'RECORDING':
            self.loop_events.append((time.time() - self.rec_start_time, root_note, chord_type, octave_shift))

        base_freq = self.NOTE_FREQS[root_note] * (2.0 ** octave_shift)
        intervals = self.CHORD_INTERVALS[chord_type]

        # Apply Whammy Pitch Bend modulation
        freqs = [self._semitone_to_freq(base_freq, inv) * (2.0 ** (whammy_bend / 12.0)) for inv in intervals]

        duration = 2.5
        if self.preset == 'HEAVY_METAL':
            wave = self._generate_heavy_metal_wave(freqs, duration)
        elif self.preset == 'CLEAN_GUITAR':
            wave = self._generate_clean_guitar_wave(freqs, duration)
        elif self.preset == 'CYBER_SYNTH':
            wave = self._generate_cyber_synth_wave(freqs, duration)
        else:
            wave = self._generate_jazz_organ_wave(freqs, duration)

        max_val = np.max(np.abs(wave))
        if max_val > 0:
            wave = (wave / max_val) * 0.75

        audio_int16 = (wave * 32767).astype(np.int16)
        stereo_audio = np.column_stack((audio_int16, audio_int16))

        sound = pygame.sndarray.make_sound(stereo_audio)

        self.stop()
        self.ch_chord.play(sound, loops=-1)
        self.active_chord = chord_id
        self.current_sound = sound

    def stop(self):
        """Stops main chord sound."""
        if self.ch_chord:
            self.ch_chord.stop()
        self.active_chord = None

    # =========================================================================
    # DRUM BEAT SYNTHESIZER
    # =========================================================================
    def toggle_drum_beat(self, enabled=None):
        """Toggles drum beat backing track ON/OFF."""
        if enabled is None:
            self.beat_enabled = not self.beat_enabled
        else:
            self.beat_enabled = enabled

        if self.beat_enabled:
            self._start_drum_loop()
        else:
            self.ch_drum.stop()

    def set_bpm(self, bpm):
        """Sets drum beat BPM (80-180)."""
        self.bpm = max(60, min(200, bpm))
        if self.beat_enabled:
            self._start_drum_loop()

    def _start_drum_loop(self):
        """Generates a 1-bar synth drum rhythm (Kick, Snare, Hi-Hat) buffer."""
        beat_dur = 60.0 / self.bpm
        bar_dur = beat_dur * 4
        num_samples = int(self.sample_rate * bar_dur)
        t = np.linspace(0, bar_dur, num_samples, False)

        drum_wave = np.zeros(num_samples)

        # Kick drum on beat 1 & 3
        for beat_idx in [0, 2]:
            st = int(beat_idx * beat_dur * self.sample_rate)
            len_k = int(0.15 * self.sample_rate)
            if st + len_k < num_samples:
                tk = np.linspace(0, 0.15, len_k, False)
                kick = np.sin(2 * np.pi * (100 * np.exp(-25 * tk)) * tk) * np.exp(-15 * tk)
                drum_wave[st:st+len_k] += kick * 0.8

        # Snare drum on beat 2 & 4
        for beat_idx in [1, 3]:
            st = int(beat_idx * beat_dur * self.sample_rate)
            len_s = int(0.15 * self.sample_rate)
            if st + len_s < num_samples:
                noise = np.random.uniform(-1, 1, len_s) * np.exp(-20 * np.linspace(0, 0.15, len_s))
                drum_wave[st:st+len_s] += noise * 0.5

        # Hi-hat on 8th notes
        for beat_idx in np.arange(0, 4, 0.5):
            st = int(beat_idx * beat_dur * self.sample_rate)
            len_h = int(0.04 * self.sample_rate)
            if st + len_h < num_samples:
                hat = np.random.uniform(-0.5, 0.5, len_h) * np.exp(-40 * np.linspace(0, 0.04, len_h))
                drum_wave[st:st+len_h] += hat * 0.3

        max_val = np.max(np.abs(drum_wave))
        if max_val > 0:
            drum_wave = (drum_wave / max_val) * 0.6

        int16_wave = (drum_wave * 32767).astype(np.int16)
        stereo_drum = np.column_stack((int16_wave, int16_wave))
        self.drum_sound = pygame.sndarray.make_sound(stereo_drum)

        self.ch_drum.play(self.drum_sound, loops=-1)

    # =========================================================================
    # CHORD LOOPER SYSTEM
    # =========================================================================
    def toggle_looper(self):
        """Cycles Looper state: OFF -> RECORDING -> PLAYING -> OFF."""
        if self.looper_state == 'OFF':
            self.looper_state = 'RECORDING'
            self.loop_events = []
            self.rec_start_time = time.time()
        elif self.looper_state == 'RECORDING':
            self.looper_state = 'PLAYING'
            self.stop_loop_flag = False
            self.loop_thread = threading.Thread(target=self._run_looper_playback, daemon=True)
            self.loop_thread.start()
        else:
            self.looper_state = 'OFF'
            self.stop_loop_flag = True
            self.ch_loop.stop()

        return self.looper_state

    def _run_looper_playback(self):
        """Thread worker playing recorded loop sequence on channel 2."""
        if not self.loop_events:
            return

        loop_duration = max(2.0, time.time() - self.rec_start_time)

        while not self.stop_loop_flag and self.looper_state == 'PLAYING':
            start_t = time.time()
            for evt in self.loop_events:
                if self.stop_loop_flag:
                    break
                t_offset, root, ctype, oct_shift = evt
                # Wait until timestamp
                while time.time() - start_t < t_offset:
                    if self.stop_loop_flag:
                        break
                    time.sleep(0.01)

                # Play chord on loop channel
                base_freq = self.NOTE_FREQS[root] * (2.0 ** oct_shift)
                freqs = [self._semitone_to_freq(base_freq, inv) for inv in self.CHORD_INTERVALS[ctype]]
                wave = self._generate_heavy_metal_wave(freqs, 1.5)
                audio_int16 = ((wave / np.max(np.abs(wave))) * 0.5 * 32767).astype(np.int16)
                sound = pygame.sndarray.make_sound(np.column_stack((audio_int16, audio_int16)))
                self.ch_loop.play(sound)

            # Wait out loop duration
            while time.time() - start_t < loop_duration:
                if self.stop_loop_flag:
                    break
                time.sleep(0.02)
