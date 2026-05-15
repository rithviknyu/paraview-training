#!/usr/bin/env pvpython
"""Headless FEA-style pipeline: von Mises contour + deformed warp view."""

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
    WarpByVector,
    XMLUnstructuredGridReader,
)

from lib.paths import DATA_DIR, OUTPUT_DIR, ensure_dirs  # noqa: E402

INPUT_VTU = DATA_DIR / "fea_stress_panel.vtu"
OUT_DIR = OUTPUT_DIR / "03_fea_stress_panel"
CONTOUR_PNG = OUT_DIR / "von_mises_contour.png"
WARPED_PNG = OUT_DIR / "von_mises_warped.png"


def _render(reader, array_name: str, path: Path, *, scale: float = 1.0) -> None:
    view = GetActiveViewOrCreate("RenderView")
    source = reader
    if scale != 1.0:
        warp = WarpByVector(Input=reader)
        warp.ScaleFactor = scale
        warp.Vectors = ["POINTS", "displacement"]
        UpdatePipeline()
        source = warp

    display = Show(source, view)
    display.Representation = "Surface"
    ColorBy(display, ("POINTS", array_name))
    display.RescaleTransferFunctionToDataRange(True, False)
    display.SetScalarBarVisibility(view, True)
    bar = GetScalarBar(GetColorTransferFunction(array_name), view)
    bar.Title = "von Mises stress"
    bar.ComponentTitle = ""
    view.ViewSize = [1920, 1080]
    view.Background = [0.15, 0.15, 0.17]
    ResetCamera()
    Render()
    SaveScreenshot(str(path), view, ImageResolution=[1920, 1080])
    HideScalarBarIfNotNeeded(GetColorTransferFunction(array_name), view)
    if source is not reader:
        Delete(source)


def main() -> None:
    ensure_dirs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not INPUT_VTU.is_file():
        raise FileNotFoundError(f"Missing dataset. Run: make data ({INPUT_VTU})")

    reader = XMLUnstructuredGridReader(FileName=[str(INPUT_VTU)])
    reader.PointArrayStatus = ["von_mises", "displacement"]
    UpdatePipeline()

    _render(reader, "von_mises", CONTOUR_PNG, scale=1.0)
    _render(reader, "von_mises", WARPED_PNG, scale=8.0)
    Delete(reader)
    print(f"Wrote {CONTOUR_PNG}")
    print(f"Wrote {WARPED_PNG}")


if __name__ == "__main__":
    main()
