"""Preset definitions for iPhone audio simulation."""

PRESETS = {
    "iphone_indoor": {
        "eq": {
            "low_shelf_freq": 80.0,
            "low_shelf_gain_db": -6.0,       # Gentler sub-bass cut (was -12)
            "peak_freq": 3000.0,
            "peak_gain_db": 5.5,              # Stronger presence bump (was 3)
            "peak_q": 0.8,                    # Wider Q for more natural spread
            "high_shelf_freq": 12000.0,
            "high_shelf_gain_db": -3.5,       # Less air rolloff (was -6)
            "warmth_freq": 250.0,             # Low-mid body — iPhone proximity effect
            "warmth_gain_db": 2.5,
            "warmth_q": 0.7,
        },
        "compressor": {
            "threshold_db": -25.0,            # Lower threshold — catch more (was -20)
            "ratio": 6.0,                     # Harder ratio — iPhone AGC squashes (was 4)
            "attack_ms": 2.0,                 # Faster attack (was 5)
            "release_ms": 60.0,               # Faster release for natural feel (was 100)
        },
        "reverb": {
            "ir_file": "assets/ir_small_room.wav",
            "mix": 0.20,                      # Slightly more room (was 0.15)
        },
        "noise": {
            "file": "assets/noise_room_tone.wav",
            "gain_db": -33.0,                 # More audible room tone (was -40)
        },
        "saturation": {
            "drive_db": 1.5,                  # Slightly less harsh (was 2)
        },
        "modulation": {
            "depth_db": 1.5,                  # ±1.5dB slow random drift (hand movement + AGC)
            "rate_hz": 0.5,                   # Slow — half a cycle per second max
        },
        "output": {
            "gain_db": 4.0,                   # Make up gain — iPhone AGC pushes levels up (was -1)
            "sample_rate": 44100,
        },
    },
    "iphone_outdoor": {
        "eq": {
            "low_shelf_freq": 120.0,
            "low_shelf_gain_db": -18.0,
            "peak_freq": 2500.0,
            "peak_gain_db": 2.0,
            "peak_q": 0.8,
            "high_shelf_freq": 10000.0,
            "high_shelf_gain_db": -9.0,
        },
        "compressor": {
            "threshold_db": -18.0,
            "ratio": 3.0,
            "attack_ms": 3.0,
            "release_ms": 80.0,
        },
        "reverb": {
            "ir_file": "assets/ir_outdoor.wav",
            "mix": 0.05,
        },
        "noise": {
            "file": "assets/noise_outdoor.wav",
            "gain_db": -35.0,
        },
        "saturation": {
            "drive_db": 1.5,
        },
        "output": {
            "gain_db": -1.0,
            "sample_rate": 44100,
        },
    },
    "iphone_car": {
        "eq": {
            "low_shelf_freq": 100.0,
            "low_shelf_gain_db": -8.0,
            "peak_freq": 3500.0,
            "peak_gain_db": 4.0,
            "peak_q": 1.2,
            "high_shelf_freq": 11000.0,
            "high_shelf_gain_db": -7.0,
        },
        "compressor": {
            "threshold_db": -22.0,
            "ratio": 5.0,
            "attack_ms": 4.0,
            "release_ms": 120.0,
        },
        "reverb": {
            "ir_file": "assets/ir_car_cabin.wav",
            "mix": 0.20,
        },
        "noise": {
            "file": "assets/noise_car.wav",
            "gain_db": -33.0,
        },
        "saturation": {
            "drive_db": 3.0,
        },
        "output": {
            "gain_db": -1.5,
            "sample_rate": 44100,
        },
    },
}


def get_preset(name: str) -> dict:
    if name not in PRESETS:
        available = ", ".join(PRESETS.keys())
        raise ValueError(f"Unknown preset '{name}'. Available: {available}")
    return PRESETS[name]
