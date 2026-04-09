"""AI Audio Mixer — Make AI-generated video audio sound like real iPhone UGC."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from pedalboard.io import AudioFile

from config import PRESETS, get_preset
from effects import process_audio
from ffmpeg_utils import extract_audio, mux_audio

SUPPORTED_FORMATS = {".mp4", ".mov", ".webm", ".mkv", ".avi"}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Process AI video audio to sound like iPhone UGC recordings."
    )
    parser.add_argument("input", nargs="?", help="Input video file path")
    parser.add_argument(
        "-o", "--output",
        help="Output video file path (default: {input}_processed.mp4)",
    )
    parser.add_argument(
        "-p", "--preset",
        default="iphone_indoor",
        help=f"Processing preset (default: iphone_indoor). Options: {', '.join(PRESETS.keys())}",
    )
    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="List available presets and exit",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.list_presets:
        print("Available presets:")
        for name in PRESETS:
            print(f"  {name}")
        return

    # Validate input
    if not args.input:
        sys.exit("Error: Input video file path is required. Usage: python process.py input.mp4")
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        sys.exit(f"Error: Input file not found: {input_path}")
    if input_path.suffix.lower() not in SUPPORTED_FORMATS:
        sys.exit(f"Error: Unsupported format '{input_path.suffix}'. Supported: {', '.join(SUPPORTED_FORMATS)}")

    # Resolve output path
    if args.output:
        output_path = str(Path(args.output).resolve())
    else:
        output_path = str(input_path.with_stem(input_path.stem + "_processed"))

    # Get preset
    try:
        preset = get_preset(args.preset)
    except ValueError as e:
        sys.exit(str(e))

    # Base dir for asset paths (relative to this script)
    base_dir = str(Path(__file__).parent)

    # Create temp files for intermediate audio
    tmp_extracted = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_processed = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_extracted.close()
    tmp_processed.close()

    try:
        # Step 1: Extract audio
        print(f"Extracting audio from {input_path.name}...")
        extract_audio(str(input_path), tmp_extracted.name)

        # Step 2: Load extracted audio
        print("Loading audio...")
        with AudioFile(tmp_extracted.name) as af:
            audio = af.read(af.frames)
            sample_rate = af.samplerate
            num_channels = af.num_channels
        print(f"  {num_channels} channel(s), {sample_rate}Hz, {audio.shape[1] / sample_rate:.1f}s")

        # Step 3: Process through effects chain
        print(f"Processing with preset '{args.preset}'...")
        processed, target_sr = process_audio(audio, sample_rate, preset, base_dir)

        # Step 4: Write processed audio
        print("Writing processed audio...")
        with AudioFile(
            tmp_processed.name, "w",
            samplerate=target_sr,
            num_channels=processed.shape[0],
        ) as af:
            af.write(processed)

        # Step 5: Mux back into video
        print(f"Encoding output to {Path(output_path).name}...")
        mux_audio(str(input_path), tmp_processed.name, output_path)

        print(f"Done! Output: {output_path}")

    finally:
        # Clean up temp files
        for tmp in (tmp_extracted.name, tmp_processed.name):
            try:
                os.unlink(tmp)
            except OSError:
                pass


if __name__ == "__main__":
    main()
