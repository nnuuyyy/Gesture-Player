import numpy as np
import pygame

class ChordSynthesizer:
    """
    Polyphonic audio synthesizer using Pygame Mixer & NumPy.
    Supports Electric Guitar Distortion mode and Clean Piano/Synth mode.
    """
    # Base frequencies for octave 4 notes (Hz)
    NOTE_FREQS = {
        'C': 261.63,
        'D': 293.66,
        'E': 329.63,
        'F': 349.23,
        'G': 392.00,
        'A': 440.00,
        'B': 493.88
    }

    # Semitone offsets for chord qualities
    CHORD_INTERVALS = {
        'Major': [0, 4, 7],           # Root, Maj 3rd, Perf 5th
        'Minor': [0, 3, 7],           # Root, Min 3rd, Perf 5th
        '7th': [0, 4, 7, 10],         # Root, Maj 3rd, Perf 5th, Min 7th
        'Maj7': [0, 4, 7, 11],        # Root, Maj 3rd, Perf 5th, Maj 7th
        'Min7': [0, 3, 7, 10]         # Root, Min 3rd, Perf 5th, Min 7th
    }

    def __init__(self, sample_rate=44100, mode='GUITAR'):
        self.sample_rate = sample_rate
        self.mode = mode # 'GUITAR' or 'PIANO'
        self.active_chord = None
        self.current_sound = None
        self.channel = None

        # Initialize pygame mixer
        pygame.mixer.pre_init(frequency=self.sample_rate, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        self.channel = pygame.mixer.Channel(0)

    def set_sound_mode(self, mode):
        """Switches between 'GUITAR' and 'PIANO' sound profiles."""
        if mode in ['GUITAR', 'PIANO']:
            self.mode = mode
            self.active_chord = None # Reset current chord to re-render wave

    def _semitone_to_freq(self, base_freq, semitones):
        """Calculates frequency after adding semitone interval."""
        return base_freq * (2.0 ** (semitones / 12.0))

    def _generate_guitar_distortion_wave(self, freqs, duration=2.5, drive=5.5):
        """
        Generates heavy rock guitar distortion using soft-clipping tanh overdrive
        and cabinet speaker low-pass filtering.
        """
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed_wave = np.zeros(len(t))

        # Combine guitar string harmonics for each note
        for f in freqs:
            # Sawtooth-like rich string harmonic series
            fundamental = np.sin(2 * np.pi * f * t)
            h2 = 0.6 * np.sin(2 * np.pi * (f * 2) * t)
            h3 = 0.4 * np.sin(2 * np.pi * (f * 3) * t)
            h4 = 0.25 * np.sin(2 * np.pi * (f * 4) * t)
            mixed_wave += (fundamental + h2 + h3 + h4)

        # Overdrive distortion using hyperbolic tangent (tube amp saturation)
        distorted = np.tanh(drive * mixed_wave)

        # Guitar Cabinet Speaker Low-Pass Filter (~3.5 kHz roll-off)
        alpha = 0.35
        filtered = np.zeros_like(distorted)
        prev = 0.0
        for i in range(len(distorted)):
            prev = prev + alpha * (distorted[i] - prev)
            filtered[i] = prev

        # ADSR Envelope (Fast attack, natural guitar decay)
        num_samples = len(t)
        attack_len = int(self.sample_rate * 0.02)   # 20ms attack
        release_len = int(self.sample_rate * 0.5)   # 500ms release

        envelope = np.ones(num_samples)
        if num_samples > attack_len:
            envelope[:attack_len] = np.linspace(0, 1, attack_len)
        if num_samples > release_len:
            envelope[-release_len:] = np.linspace(1, 0, release_len)

        final_wave = filtered * envelope

        # Normalize audio volume
        max_val = np.max(np.abs(final_wave))
        if max_val > 0:
            final_wave = (final_wave / max_val) * 0.75

        return final_wave

    def _generate_piano_wave(self, freqs, duration=2.5):
        """Generates warm clean organ/piano waveform."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        mixed_wave = np.zeros(len(t))

        for f in freqs:
            fundamental = np.sin(2 * np.pi * f * t)
            h2 = 0.35 * np.sin(2 * np.pi * (f * 2) * t)
            h3 = 0.15 * np.sin(2 * np.pi * (f * 3) * t)
            mixed_wave += (fundamental + h2 + h3)

        num_samples = len(t)
        attack_len = int(self.sample_rate * 0.05)
        release_len = int(self.sample_rate * 0.4)

        envelope = np.ones(num_samples)
        if num_samples > attack_len:
            envelope[:attack_len] = np.linspace(0, 1, attack_len)
        if num_samples > release_len:
            envelope[-release_len:] = np.linspace(1, 0, release_len)

        final_wave = mixed_wave * envelope
        max_val = np.max(np.abs(final_wave))
        if max_val > 0:
            final_wave = (final_wave / max_val) * 0.70

        return final_wave

    def play_chord(self, root_note, chord_type):
        """Plays polyphonic chord with active sound profile (GUITAR / PIANO)."""
        chord_id = f"{root_note}_{chord_type}_{self.mode}"

        if self.active_chord == chord_id and self.channel and self.channel.get_busy():
            return

        if root_note not in self.NOTE_FREQS or chord_type not in self.CHORD_INTERVALS:
            self.stop()
            return

        base_freq = self.NOTE_FREQS[root_note]
        intervals = self.CHORD_INTERVALS[chord_type]
        freqs = [self._semitone_to_freq(base_freq, inv) for inv in intervals]

        # Generate audio wave based on selected mode
        if self.mode == 'GUITAR':
            mixed_wave = self._generate_guitar_distortion_wave(freqs)
        else:
            mixed_wave = self._generate_piano_wave(freqs)

        # Convert float wave (-1.0 to 1.0) to 16-bit stereo PCM
        audio_int16 = (mixed_wave * 32767).astype(np.int16)
        stereo_audio = np.column_stack((audio_int16, audio_int16))

        # Convert to pygame sound object
        sound = pygame.sndarray.make_sound(stereo_audio)

        self.stop()
        self.channel.play(sound, loops=-1)
        self.active_chord = chord_id
        self.current_sound = sound

    def stop(self):
        """Stops audio playback."""
        if self.channel:
            self.channel.stop()
        self.active_chord = None
        self.current_sound = None
