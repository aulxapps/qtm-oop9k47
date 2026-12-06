#!/usr/bin/env python3
"""Fail-closed checks for the review-only Dinosaur Nursery egg candidates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2] / "flagships" / "dinoNursery"
MANIFEST = ROOT / "manifest.json"
EXPECTED_FILES = {
    "dino_egg_dotty.png",
    "dino_egg_spotty.png",
    "dino_egg_stripy.png",
}
EXPECTED_SIZE = (640, 820)
MIN_CLEAR_MARGIN = 24
BOTTOM_LINE = 796


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = data.get("files", [])
    names = {entry.get("file") for entry in entries}
    if names != EXPECTED_FILES:
        fail(f"manifest files {sorted(names)} != {sorted(EXPECTED_FILES)}")

    supplied = {path.name for path in ROOT.iterdir() if path.is_file()}
    if supplied != EXPECTED_FILES | {"manifest.json"}:
        fail(f"unmanifested candidate-folder files: {sorted(supplied - EXPECTED_FILES - {'manifest.json'})}")

    for entry in entries:
        path = ROOT / entry["file"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry.get("sha256"):
            fail(f"hash mismatch for {path.name}")

        with Image.open(path) as image:
            image.load()
            if image.format != "PNG" or image.mode != "RGBA":
                fail(f"{path.name}: expected RGBA PNG")
            if image.size != EXPECTED_SIZE:
                fail(f"{path.name}: expected {EXPECTED_SIZE}, got {image.size}")
            bounds = image.getchannel("A").getbbox()
            if bounds is None:
                fail(f"{path.name}: fully transparent")
            left, top, right, bottom = bounds
            margins = (left, top, image.width - right, image.height - bottom)
            if min(margins) < MIN_CLEAR_MARGIN:
                fail(f"{path.name}: clear margins {margins} below {MIN_CLEAR_MARGIN}px")
            if bottom != BOTTOM_LINE:
                fail(f"{path.name}: alpha bottom {bottom}, expected {BOTTOM_LINE}")
            if abs((left + right) - image.width) > 8:
                fail(f"{path.name}: not horizontally centred, bounds={bounds}")

            visible = [pixel for pixel in image.get_flattened_data() if pixel[3] >= 32]
            red_pixels = sum(
                1
                for red, green, blue, _ in visible
                if red > 220 and red - green > 110 and red - blue > 70
            )
            if red_pixels:
                fail(f"{path.name}: {red_pixels} visible red/coral pixels")

        print(f"PASS {path.name} sha256={digest} bounds={bounds} margins={margins}")

    print("PASS 3/3 corrected review-only Dinosaur Nursery egg candidates")


if __name__ == "__main__":
    main()
