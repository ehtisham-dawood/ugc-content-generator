#!/usr/bin/env python3
"""Generate a vertical UGC-style video with Python and ffmpeg.

The video is 1080x1920 (9:16) and contains four bold-text scenes:
hook, problem, solution and call to action (CTA). No Python packages
beyond the standard library are required, but ffmpeg must be installed
and available on your PATH.

Example:
    python ugc_video_generator.py \
        --product "Glow Serum" \
        --pain "Dull, tired-looking skin" \
        --benefit "Brighter skin in 14 days" \
        --out glow-serum.mp4
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import textwrap
from dataclasses import dataclass
from pathlib import Path

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# Common locations for a bold sans-serif font on Linux, macOS and Windows.
BOLD_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)


@dataclass(frozen=True)
class Scene:
    """One full-screen text scene in the finished video."""

    name: str
    heading: str
    body: str
    background: str


def build_scenes(product: str, pain: str, benefit: str, cta: str) -> list[Scene]:
    """Build the hook, problem, solution and CTA scenes."""
    return [
        Scene("hook", "STOP SCROLLING!", product, "0x111827"),
        Scene("problem", "THE PROBLEM", pain, "0x7f1d1d"),
        Scene("solution", "THE SOLUTION", f"{product}: {benefit}", "0x14532d"),
        Scene("cta", "TRY IT TODAY", cta, "0x1e3a8a"),
    ]


def wrap_scene_text(scene: Scene) -> str:
    """Wrap scene text so it fits comfortably within 1080 pixels."""
    heading = "\n".join(textwrap.wrap(scene.heading.upper(), width=16))
    body = "\n".join(textwrap.wrap(scene.body, width=20))
    return f"{heading}\n\n{body}"


def find_bold_font(explicit_font: str | None) -> Path | None:
    """Return the requested font, or the first known bold font found."""
    if explicit_font:
        font = Path(explicit_font).expanduser()
        if not font.is_file():
            raise FileNotFoundError(f"Font file not found: {font}")
        return font
    for candidate in BOLD_FONT_CANDIDATES:
        font = Path(candidate)
        if font.is_file():
            return font
    return None


def escape_filter_path(path: Path) -> str:
    """Escape a path for use inside an ffmpeg filter argument."""
    value = str(path.resolve()).replace("\\", "/")
    for character in (":", "'", ",", ";", "[", "]"):
        value = value.replace(character, f"\\{character}")
    return value


def build_ffmpeg_command(
    scenes: list[Scene],
    text_files: list[Path],
    output: Path,
    scene_duration: float,
    font: Path | None,
    font_size: int,
) -> list[str]:
    """Build the ffmpeg command that renders and joins every scene."""
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error"]

    for scene in scenes:
        command += [
            "-f", "lavfi",
            "-t", str(scene_duration),
            "-i",
            f"color=c={scene.background}:s={WIDTH}x{HEIGHT}:r={FPS}",
        ]

    total_duration = scene_duration * len(scenes)
    # A silent audio track improves compatibility with social platforms.
    command += [
        "-f", "lavfi",
        "-t", str(total_duration),
        "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
    ]

    font_option = (
        f"fontfile='{escape_filter_path(font)}'"
        if font is not None
        else "font='DejaVu Sans:bold'"
    )

    filters = []
    for index, text_file in enumerate(text_files):
        filters.append(
            f"[{index}:v]drawtext={font_option}:"
            f"textfile='{escape_filter_path(text_file)}':expansion=none:"
            f"fontsize={font_size}:fontcolor=white:borderw=5:"
            "bordercolor=black:line_spacing=18:"
            "x=(w-text_w)/2:y=(h-text_h)/2,format=yuv420p"
            f"[v{index}]"
        )
    inputs = "".join(f"[v{index}]" for index in range(len(scenes)))
    filters.append(f"{inputs}concat=n={len(scenes)}:v=1:a=0[vout]")

    command += [
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", f"{len(scenes)}:a",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-r", str(FPS),
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        "-y", str(output),
    ]
    return command


def generate_video(args: argparse.Namespace) -> Path:
    """Render the requested video and return its output path."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg was not found on your PATH. Install ffmpeg, then try again."
        )
    if args.scene_duration <= 0:
        raise ValueError("--scene-duration must be greater than zero.")
    if args.font_size <= 0:
        raise ValueError("--font-size must be greater than zero.")

    output = Path(args.out).expanduser()
    if output.suffix.lower() != ".mp4":
        output = output.with_suffix(".mp4")
    output.parent.mkdir(parents=True, exist_ok=True)

    scenes = build_scenes(args.product, args.pain, args.benefit, args.cta)
    font = find_bold_font(args.font)

    # Text files avoid ffmpeg escaping problems with apostrophes, colons
    # and other punctuation in the product, pain and benefit text.
    with tempfile.TemporaryDirectory(prefix="ugc-video-") as temp_dir:
        text_files = []
        for index, scene in enumerate(scenes):
            text_file = Path(temp_dir) / f"scene-{index}-{scene.name}.txt"
            text_file.write_text(wrap_scene_text(scene), encoding="utf-8")
            text_files.append(text_file)

        command = build_ffmpeg_command(
            scenes=scenes,
            text_files=text_files,
            output=output,
            scene_duration=args.scene_duration,
            font=font,
            font_size=args.font_size,
        )
        result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        details = result.stderr.strip() or "ffmpeg failed without an error message."
        raise RuntimeError(details)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg did not create a valid video at {output}.")
    return output


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a vertical 1080x1920 UGC video with ffmpeg."
    )
    parser.add_argument("--product", required=True, help="Product name")
    parser.add_argument("--pain", required=True, help="Customer pain point")
    parser.add_argument("--benefit", required=True, help="Main product benefit")
    parser.add_argument(
        "--out",
        default="ugc_video.mp4",
        help="Output MP4 path (default: ugc_video.mp4)",
    )
    parser.add_argument(
        "--cta",
        default="Tap the link to try it today!",
        help="Call-to-action text for the final scene",
    )
    parser.add_argument(
        "--scene-duration",
        type=float,
        default=3.0,
        help="Seconds per scene (default: 3)",
    )
    parser.add_argument(
        "--font",
        help="Path to a bold .ttf/.otf font (auto-detected by default)",
    )
    parser.add_argument(
        "--font-size",
        type=int,
        default=72,
        help="Bold text size in pixels (default: 72)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        output = generate_video(args)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Created {WIDTH}x{HEIGHT} UGC video: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
