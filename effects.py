"""Audio effects chain using Spotify's Pedalboard."""

import os
import numpy as np
from pedalboard import (
    Pedalboard,
    Compressor,
    Convolution,
    Distortion,
    Gain,
    HighShelfFilter,
    Limiter,
    LowShelfFilter,
    PeakFilter,
)
from pedalboard.io import AudioFile


def build_chain(preset: dict, base_dir: str = ".") -> Pedalboard:
    """Build a Pedalboard effects chain from a preset configuration."""
    eq = preset["eq"]
    comp = preset["compressor"]
    rev = preset["reverb"]
    sat = preset["saturation"]
    out = preset["output"]

    ir_path = os.path.join(base_dir, rev["ir_file"])

    effects = [
        # EQ shaping — iPhone mic frequency response
        LowShelfFilter(
            cutoff_frequency_hz=eq["low_shelf_freq"],
            gain_db=eq["low_shelf_gain_db"],
        ),
        PeakFilter(
            cutoff_frequency_hz=eq["peak_freq"],
            gain_db=eq["peak_gain_db"],
            q=eq["peak_q"],
        ),
        # Low-mid warmth — proximity effect from close iPhone mic
        PeakFilter(
            cutoff_frequency_hz=eq.get("warmth_freq", 250.0),
            gain_db=eq.get("warmth_gain_db", 0.0),
            q=eq.get("warmth_q", 0.7),
        ),
        HighShelfFilter(
            cutoff_frequency_hz=eq["high_shelf_freq"],
            gain_db=eq["high_shelf_gain_db"],
        ),
        # Light compression — iPhone AGC simulation
        Compressor(
            threshold_db=comp["threshold_db"],
            ratio=comp["ratio"],
            attack_ms=comp["attack_ms"],
            release_ms=comp["release_ms"],
        ),
        # Micro room reverb via convolution
        Convolution(ir_path, mix=rev["mix"]),
        # Soft saturation — slight iPhone mic clipping
        Distortion(drive_db=sat["drive_db"]),
        # Output level + limiter to prevent clipping
        Gain(gain_db=out["gain_db"]),
        Limiter(threshold_db=-1.0, release_ms=50.0),
    ]

    return Pedalboard(effects)


def process_audio(
    audio: np.ndarray,
    sample_rate: float,
    preset: dict,
    base_dir: str = ".",
) -> tuple[np.ndarray, int]:
    """Process audio through the iPhone simulation effects chain.

    Args:
        audio: Input audio array, shape (channels, samples)
        sample_rate: Input sample rate
        preset: Preset configuration dict
        base_dir: Base directory for resolving asset paths

    Returns:
        Tuple of (processed audio array, target sample rate)
    """
    board = build_chain(preset, base_dir)

    # Run through effects chain
    processed = board(audio, sample_rate)

    num_channels = processed.shape[0]
    num_samples = processed.shape[1]
    duration_s = num_samples / sample_rate

    # --- Subtle random gain modulation (hand movement + AGC hunting) ---
    mod_cfg = preset.get("modulation", {})
    mod_depth_db = mod_cfg.get("depth_db", 1.5)
    mod_rate_hz = mod_cfg.get("rate_hz", 0.5)  # Slow drift

    if mod_depth_db > 0:
        # Generate smooth random gain curve using filtered noise
        # Low-frequency random walk, not a periodic LFO
        t = np.linspace(0, duration_s, num_samples, dtype=np.float32)
        # Sum a few slow random sinusoids for organic movement
        np.random.seed(None)  # Different every run
        mod_signal = np.zeros(num_samples, dtype=np.float32)
        for _ in range(5):
            freq = np.random.uniform(0.1, mod_rate_hz * 2)
            phase = np.random.uniform(0, 2 * np.pi)
            mod_signal += np.sin(2 * np.pi * freq * t + phase)
        mod_signal /= 5.0  # Normalize to roughly [-1, 1]
        # Convert to gain multiplier (e.g., ±1.5dB)
        gain_mod = 10 ** (mod_signal * mod_depth_db / 20.0)
        processed = processed * gain_mod[np.newaxis, :]

    # --- Modulated noise floor (not a static loop) ---
    noise_cfg = preset["noise"]
    noise_path = os.path.join(base_dir, noise_cfg["file"])
    with AudioFile(noise_path) as nf:
        noise = nf.read(nf.frames)

    # Loop noise to match length
    reps = (num_samples // noise.shape[1]) + 1
    noise_looped = np.tile(noise, (1, reps))[:, :num_samples]

    # Match channel count
    if noise_looped.shape[0] < num_channels:
        noise_looped = np.tile(noise_looped, (num_channels, 1))

    # Modulate noise amplitude slowly (simulates HVAC cycling, ambient shifts)
    noise_mod = np.zeros(num_samples, dtype=np.float32)
    for _ in range(3):
        freq = np.random.uniform(0.05, 0.3)
        phase = np.random.uniform(0, 2 * np.pi)
        t = np.linspace(0, duration_s, num_samples, dtype=np.float32)
        noise_mod += np.sin(2 * np.pi * freq * t + phase)
    noise_mod = 1.0 + 0.3 * (noise_mod / 3.0)  # Vary amplitude ±30%

    noise_gain = 10 ** (noise_cfg["gain_db"] / 20.0)
    processed = processed + noise_looped * noise_gain * noise_mod[np.newaxis, :]

    # Clip to prevent overs
    processed = np.clip(processed, -1.0, 1.0)

    target_sr = preset["output"]["sample_rate"]
    return processed, target_sr
