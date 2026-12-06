#!/usr/bin/env python3
"""Fail-closed QA for the review-only OOPSY Dinosaur Nursery nest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2] / "flagships" / "dinoNursery"
SPRITE = ROOT / "dino_nest.png"
MANIFEST = ROOT / "manifest.json"
EXPECTED = {"dino_nest.png", "manifest.json"}


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> None:
    supplied = {p.name for p in ROOT.iterdir() if p.is_file()}
    if supplied != EXPECTED:
        fail(f"candidate folder purity: expected {sorted(EXPECTED)}, got {sorted(supplied)}")

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entries = data.get("files", [])
    if len(entries) != 1 or entries[0].get("file") != SPRITE.name:
        fail("manifest must contain exactly dino_nest.png")
    digest = hashlib.sha256(SPRITE.read_bytes()).hexdigest()
    if entries[0].get("sha256") != digest or not entries[0].get("source"):
        fail("manifest hash or source is invalid")

    with Image.open(SPRITE) as image:
        image.load()
        if image.format != "PNG" or image.mode != "RGBA" or image.size != (1536, 512):
            fail(f"expected 1536x512 RGBA PNG, got {image.format} {image.mode} {image.size}")
        bounds = image.getchannel("A").getbbox()
        if bounds is None:
            fail("sprite is fully transparent")
        left, top, right, bottom = bounds
        margins = (left, top, image.width - right, image.height - bottom)
        if min(margins) < 24:
            fail(f"clear margins below 24 px: {margins}")
        centre_error = abs(((left + right) / 2) - (image.width / 2))
        if centre_error > 2:
            fail(f"horizontal centre error {centre_error:.1f}px")
        pixels = image.load()
        red = 0
        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = pixels[x, y]
                if a >= 32 and r >= 190 and g <= 100 and b <= 100:
                    red += 1
        if red:
            fail(f"found {red} vivid red/coral pixels")

    print(
        f"PASS dino_nest.png sha256={digest} bounds={bounds} "
        f"margins={margins} centre_error={centre_error:.1f}px"
    )


if __name__ == "__main__":
    main()
