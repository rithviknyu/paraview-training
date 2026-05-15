"""VTK writers used by synthetic dataset generators (no ParaView import)."""

from pathlib import Path

import vtk


def write_unstructured_grid(path: Path, grid: vtk.vtkUnstructuredGrid) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = vtk.vtkXMLUnstructuredGridWriter()
    writer.SetFileName(str(path))
    writer.SetInputData(grid)
    if writer.Write() != 1:
        raise RuntimeError(f"Failed to write VTU: {path}")


def write_pvd_manifest(path: Path, entries: list[tuple[float, Path]]) -> None:
    """Write a ParaView Data (PVD) time-series manifest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        '<?xml version="1.0"?>',
        '<VTKFile type="Collection" version="0.1" byte_order="LittleEndian">',
        "  <Collection>",
    ]
    for timestep, vtu_path in entries:
        rel = vtu_path.relative_to(path.parent).as_posix()
        lines.append(f'    <DataSet timestep="{timestep:g}" group="" part="0" file="{rel}"/>')
    lines.extend(["  </Collection>", "</VTKFile>"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
