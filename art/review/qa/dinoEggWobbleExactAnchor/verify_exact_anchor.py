#!/usr/bin/env python3
"""Fail-closed review QA for the Dino Nursery egg wobble base anchor.

This intentionally tightens the earlier tolerance-based check: every moving frame
must retain the exact bottom row and the exact contact span of frame 00.  It is a
review-only diagnostic and makes no artwork or application changes.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

EGGS = ("spotty", "stripy", "dotty")
FRAME_COUNT = 6
WIDTH, HEIGHT = 640, 820
MARGIN = 24


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometry(path: Path) -> dict:
    image = Image.open(path).convert("RGBA")
    alpha = np.asarray(image)[..., 3]
    visible = alpha > 8
    ys, xs = np.nonzero(visible)
    if not len(xs):
        raise ValueError(f"empty frame: {path}")
    bottom = int(ys.max())
    contact_x = np.nonzero(visible[bottom])[0]
    return {
        "size": list(image.size),
        "mode": image.mode,
        "bottom_row": bottom,
        "contact_span": [int(contact_x.min()), int(contact_x.max())],
        "contact_pixels": int(len(contact_x)),
        "margin_alpha_max": int(max(
            alpha[:MARGIN].max(initial=0), alpha[-MARGIN:].max(initial=0),
            alpha[:, :MARGIN].max(initial=0), alpha[:, -MARGIN:].max(initial=0),
        )),
        "sha256": sha256(path),
    }


def main(repo: Path) -> int:
    root = repo / "art/review/proposals/dino_egg_wobble"
    report = {
        "scope": "review-only exact-anchor QA; no app, art, manifest or approval changes",
        "rule": "frames 01..05 must match frame 00 bottom row and contact span exactly",
        "eggs": {},
        "failed_frames": [],
    }
    for egg in EGGS:
        paths = [root / egg / f"dino_egg_wobble_{i:02d}.png" for i in range(FRAME_COUNT)]
        missing = [str(p.relative_to(repo)) for p in paths if not p.is_file()]
        if missing:
            report["eggs"][egg] = {"missing": missing, "pass": False}
            report["failed_frames"].extend(missing)
            continue
        frames = [geometry(p) for p in paths]
        neutral = frames[0]
        checks = []
        for index, frame in enumerate(frames):
            ok = (
                frame["size"] == [WIDTH, HEIGHT]
                and frame["mode"] == "RGBA"
                and frame["margin_alpha_max"] == 0
                and frame["bottom_row"] == neutral["bottom_row"]
                and frame["contact_span"] == neutral["contact_span"]
                and frame["contact_pixels"] == neutral["contact_pixels"]
            )
            checks.append({"frame": index, "pass": ok, **frame})
            if not ok:
                report["failed_frames"].append(f"{egg}/{index:02d}")
        report["eggs"][egg] = {"neutral": neutral, "frames": checks, "pass": all(f["pass"] for f in checks)}
    report["result"] = "pass" if not report["failed_frames"] else "fail"
    report["failed_count"] = len(report["failed_frames"])
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["result"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()))
