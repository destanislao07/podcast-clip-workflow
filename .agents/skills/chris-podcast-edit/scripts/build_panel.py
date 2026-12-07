"""Reframe the live podcast cameras from a frame-based panel specification."""

import argparse
from bisect import bisect_right
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image


def render_panel(source, output, panel, binary):
    fps = panel["fps"]
    size = tuple(panel["sourceSize"])
    layouts = panel["layouts"]
    starts = [layout["from"] for layout in layouts]
    ranges = panel["sourceRanges"]
    if not starts or starts[0] != 0 or starts != sorted(set(starts)):
        raise ValueError("Define a layout at frame zero and each subsequent tile change.")
    if not ranges or any(a < 0 or b <= a for a, b in ranges):
        raise ValueError("Source ranges must have a start and a later exclusive end.")
    for layout in layouts:
        for name in panel["tiles"]:
            x, y, right, bottom = layout["crops"][name]
            if not (0 <= x < right <= size[0] and 0 <= y < bottom <= size[1]):
                raise ValueError(f"Invalid camera crop for {name} at frame {layout['from']}")
    env = os.environ.copy()
    if binary.parent.joinpath("libavcodec.dylib").exists() or "compositor-darwin" in str(binary):
        env["DYLD_LIBRARY_PATH"] = str(binary.parent) + os.pathsep + env.get("DYLD_LIBRARY_PATH", "")
    base = [str(binary), "-v", "error", "-nostdin"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp, "panel.mp4")
        encode = base + ["-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
                         "-an", "-c:v", "libx264", "-threads", "3", "-preset", "veryfast",
                         "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(staged)]
        frame_bytes = size[0] * size[1] * 3
        with subprocess.Popen(encode, stdin=subprocess.PIPE, env=env) as encoder:
            try:
                for start, end in ranges:
                    decode = base + ["-ss", f"{start / fps:.9f}", "-i", str(source), "-an",
                                     "-frames:v", str(end - start), "-f", "image2pipe",
                                     "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-"]
                    with subprocess.Popen(decode, stdout=subprocess.PIPE, env=env) as decoder:
                        try:
                            for source_frame in range(start, end):
                                data = decoder.stdout.read(frame_bytes)
                                if len(data) != frame_bytes:
                                    raise ValueError(f"Missing source image at frame {source_frame}")
                                frame = Image.frombytes("RGB", size, data)
                                crops = layouts[bisect_right(starts, source_frame) - 1]["crops"]
                                canvas = Image.new("RGB", tuple(panel["outputSize"]), panel["background"])
                                for name, (x, y, width, height) in panel["tiles"].items():
                                    tile = frame.crop(tuple(crops[name])).resize((width, height), Image.Resampling.LANCZOS)
                                    canvas.paste(tile, (x, y))
                                canvas.save(encoder.stdin, format="JPEG", quality=97, subsampling=0)
                        finally:
                            decoder.stdout.close()
                        if decoder.wait():
                            raise RuntimeError(f"Could not decode source range {start}–{end}")
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("Panel encoding failed")
        os.replace(staged, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("edit", type=Path, help="JSON containing the panel layout and source ranges")
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg", type=Path, default=Path("ffmpeg"))
    args = parser.parse_args()
    render_panel(args.source, args.output, json.loads(args.edit.read_text())["panel"], args.ffmpeg)
