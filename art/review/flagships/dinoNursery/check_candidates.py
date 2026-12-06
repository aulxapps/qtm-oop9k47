#!/usr/bin/env python3
"""Fail-closed checks for the three review-only Dinosaur Nursery egg candidates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.json"
EXPECTED_FILES = {
    "dino_egg_dotty.png",
    "dino_egg_spotty.png",
    "dino_egg_stripy.png",
}
EXPECTED_SIZE = (640, 820)
MIN_CLEAR_MARGIN = 24


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def alpha_bounds(image: Image.Image) -> tuple[int, int, int, int]:
    alpha = image.getchannel("A")
    bounds = alpha.getbbox()
    if bounds is None:
        fail("image is fully transparent")
    return bounds


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = data.get("files", [])
    names = {entry.get("file") for entry in entries}
    if names != EXPECTED_FILES:
        fail(f"manifest files {sorted(names)} != {sorted(EXPECTED_FILES)}")

    for entry in entries:
        path = ROOT / entry["file"]
        if not path.is_file():
            fail(f"missing {path.name}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry.get("sha256"):
            fail(f"hash mismatch for {path.name}")

        with Image.open(path) as image:
            image.load()
            if image.format != "PNG":
                fail(f"{path.name}: expected PNG, got {image.format}")
            if image.mode != "RGBA":
                fail(f"{path.name}: expected RGBA, got {image.mode}")
            if image.size != EXPECTED_SIZE:
                fail(f"{path.name}: expected {EXPECTED_SIZE}, got {image.size}")
            left, top, right, bottom = alpha_bounds(image)
            margins = (left, top, image.width - right, image.height - bottom)
            if min(margins) < MIN_CLEAR_MARGIN:
                fail(f"{path.name}: clear margins {margins} below {MIN_CLEAR_MARGIN}px")

        print(f"PASS {path.name} sha256={digest} margins={margins}")

    print("PASS 3/3 review-only Dinosaur Nursery egg candidates")


if __name__ == "__main__":
    main()
