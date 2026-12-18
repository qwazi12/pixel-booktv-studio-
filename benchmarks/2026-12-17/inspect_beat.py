"""Inspect a contact, reveal or reaction. Requires ffmpeg, ffprobe, numpy and Pillow."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def run(*args):
    return subprocess.check_output(args)


def inspect(path, start, length, output):
    metadata = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", path))
    video = next(s for s in metadata["streams"] if s["codec_type"] == "video")
    numerator, denominator = map(int, video["avg_frame_rate"].split("/"))
    fps = numerator / denominator
    width = 256
    height = round(width * video["height"] / video["width"])
    command = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path, "-t", str(length)]
    pixels = run(*command, "-vf", f"scale={width}:{height}:flags=area", "-fps_mode", "passthrough",
                 "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
    frames = np.frombuffer(pixels, np.uint8).reshape(-1, height, width, 3)
    if not len(frames):
        raise ValueError("No picture in this interval")
    has_audio = any(s["codec_type"] == "audio" for s in metadata["streams"])
    samples = None
    if has_audio:
        raw = run(*command, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-")
        samples = np.frombuffer(raw, np.float32)
    sheet = Image.new("RGB", (4 * width, ((len(frames) + 3) // 4) * (height + 25)), "#101724")
    draw = ImageDraw.Draw(sheet)
    rows = ["time_s\tchanged_area_pct\tmono_rms_dBFS"]
    for index, frame in enumerate(frames):
        timestamp = start + index / fps
        change = "—"
        if index:
            difference = np.abs(frame.astype(np.int16) - frames[index - 1])
            change = f"{100 * np.mean(difference.max(axis=2) > 15):.1f}%"
        level = "—"
        if samples is not None:
            window = samples[round(index * 48000 / fps):round((index + 1) * 48000 / fps)]
            if len(window):
                level = f"{10 * np.log10(max(1e-12, np.mean(window ** 2))):.1f}"
        rows.append(f"{timestamp:.4f}\t{change.rstrip('%')}\t{level}")
        x = index % 4 * width
        y = index // 4 * (height + 25)
        sheet.paste(Image.fromarray(frame), (x, y))
        draw.text((x + 5, y + height + 4), f"{timestamp:.3f}s    {change}    {level} dBFS", fill="#ecdfbe")
    sheet.save(output.with_suffix(".jpg"), quality=93)
    output.with_suffix(".tsv").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("start", type=float)
    parser.add_argument("output", type=Path)
    parser.add_argument("--length", type=float, default=1)
    options = parser.parse_args()
    if not 0 < options.length <= 5 or options.start < 0:
        parser.error("Choose a nonnegative start and a duration of up to five seconds")
    inspect(options.video, options.start, options.length, options.output)
