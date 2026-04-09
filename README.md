# AI Audio Mixer

Make AI-generated video audio sound like it was actually recorded on an iPhone.

AI-generated UGC videos have a telltale "too clean" audio signature — no room ambience, no mic coloring, no noise floor. This tool processes the audio track to sound like it was captured on a real iPhone in a real room, without any voice regeneration.

## What it does

Takes a video file → extracts audio → runs it through an iPhone mic simulation signal chain → muxes it back. The video stream is never re-encoded.

**Signal chain:**
1. **EQ shaping** — sub-bass rolloff, 2-4kHz presence bump, high-shelf rolloff (iPhone mic frequency response)
2. **Low-mid warmth** — 250Hz proximity effect boost (close-mic iPhone sound)
3. **Compression** — fast-attack AGC simulation (iPhone's built-in automatic gain control)
4. **Convolution reverb** — micro room reverb via impulse response (places the voice "in a space")
5. **Soft saturation** — subtle clipping on plosives (iPhone mic behavior)
6. **Gain modulation** — slow random ±1.5dB drift (simulates hand movement + AGC hunting)
7. **Ambient noise floor** — modulated room tone mixed in at low level
8. **AAC encoding** — 44.1kHz to match iPhone's native codec

## Quick Start

```bash
# Clone and setup
git clone https://github.com/dollaz-ai/ai-audio-mixer.git
cd ai-audio-mixer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Generate the impulse response and noise sample assets
python generate_assets.py

# Process a video
python process.py input_video.mp4 -o output_video.mp4 -p iphone_indoor
```

## Usage

**Process a single file:**
```bash
python process.py video.mp4 -o processed.mp4 -p iphone_indoor
```

**Drop files into input/ folder and auto-process:**
```bash
python watch.py iphone_indoor
# Drop files into input/ — processed versions appear in output/
```

**List available presets:**
```bash
python process.py --list-presets
```

## Presets

| Preset | Best for |
|--------|----------|
| `iphone_indoor` | Walking through house, sitting in room, typical UGC |
| `iphone_outdoor` | Outside scenes, sidewalk, park |
| `iphone_car` | Car interior, rideshare, driving content |

## Requirements

- Python 3.10+
- FFmpeg (system install)
- Dependencies: `pedalboard` (Spotify's audio plugin library), `numpy`

## Using Real Impulse Responses

The included IR files are synthetic (generated with `generate_assets.py`). For maximum realism, record a clap in your room on your iPhone and replace `assets/ir_small_room.wav` with it. Free IR libraries like [OpenAIR](https://openairlib.net/) and [EchoThief](http://www.echothief.com/) also have small room IRs that work well.

## How it works

Built on [Spotify's Pedalboard](https://github.com/spotify/pedalboard) — a Python library wrapping VST-quality audio effects. The entire processing chain runs in a single pass with no intermediate files (except for FFmpeg extract/mux).

The key insight is that "natural" phone audio isn't clean — it has specific EQ curves from the mic capsule, compression from the AGC, micro-reverb from the room, a noise floor from the environment, and subtle level variations from being handheld. This tool adds all of those back to AI-generated audio that's missing them.
