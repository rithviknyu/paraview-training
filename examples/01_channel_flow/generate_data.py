#!/usr/bin/env python3
"""Synthetic 2D channel-flow field on a structured grid (VTK only)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import vtk

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from lib.paths import DATA_DIR, ensure_dirs  # noqa: E402
from lib.vtk_io import write_unstructured_grid  # noqa: E402

# Golden reference for CI validation (max |velocity| on unit-normalized profile).
EXPECTED_MAX_VELOCITY = 1.0
NX, NY = 80, 40


def build_channel_grid() -> vtk.vtkUnstructuredGrid:
    """Poiseuille-like u(y) = Umax * (1 - (2y/W - 1)^2) on [0,4] x [0,1]."""
    x = np.linspace(0.0, 4.0, NX)
    y = np.linspace(0.0, 1.0, NY)
    xx, yy = np.meshgrid(x, y, indexing="ij")

    ug = vtk.vtkUnstructuredGrid()
    points = vtk.vtkPoints()
    points.SetNumberOfPoints(NX * NY)
    velocity = vtk.vtkDoubleArray()
    velocity.SetName("velocity")
    velocity.SetNumberOfComponents(3)
    velocity.SetNumberOfTuples(NX * NY)
    pressure = vtk.vtkDoubleArray()
    pressure.SetName("pressure")
    pressure.SetNumberOfTuples(NX * NY)

    idx = 0
    for j in range(NY):
        for i in range(NX):
            xi, yj = float(xx[i, j]), float(yy[i, j])
            points.SetPoint(idx, xi, yj, 0.0)
            eta = 2.0 * yj - 1.0
            u = EXPECTED_MAX_VELOCITY * (1.0 - eta * eta)
            velocity.SetTuple3(idx, u, 0.0, 0.0)
            pressure.SetValue(idx, 1.0 - xi / 4.0)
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
    ug.GetPointData().AddArray(velocity)
    ug.GetPointData().AddArray(pressure)
    ug.GetPointData().SetActiveVectors("velocity")
    ug.GetPointData().SetActiveScalars("pressure")
    return ug


def main() -> None:
    ensure_dirs()
    out = DATA_DIR / "channel_flow.vtu"
    grid = build_channel_grid()
    write_unstructured_grid(out, grid)
    print(f"Wrote {out} ({grid.GetNumberOfPoints()} points, {grid.GetNumberOfCells()} cells)")


if __name__ == "__main__":
    main()
