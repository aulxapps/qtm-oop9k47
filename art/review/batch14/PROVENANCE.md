# Artwork batch14: provenance

Status: **candidates, not owner-approved** (`pendingApproval` in `art/manifest.json`); Car Wash stays behind the developer switch. `vehicle_0` and `vehicle_1` are approved art and were not touched.

Both sources were produced by `python3 scripts/compose_art_batch14.py` (Pillow + numpy, deterministic). No generation service, no downloads, no third-party art, no text.

| File | Source PNG sha256 | Layer | Layer sha256 |
|---|---|---|---|
| `vehicle_2` | `5a5f282623b33ace…` | `PoopMachine/Art/Vehicles/vehicle_2_body.png` | `11abee2e69deb693…` |
| `vehicle_2` | `5a5f282623b33ace…` | `PoopMachine/Art/Vehicles/vehicle_2_wheel.png` | `0bf4d6a0888208bb…` |
| `vehicle_2` | `5a5f282623b33ace…` | `PoopMachine/Art/Vehicles/vehicle_2_paint.png` | `80601ac4377cd12b…` |
| `vehicle_2` | `5a5f282623b33ace…` | `PoopMachine/Art/Vehicles/vehicle_2.json` | `e8140a4c9abc6ef0…` |
| `vehicle_3` | `1ea3939ff6b340a3…` | `PoopMachine/Art/Vehicles/vehicle_3_body.png` | `c0be0c6ced17e63b…` |
| `vehicle_3` | `1ea3939ff6b340a3…` | `PoopMachine/Art/Vehicles/vehicle_3_wheel.png` | `ff99e8c0834c6960…` |
| `vehicle_3` | `1ea3939ff6b340a3…` | `PoopMachine/Art/Vehicles/vehicle_3_paint.png` | `0cd6857eec900e26…` |
| `vehicle_3` | `1ea3939ff6b340a3…` | `PoopMachine/Art/Vehicles/vehicle_3.json` | `94320487847591db…` |

Reversing: `git rm PoopMachine/Art/Vehicles/vehicle_2* PoopMachine/Art/Vehicles/vehicle_3*`, remove both names from `pendingApproval` and their entries from `art/specs/vehicle_hints.json`; the game then uses two vehicles as before.

Review: `contact_sheet.png` in this folder.
