#!/usr/bin/env python3
"""Independent stdlib-only audit for the review-only baby T-rex expression pack.

Hardened (claude/trex-expression-audit-hardening, base chatgpt/trex-expression-manifest-audit @ df531f9) after tamper
tests showed four consistently-rehashed tampers passing the original audit. Added, still stdlib-only:
  * exact folder inventory: each of the four folders holds exactly its manifest entries + manifest.json (no strays);
  * base pinning against real files: every frame's base_sha256 must equal the SHA-256 of the repaired frame in the
    same tree (art/review/flagships/dinoNursery or art/review/proposals/baby_trex_happy_fit), and frame 00 must be
    byte-identical to that repaired frame (previously only two fields of the same manifest were compared);
  * exact contact measured from pixels: every frame of both sets is decoded (zlib + PNG filters; 8-bit RGBA,
    non-interlaced only, anything else fails closed) and its bottom row / span / pixel count (alpha > 8) must equal
    the expected tuple, not just the number recorded in results.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

BASE = "88e2513ee7a84e99a3b3e4e5a18b4081ea8f0d76"
PROPOSAL = Path("art/review/proposals/baby_trex_happy_expression")
RESULTS = Path("art/review/qa/dinoTrexHappyExpression/results.json")
REPAIRED = {"spec": Path("art/review/flagships/dinoNursery"), "fit": Path("art/review/proposals/baby_trex_happy_fit")}
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def load(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def png_alpha_contact(path: Path) -> tuple[int, int, int, int]:
    """(bottom row, first x, last x, pixel count) of the lowest row with alpha > 8; stdlib PNG decoder (8-bit RGBA)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, ihdr = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + length
    if ihdr is None:
        raise ValueError("no IHDR")
    width, height, depth, colour, _, _, interlace = ihdr
    if (depth, colour, interlace) != (8, 6, 0):
        raise ValueError(f"unsupported PNG (depth {depth}, colour type {colour}, interlace {interlace}); fail closed")
    raw = zlib.decompress(b"".join(idat))
    stride, bpp = width * 4, 4
    prev = bytearray(stride)
    best = None
    for y in range(height):
        start = y * (stride + 1)
        ftype, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            line = bytearray((a + b) & 0xFF for a, b in zip(line, prev))
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 0xFF
        elif ftype != 0:
            raise ValueError(f"bad PNG filter {ftype} on row {y}")
        xs = [x for x in range(width) if line[x * 4 + 3] > 8]
        if xs:
            best = (y, xs[0], xs[-1], len(xs))
        prev = line
    if best is None:
        raise ValueError("fully transparent image")
    return best


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def check_manifest(
    root: Path,
    manifest_path: Path,
    expected_names: list[str],
    expected_set: str,
    generator_hashes: set[str],
    errors: list[str],
) -> dict[str, str]:
    data = load(root / manifest_path)
    if data.get("set") != expected_set:
        fail(errors, f"{manifest_path}: set is {data.get('set')!r}, expected {expected_set!r}")
    if BASE not in data.get("base_ref", ""):
        fail(errors, f"{manifest_path}: base_ref does not pin {BASE}")
    if "review-only" not in data.get("status", "") or "not adopted" not in data.get("status", ""):
        fail(errors, f"{manifest_path}: review-only/not-adopted scope is missing")

    generator = data.get("generator", {})
    generator_hash = generator.get("sha256", "")
    if not SHA256.fullmatch(generator_hash):
        fail(errors, f"{manifest_path}: invalid generator SHA-256")
    else:
        generator_hashes.add(generator_hash)

    entries = data.get("files", [])
    names = [entry.get("file") for entry in entries]
    if names != expected_names:
        fail(errors, f"{manifest_path}: inventory mismatch: {names!r}")

    seen: set[str] = set()
    recorded: dict[str, str] = {}
    for entry in entries:
        name = entry.get("file", "")
        value = entry.get("sha256", "")
        if not SHA256.fullmatch(value):
            fail(errors, f"{manifest_path}: invalid SHA-256 for {name!r}")
            continue
        if value in seen:
            fail(errors, f"{manifest_path}: duplicate payload SHA-256 {value}")
        seen.add(value)
        recorded[name] = value
        asset = root / manifest_path.parent / name
        base_value = entry.get("base_sha256")
        if base_value is not None:                                         # frame entries: pin to the real repaired file
            repaired = root / REPAIRED[expected_set] / name
            if not repaired.is_file():
                fail(errors, f"{manifest_path}: repaired base file missing for {name}")
            elif digest(repaired) != base_value:
                fail(errors, f"{manifest_path}: base_sha256 for {name} does not match the repaired file {REPAIRED[expected_set] / name}")
        if not asset.is_file():
            fail(errors, f"{manifest_path}: missing {name}")
        elif digest(asset) != value:
            fail(errors, f"{manifest_path}: hash mismatch for {name}")
    on_disk = sorted(p.name for p in (root / manifest_path.parent).iterdir() if p.name != "manifest.json")
    if on_disk != sorted(expected_names):
        fail(errors, f"{manifest_path.parent}: folder holds {on_disk!r}, expected exactly the manifest entries")
    return recorded


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", nargs="?", default=".", help="repository root")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    errors: list[str] = []
    generator_hashes: set[str] = set()

    frames = [f"baby_trex_happy_{i:02d}.png" for i in range(8)]
    layers = [f"expr_{i:02d}.png" for i in range(1, 8)]
    inventories: dict[str, dict[str, str]] = {}
    expected_contacts = {
        "spec": [873, 310, 361, 22],
        "fit": [879, 232, 285, 21],
    }
    for set_name in ("spec", "fit"):
        inventories[set_name] = check_manifest(
            root, PROPOSAL / set_name / "manifest.json", frames, set_name,
            generator_hashes, errors,
        )
        inventories[f"{set_name}_layers"] = check_manifest(
            root, PROPOSAL / f"{set_name}_layers" / "manifest.json", layers, set_name,
            generator_hashes, errors,
        )

    if len(generator_hashes) != 1:
        fail(errors, f"manifests disagree on generator SHA-256: {sorted(generator_hashes)}")
    else:
        generator = root / "art/review/qa/dinoTrexHappyExpression/make_trex_expression.py"
        if not generator.is_file() or digest(generator) not in generator_hashes:
            fail(errors, "generator file does not match the four pinned manifest hashes")

    for set_name in ("spec", "fit"):
        m = load(root / PROPOSAL / set_name / "manifest.json")
        first = m.get("files", [{}])[0]
        if first.get("sha256") != first.get("base_sha256"):
            fail(errors, f"{set_name}: frame 00 is not pinned as a byte-identical base copy")
        if "byte copy" not in first.get("source", ""):
            fail(errors, f"{set_name}: frame 00 source does not state byte-copy identity")
        proposal0 = root / PROPOSAL / set_name / frames[0]
        repaired0 = root / REPAIRED[set_name] / frames[0]
        if not (proposal0.is_file() and repaired0.is_file() and proposal0.read_bytes() == repaired0.read_bytes()):
            fail(errors, f"{set_name}: frame 00 is not byte-identical to the repaired frame {repaired0.relative_to(root)}")
        for name in frames:
            try:
                measured = list(png_alpha_contact(root / PROPOSAL / set_name / name))
            except (OSError, ValueError, zlib.error) as exc:
                fail(errors, f"{set_name}/{name}: cannot measure contact ({exc})")
                continue
            if measured != expected_contacts[set_name]:
                fail(errors, f"{set_name}/{name}: measured contact {measured} != expected {expected_contacts[set_name]}")

    results = load(root / RESULTS)
    checks = results.get("checks", {})
    failed_checks = [name for name, value in checks.items() if value.get("pass") is not True]
    if failed_checks:
        fail(errors, "results.json contains non-passing checks: " + ", ".join(failed_checks))
    if len(checks) != 22:
        fail(errors, f"results.json contains {len(checks)} checks, expected 22")
    result_sets = results.get("sets", {})
    for set_name in ("spec", "fit"):
        result = result_sets.get(set_name, {})
        if result.get("frames") != inventories[set_name]:
            fail(errors, f"{set_name}: results frame hashes differ from manifest")
        result_layers = {
            key.removeprefix("layers/"): value
            for key, value in result.get("layers", {}).items()
        }
        if result_layers != inventories[f"{set_name}_layers"]:
            fail(errors, f"{set_name}: results layer hashes differ from manifest")
        if result.get("contact") != expected_contacts[set_name]:
            fail(errors, f"{set_name}: unexpected exact-contact tuple {result.get('contact')!r}")
        if abs(float(result.get("loop", 1e9)) - float(result.get("loop_repaired", -1e9))) > 0.5:
            fail(errors, f"{set_name}: loop differs from repaired baseline by more than 0.5")

    if errors:
        for message in errors:
            print(f"FAIL: {message}")
        print(f"{len(errors)} failure(s)")
        return 1
    print("PASS: 4 manifests (exact folders), 30 PNG hashes, 16 base pins to repaired files, 2 frame-00 byte copies, "
          "16 measured contact tuples, 1 generator hash, 22 recorded checks, 2 result sets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
