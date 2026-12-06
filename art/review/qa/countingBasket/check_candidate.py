#!/usr/bin/env python3
"""Fail-closed QA for the review-only OOPSY Counting basket candidate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

from PIL import Image


ROOT = Path(__file__).resolve().parents[4]
CANDIDATE_DIR = ROOT / "art/review/flagships/counting"
SPRITE = CANDIDATE_DIR / "count_basket.png"
MANIFEST = CANDIDATE_DIR / "manifest.json"
EXPECTED_FILES = {"count_basket.png", "manifest.json"}


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


actual_files = {p.name for p in CANDIDATE_DIR.iterdir() if p.is_file()}
if actual_files != EXPECTED_FILES:
    fail(f"candidate folder purity: expected {sorted(EXPECTED_FILES)}, got {sorted(actual_files)}")

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
entries = manifest.get("files")
if not isinstance(entries, list) or len(entries) != 1:
    fail("manifest must contain exactly one files[] entry")
entry = entries[0]
if entry.get("file") != SPRITE.name or not entry.get("source"):
    fail("manifest file or source is invalid")

digest = hashlib.sha256(SPRITE.read_bytes()).hexdigest()
if entry.get("sha256") != digest:
    fail(f"sha256 mismatch: manifest {entry.get('sha256')} actual {digest}")

with Image.open(SPRITE) as image:
    if image.size != (1024, 768):
        fail(f"dimensions must be 1024x768, got {image.size}")
    if image.mode != "RGBA":
        fail(f"mode must be RGBA, got {image.mode}")

    alpha = image.getchannel("A")
    bounds = alpha.point(lambda value: 255 if value > 0 else 0).getbbox()
    if bounds is None:
        fail("sprite is fully transparent")

    left, top, right, bottom_exclusive = bounds
    right_margin = image.width - right
    bottom_margin = image.height - bottom_exclusive
    margins = (left, top, right_margin, bottom_margin)
    if min(margins) < 24:
        fail(f"all clear margins must be >=24 px, got {margins}")
    if bottom_exclusive != 744:
        fail(f"visible bottom must be row 744 exclusive, got {bottom_exclusive}")
    centre_error = abs(((left + right) / 2) - (image.width / 2))
    if centre_error > 2:
        fail(f"horizontal centre error must be <=2 px, got {centre_error:.1f}")

    saturated_red = 0
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, a = pixels[x, y]
            # Reject vivid red/coral decoration without misclassifying the
            # basket's deliberately warm honey-coloured woven material.
            if a >= 32 and red >= 190 and green <= 100 and blue <= 100:
                saturated_red += 1
    if saturated_red:
        fail(f"found {saturated_red} saturated red/coral pixels")

print(
    "PASS: count_basket.png "
    f"sha256={digest} bounds=({left},{top},{right},{bottom_exclusive}) "
    f"margins={margins} centre_error={centre_error:.1f}px"
)
