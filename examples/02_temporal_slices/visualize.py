#!/usr/bin/env pvpython
"""Headless pipeline: temporal PVD → slice + animation frames."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from paraview.simple import (  # noqa: E402
    ColorBy,
    Delete,
    GetActiveViewOrCreate,
    GetAnimationScene,
    GetColorTransferFunction,
    GetTimeKeeper,
    HideScalarBarIfNotNeeded,
    OpenDataFile,
    Render,
    ResetCamera,
    SaveScreenshot,
    Show,
    Slice,
    UpdatePipeline,
)

from lib.paths import DATA_DIR, OUTPUT_DIR, ensure_dirs  # noqa: E402

INPUT_PVD = DATA_DIR / "temporal.pvd"
OUT_DIR = OUTPUT_DIR / "02_temporal_slices"
MANIFEST = OUT_DIR / "frames.txt"


def main() -> None:
    ensure_dirs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not INPUT_PVD.is_file():
        raise FileNotFoundError(f"Missing dataset. Run: make data ({INPUT_PVD})")

    reader = OpenDataFile(str(INPUT_PVD))
    UpdatePipeline()

    slicer = Slice(Input=reader)
    slicer.SliceType = "Plane"
    slicer.SliceType.Origin = [0.0, 0.0, 0.0]
    slicer.SliceType.Normal = [0.0, 0.0, 1.0]
    UpdatePipeline()

    view = GetActiveViewOrCreate("RenderView")
    display = Show(slicer, view)
    display.Representation = "Surface"
    ColorBy(display, ("POINTS", "temperature"))
    display.RescaleTransferFunctionToDataRange(True, False)
    display.SetScalarBarVisibility(view, True)
    view.ViewSize = [1280, 720]
    view.Background = [0.1, 0.1, 0.12]
    ResetCamera()
    Render()

    scene = GetAnimationScene()
    keeper = GetTimeKeeper()
    times = list(keeper.TimestepValues)
    frame_paths: list[str] = []

    for i, t in enumerate(times):
        scene.AnimationTime = t
        UpdatePipeline(time=t)
        Render()
        frame = OUT_DIR / f"frame_{i:03d}.png"
        SaveScreenshot(str(frame), view, ImageResolution=[1280, 720])
        frame_paths.append(frame.name)
        print(f"timestep {t:g} -> {frame}")

    MANIFEST.write_text("\n".join(frame_paths) + "\n", encoding="utf-8")

    HideScalarBarIfNotNeeded(GetColorTransferFunction("temperature"), view)
    Delete(slicer)
    Delete(reader)
    print(f"Wrote {len(frame_paths)} frames; manifest {MANIFEST}")


if __name__ == "__main__":
    main()
