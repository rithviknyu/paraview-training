#!/usr/bin/env python3
"""Synthetic von Mises stress on a plate-with-hole style panel (FEA post-processing demo)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import vtk

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from lib.paths import DATA_DIR, ensure_dirs  # noqa: E402
from lib.vtk_io import write_unstructured_grid  # noqa: E402

# Stress concentration peak at hole edge (validation target).
EXPECTED_PEAK_VON_MISES = 3.0
NX, NY = 100, 60
PLATE_L, PLATE_W = 6.0, 3.0
HOLE_R, HOLE_CX, HOLE_CY = 0.45, 2.0, 1.5


def von_mises_field(xx: np.ndarray, yy: np.ndarray) -> np.ndarray:
    """Smooth synthetic field: base tension + K_t-style rise near hole."""
    r = np.sqrt((xx - HOLE_CX) ** 2 + (yy - HOLE_CY) ** 2)
    base = 0.4 + 0.15 * (xx / PLATE_L)
    notch = EXPECTED_PEAK_VON_MISES * np.exp(-((r - HOLE_R) ** 2) / (2.0 * 0.08**2))
    return base + notch


def build_stress_grid() -> vtk.vtkUnstructuredGrid:
    x = np.linspace(0.0, PLATE_L, NX)
    y = np.linspace(0.0, PLATE_W, NY)
    xx, yy = np.meshgrid(x, y, indexing="ij")
    stress = von_mises_field(xx, yy)

    ug = vtk.vtkUnstructuredGrid()
    points = vtk.vtkPoints()
    points.SetNumberOfPoints(NX * NY)
    von_mises = vtk.vtkDoubleArray()
    von_mises.SetName("von_mises")
    von_mises.SetNumberOfTuples(NX * NY)
    displacement = vtk.vtkDoubleArray()
    displacement.SetName("displacement")
    displacement.SetNumberOfComponents(3)
    displacement.SetNumberOfTuples(NX * NY)

    idx = 0
    for j in range(NY):
        for i in range(NX):
            xi, yj = float(xx[i, j]), float(yy[i, j])
            points.SetPoint(idx, xi, yj, 0.0)
            vm = float(stress[i, j])
            von_mises.SetValue(idx, vm)
            # Proportional dummy displacement for warp-style demos.
            scale = 0.02 * vm / EXPECTED_PEAK_VON_MISES
            displacement.SetTuple3(idx, scale * (xi - PLATE_L / 2), scale * (yj - PLATE_W / 2), 0.0)
            idx += 1

    for j in range(NY - 1):
        for i in range(NX - 1):
            p0 = i * NY + j
            p1 = (i + 1) * NY + j
            p2 = (i + 1) * NY + (j + 1)
            p3 = i * NY + (j + 1)
            quad = vtk.vtkQuad()
            quad.GetPointIds().SetId(0, p0)
            quad.GetPointIds().SetId(1, p1)
            quad.GetPointIds().SetId(2, p2)
            quad.GetPointIds().SetId(3, p3)
            ug.InsertNextCell(quad.GetCellType(), quad.GetPointIds())

    ug.SetPoints(points)
    ug.GetPointData().AddArray(von_mises)
    ug.GetPointData().AddArray(displacement)
    ug.GetPointData().SetActiveScalars("von_mises")
    return ug


def main() -> None:
    ensure_dirs()
    out = DATA_DIR / "fea_stress_panel.vtu"
    grid = build_stress_grid()
    write_unstructured_grid(out, grid)
    peak = float(np.max(von_mises_field(
        *np.meshgrid(
            np.linspace(0.0, PLATE_L, NX),
            np.linspace(0.0, PLATE_W, NY),
            indexing="ij",
        )
    )))
    print(f"Wrote {out} (analytic peak von_mises ≈ {peak:.4f})")


if __name__ == "__main__":
    main()
