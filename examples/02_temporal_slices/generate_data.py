#!/usr/bin/env python3
"""Time-varying scalar field exported as PVD + per-timestep VTU files."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import vtk

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from lib.paths import DATA_DIR, ensure_dirs  # noqa: E402
from lib.vtk_io import write_pvd_manifest, write_unstructured_grid  # noqa: E402

TIMESTEPS = [0.0, 0.25, 0.5, 0.75, 1.0]
NX, NY = 60, 60


def build_timestep_grid(t: float) -> vtk.vtkUnstructuredGrid:
    x = np.linspace(-2.0, 2.0, NX)
    y = np.linspace(-2.0, 2.0, NY)
    xx, yy = np.meshgrid(x, y, indexing="ij")

    ug = vtk.vtkUnstructuredGrid()
    points = vtk.vtkPoints()
    points.SetNumberOfPoints(NX * NY)
    temperature = vtk.vtkDoubleArray()
    temperature.SetName("temperature")
    temperature.SetNumberOfTuples(NX * NY)

    idx = 0
    for j in range(NY):
        for i in range(NX):
            xi, yj = float(xx[i, j]), float(yy[i, j])
            points.SetPoint(idx, xi, yj, 0.0)
            r2 = xi * xi + yj * yj
            temperature.SetValue(idx, np.sin(r2 - 4.0 * np.pi * t))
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
    ug.GetPointData().SetScalars(temperature)
    return ug


def main() -> None:
    ensure_dirs()
    series_dir = DATA_DIR / "temporal"
    series_dir.mkdir(parents=True, exist_ok=True)

    entries: list[tuple[float, Path]] = []
    for t in TIMESTEPS:
        vtu = series_dir / f"field_{t:.2f}.vtu"
        write_unstructured_grid(vtu, build_timestep_grid(t))
        entries.append((t, vtu))
        print(f"Wrote {vtu}")

    pvd = DATA_DIR / "temporal.pvd"
    write_pvd_manifest(pvd, entries)
    print(f"Wrote {pvd} ({len(entries)} timesteps)")


if __name__ == "__main__":
    main()
