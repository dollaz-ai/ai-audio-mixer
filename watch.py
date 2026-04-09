"""Watch the input/ folder and auto-process any new video files."""

import os
import sys
import time
from pathlib import Path

from config import PRESETS, get_preset
from effects import process_audio
from ffmpeg_utils import extract_audio, mux_audio
from pedalboard.io import AudioFile
import tempfile

INPUT_DIR = Path(__file__).parent / "input"
OUTPUT_DIR = Path(__file__).parent / "output"
BASE_DIR = str(Path(__file__).parent)
SUPPORTED = {".mp4", ".mov", ".webm", ".mkv", ".avi"}
POLL_INTERVAL = 2  # seconds


def process_file(input_path: Path, preset_name: str):
    """Process a single video file."""
    preset = get_preset(preset_name)
    output_path = OUTPUT_DIR / f"{input_path.stem}_processed{input_path.suffix}"

    tmp_extracted = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_processed = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_extracted.close()
    tmp_processed.close()

    try:
        print(f"  Extracting audio...")
        extract_audio(str(input_path), tmp_extracted.name)

        with AudioFile(tmp_extracted.name) as af:
            audio = af.read(af.frames)
            sample_rate = af.samplerate
        print(f"  Audio: {af.num_channels}ch, {sample_rate}Hz, {audio.shape[1] / sample_rate:.1f}s")

        print(f"  Applying '{preset_name}' preset...")
        processed, target_sr = process_audio(audio, sample_rate, preset, BASE_DIR)

        with AudioFile(tmp_processed.name, "w", samplerate=target_sr, num_channels=processed.shape[0]) as af:
            af.write(processed)

        print(f"  Encoding output...")
        mux_audio(str(input_path), tmp_processed.name, str(output_path))

        print(f"  Done -> {output_path.name}")
        return True

    except Exception as e:
        print(f"  Error: {e}", file=sys.stderr)
        return False

    finally:
        for tmp in (tmp_extracted.name, tmp_processed.name):
            try:
                os.unlink(tmp)
            except OSError:
                pass


def main():
    preset_name = sys.argv[1] if len(sys.argv) > 1 else "iphone_indoor"

    # Validate preset
    try:
        get_preset(preset_name)
    except ValueError as e:
        sys.exit(str(e))

    print(f"Watching input/ folder (preset: {preset_name})")
    print(f"Drop video files into: {INPUT_DIR}")
    print(f"Processed files appear in: {OUTPUT_DIR}")
    print(f"Press Ctrl+C to stop.\n")

    processed_files = set()

    # Skip files already in output
    for f in OUTPUT_DIR.iterdir():
        if f.suffix.lower() in SUPPORTED:
            # Reverse the naming to find original
            original_stem = f.stem.removesuffix("_processed")
            processed_files.add(original_stem)

    try:
        while True:
            for f in sorted(INPUT_DIR.iterdir()):
                if f.suffix.lower() not in SUPPORTED:
                    continue
                if f.stem in processed_files:
                    continue

                print(f"Found: {f.name}")
                if process_file(f, preset_name):
                    processed_files.add(f.stem)
                else:
                    processed_files.add(f.stem)  # Skip on error too
                print()

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
