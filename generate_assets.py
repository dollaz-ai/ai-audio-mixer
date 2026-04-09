"""Generate synthetic impulse response and noise floor WAV files for the AI Audio Mixer."""

import os
import numpy as np
from pedalboard.io import AudioFile

SAMPLE_RATE = 44100
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def generate_ir(duration_s: float, decay_rate: float, pre_delay_samples: int = 0) -> np.ndarray:
    """Generate a synthetic impulse response using exponentially decaying noise."""
    num_samples = int(SAMPLE_RATE * duration_s)
    t = np.linspace(0, duration_s, num_samples, dtype=np.float32)
    noise = np.random.randn(num_samples).astype(np.float32)
    envelope = np.exp(-t * decay_rate).astype(np.float32)
    ir = noise * envelope

    if pre_delay_samples > 0:
        ir = np.concatenate([np.zeros(pre_delay_samples, dtype=np.float32), ir])

    # Normalize to peak 1.0
    ir = ir / np.max(np.abs(ir))
    return ir


def generate_pink_noise(duration_s: float) -> np.ndarray:
    """Generate pink noise (1/f spectrum) via FFT shaping."""
    num_samples = int(SAMPLE_RATE * duration_s)
    white = np.random.randn(num_samples).astype(np.float64)
    fft = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(num_samples, d=1.0 / SAMPLE_RATE)
    # Avoid division by zero at DC
    freqs[0] = 1.0
    fft *= 1.0 / np.sqrt(freqs)
    pink = np.fft.irfft(fft, n=num_samples).astype(np.float32)
    pink = pink / np.max(np.abs(pink))
    return pink


def generate_brown_noise(duration_s: float) -> np.ndarray:
    """Generate brown noise (1/f^2 spectrum) via FFT shaping."""
    num_samples = int(SAMPLE_RATE * duration_s)
    white = np.random.randn(num_samples).astype(np.float64)
    fft = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(num_samples, d=1.0 / SAMPLE_RATE)
    freqs[0] = 1.0
    fft *= 1.0 / freqs
    brown = np.fft.irfft(fft, n=num_samples).astype(np.float32)
    brown = brown / np.max(np.abs(brown))
    return brown


def generate_engine_noise(duration_s: float) -> np.ndarray:
    """Generate noise with extra energy in 60-300Hz (engine rumble)."""
    num_samples = int(SAMPLE_RATE * duration_s)
    white = np.random.randn(num_samples).astype(np.float64)
    fft = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(num_samples, d=1.0 / SAMPLE_RATE)
    freqs[0] = 1.0
    # Pink noise base
    fft *= 1.0 / np.sqrt(freqs)
    # Boost 60-300Hz by 6dB
    boost_mask = (freqs >= 60) & (freqs <= 300)
    fft[boost_mask] *= 2.0
    engine = np.fft.irfft(fft, n=num_samples).astype(np.float32)
    engine = engine / np.max(np.abs(engine))
    return engine


def write_wav(filename: str, audio: np.ndarray):
    """Write a mono float32 WAV file."""
    path = os.path.join(ASSETS_DIR, filename)
    # Pedalboard expects (channels, samples) shape
    data = audio.reshape(1, -1)
    with AudioFile(path, "w", samplerate=SAMPLE_RATE, num_channels=1) as f:
        f.write(data)
    print(f"  Created: {path}")


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    np.random.seed(42)  # Reproducible assets

    print("Generating impulse responses...")
    # Small room: 0.2s, moderate decay
    write_wav("ir_small_room.wav", generate_ir(0.2, 20.0))
    # Outdoor: 0.05s, very fast decay (almost dry)
    write_wav("ir_outdoor.wav", generate_ir(0.05, 80.0))
    # Car cabin: 0.12s, medium decay with 2ms pre-delay (~88 samples)
    write_wav("ir_car_cabin.wav", generate_ir(0.12, 30.0, pre_delay_samples=88))

    print("Generating noise samples...")
    # Room tone: 5s pink noise, quiet
    write_wav("noise_room_tone.wav", generate_pink_noise(5.0))
    # Outdoor: 5s brown noise (wind/traffic)
    write_wav("noise_outdoor.wav", generate_brown_noise(5.0))
    # Car: 5s engine-shaped noise
    write_wav("noise_car.wav", generate_engine_noise(5.0))

    print("Done! All assets generated in assets/")


if __name__ == "__main__":
    main()
