#!/usr/bin/env pvpython
"""Headless ParaView pipeline: channel velocity field screenshot."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from paraview.simple import (  # noqa: E402
    ColorBy,
    Delete,
    GetActiveViewOrCreate,
    GetColorTransferFunction,
    GetScalarBar,
    HideScalarBarIfNotNeeded,
    Render,
    ResetCamera,
    SaveScreenshot,
    Show,
    UpdatePipeline,
    XMLUnstructuredGridReader,
)

from lib.paths import DATA_DIR, OUTPUT_DIR, ensure_dirs  # noqa: E402

INPUT_VTU = DATA_DIR / "channel_flow.vtu"
OUT_DIR = OUTPUT_DIR / "01_channel_flow"
SCREENSHOT = OUT_DIR / "velocity_magnitude.png"


def _configure_view(view, display, array_name: str) -> None:
    ColorBy(display, ("POINTS", array_name))
    display.RescaleTransferFunctionToDataRange(True, False)
    display.SetScalarBarVisibility(view, True)
    bar = GetScalarBar(GetColorTransferFunction(array_name), view)
    bar.Title = array_name
    bar.ComponentTitle = ""
    view.ViewSize = [1920, 1080]
    view.Background = [0.12, 0.14, 0.18]
    ResetCamera()
    Render()


def main() -> None:
    ensure_dirs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not INPUT_VTU.is_file():
        raise FileNotFoundError(f"Missing dataset. Run: make data ({INPUT_VTU})")

    reader = XMLUnstructuredGridReader(FileName=[str(INPUT_VTU)])
    reader.PointArrayStatus = ["velocity", "pressure"]
    UpdatePipeline()

    view = GetActiveViewOrCreate("RenderView")
    display = Show(reader, view)
    display.Representation = "Surface"
    _configure_view(view, display, "velocity")

    SaveScreenshot(str(SCREENSHOT), view, ImageResolution=[1920, 1080])
    HideScalarBarIfNotNeeded(GetColorTransferFunction("velocity"), view)
    Delete(reader)
    print(f"Wrote {SCREENSHOT}")


if __name__ == "__main__":
    main()
