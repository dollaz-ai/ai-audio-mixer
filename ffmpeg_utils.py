"""FFmpeg utilities for extracting audio from video and muxing it back."""

import json
import subprocess
import sys


def probe_audio(video_path: str) -> dict:
    """Get audio stream info from a video file."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_streams",
            "-select_streams", "a:0",
            video_path,
        ],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    if not streams:
        print(f"Error: No audio stream found in {video_path}", file=sys.stderr)
        sys.exit(1)
    return streams[0]


def extract_audio(video_path: str, output_wav: str) -> None:
    """Extract audio from video as 32-bit float WAV at 44100Hz."""
    try:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", video_path,
                "-vn",
                "-acodec", "pcm_f32le",
                "-ar", "44100",
                output_wav,
            ],
            capture_output=True, text=True, check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"Error extracting audio: {e.stderr}", file=sys.stderr)
        sys.exit(1)


def mux_audio(video_path: str, audio_wav: str, output_path: str) -> None:
    """Mux processed audio back into video without re-encoding video stream."""
    # Detect container format to choose audio codec
    ext = output_path.rsplit(".", 1)[-1].lower()
    if ext == "webm":
        audio_codec = ["libopus"]
        audio_bitrate = ["128k"]
    else:
        # Try Apple's AAC encoder first (higher quality on macOS), fall back to native
        audio_codec = ["aac_at"]
        audio_bitrate = ["128k"]

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_wav,
        "-c:v", "copy",
        "-c:a", *audio_codec,
        "-b:a", *audio_bitrate,
        "-map", "0:v:0",
        "-map", "1:a:0",
        output_path,
    ]

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        # If aac_at failed, retry with built-in aac encoder
        if "aac_at" in cmd:
            cmd[cmd.index("aac_at")] = "aac"
            try:
                subprocess.run(cmd, capture_output=True, text=True, check=True)
                return
            except subprocess.CalledProcessError as e2:
                print(f"Error muxing audio: {e2.stderr}", file=sys.stderr)
                sys.exit(1)
        print(f"Error muxing audio: {e.stderr}", file=sys.stderr)
        sys.exit(1)
