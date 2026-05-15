#!/usr/bin/env python3
"""Validate generated datasets and ParaView artifacts (numeric + file checks)."""

from __future__ import annotations

import sys
from pathlib import Path

import vtk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.paths import DATA_DIR, OUTPUT_DIR  # noqa: E402

# Must match examples/01_channel_flow/generate_data.py
EXPECTED_MAX_VELOCITY = 1.0
VELOCITY_TOLERANCE = 1e-6
MIN_PNG_BYTES = 8_000
TEMPORAL_FRAME_COUNT = 5
MIN_VON_MISES_PEAK = 2.9


def _read_vtu(path: Path) -> vtk.vtkUnstructuredGrid:
    reader = vtk.vtkXMLUnstructuredGridReader()
    reader.SetFileName(str(path))
    reader.Update()
    out = reader.GetOutput()
    if out is None or out.GetNumberOfPoints() == 0:
        raise ValueError(f"Empty or unreadable VTU: {path}")
    return out


def _max_velocity_magnitude(grid: vtk.vtkUnstructuredGrid) -> float:
    vel = grid.GetPointData().GetVectors("velocity")
    if vel is None:
        raise ValueError("velocity array missing on point data")
    vmax = 0.0
    for i in range(vel.GetNumberOfTuples()):
        vx, vy, vz = vel.GetTuple3(i)
        mag = (vx * vx + vy * vy + vz * vz) ** 0.5
        vmax = max(vmax, mag)
    return vmax


def validate_channel_flow() -> None:
    vtu = DATA_DIR / "channel_flow.vtu"
    png = OUTPUT_DIR / "01_channel_flow" / "velocity_magnitude.png"
    if not vtu.is_file():
        raise FileNotFoundError(vtu)
    if not png.is_file():
        raise FileNotFoundError(png)
    if png.stat().st_size < MIN_PNG_BYTES:
        raise ValueError(f"PNG too small (likely blank render): {png}")

    vmax = _max_velocity_magnitude(_read_vtu(vtu))
    if abs(vmax - EXPECTED_MAX_VELOCITY) > VELOCITY_TOLERANCE:
        raise ValueError(f"max|velocity|={vmax}, expected {EXPECTED_MAX_VELOCITY}")
    print(f"OK channel_flow: max|v|={vmax:.6f}, screenshot {png.stat().st_size} bytes")


def validate_temporal() -> None:
    pvd = DATA_DIR / "temporal.pvd"
    manifest = OUTPUT_DIR / "02_temporal_slices" / "frames.txt"
    if not pvd.is_file():
        raise FileNotFoundError(pvd)
    if not manifest.is_file():
        raise FileNotFoundError(manifest)

    frames = [ln.strip() for ln in manifest.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(frames) != TEMPORAL_FRAME_COUNT:
        raise ValueError(f"expected {TEMPORAL_FRAME_COUNT} frames, got {len(frames)}")

    for name in frames:
        png = OUTPUT_DIR / "02_temporal_slices" / name
        if not png.is_file():
            raise FileNotFoundError(png)
        if png.stat().st_size < MIN_PNG_BYTES:
            raise ValueError(f"frame too small: {png}")

    series = DATA_DIR / "temporal"
    vtus = sorted(series.glob("field_*.vtu"))
    if len(vtus) != TEMPORAL_FRAME_COUNT:
        raise ValueError(f"expected {TEMPORAL_FRAME_COUNT} VTU files, got {len(vtus)}")

    print(f"OK temporal: {len(frames)} frames, PVD at {pvd}")


def _max_scalar(grid: vtk.vtkUnstructuredGrid, name: str) -> float:
    arr = grid.GetPointData().GetArray(name)
    if arr is None:
        raise ValueError(f"{name} array missing on point data")
    return max(arr.GetValue(i) for i in range(arr.GetNumberOfTuples()))


def validate_fea_stress() -> None:
    vtu = DATA_DIR / "fea_stress_panel.vtu"
    out = OUTPUT_DIR / "03_fea_stress_panel"
    contour = out / "von_mises_contour.png"
    warped = out / "von_mises_warped.png"
    for path in (vtu, contour, warped):
        if not path.is_file():
            raise FileNotFoundError(path)
        if path.suffix == ".png" and path.stat().st_size < MIN_PNG_BYTES:
            raise ValueError(f"PNG too small: {path}")

    peak = _max_scalar(_read_vtu(vtu), "von_mises")
    if peak < MIN_VON_MISES_PEAK:
        raise ValueError(f"peak von_mises={peak}, expected >= {MIN_VON_MISES_PEAK}")
    print(f"OK fea_stress_panel: peak von_mises={peak:.4f}")


def main() -> None:
    validate_channel_flow()
    validate_temporal()
    validate_fea_stress()
    print("All validations passed.")


if __name__ == "__main__":
    main()
