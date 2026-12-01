"""Turn a local source video into a YouTube upload bundle."""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def read_manifest(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("the manifest must be a JSON object")

    for field in ("source", "title", "description"):
        if not isinstance(data.get(field), str):
            raise ValueError(f"{field} must be a string")

    source_name = Path(data["source"])
    if source_name.name != data["source"] or source_name.name in {"", ".."}:
        raise ValueError("source must be a filename inside sources/")

    title = data["title"].strip()
    description = data["description"]
    if not title or "\n" in title or "\r" in title:
        raise ValueError("title must be a nonempty single line")

    start = data.get("start", 0)
    end = data.get("end")
    for field, value in (("start", start), ("end", end)):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError(f"{field} must be a finite number of seconds")
    if not 0 <= start < end:
        raise ValueError("expected 0 <= start < end")

    sources = path.parent / "sources"
    source = sources / source_name
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"source video not found: {source}")
    return source, start, end, title, description


def render(manifest, output):
    source, start, end, title, description = read_manifest(manifest)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise ValueError("FFmpeg is required. Install it and add it to PATH.")
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        bundle = Path(staging) / "bundle"
        bundle.mkdir()
        subprocess.run(
            [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin",
                "-ss", str(start), "-i", str(source), "-t", str(end - start),
                "-map", "0:v:0", "-map", "0:a:0?",
                "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                "-movflags", "+faststart", str(bundle / "video.mp4"),
            ],
            check=True,
        )
        if not (bundle / "video.mp4").stat().st_size:
            raise ValueError("FFmpeg produced an empty video")
        (bundle / "upload.json").write_text(
            json.dumps({"title": title, "description": description}, ensure_ascii=False, indent=2)
            + "\n",
            encoding="utf-8",
        )
        bundle.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="path to a video JSON manifest")
    parser.add_argument("--output", type=Path, default=Path("build/upload"))
    args = parser.parse_args()
    try:
        render(args.manifest.resolve(), args.output.absolute())
    except (OSError, ValueError, OverflowError, subprocess.CalledProcessError) as error:
        print(f"pipeline: {error}", file=sys.stderr)
        return 1
    print(f"Upload bundle: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
