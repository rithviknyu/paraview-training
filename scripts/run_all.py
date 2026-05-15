#!/usr/bin/env python3
"""Single entrypoint for batch runs (invoked locally or in CI)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def run(cmd: list[str], *, label: str) -> None:
    print(f"\n==> {label}")
    print("    ", " ".join(cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def main() -> None:
    run([PY, "examples/01_channel_flow/generate_data.py"], label="generate 01_channel_flow")
    run([PY, "examples/02_temporal_slices/generate_data.py"], label="generate 02_temporal_slices")
    run([PY, "examples/03_fea_stress_panel/generate_data.py"], label="generate 03_fea_stress_panel")

    pvpython = "pvpython"
    try:
        subprocess.run(["which", pvpython], check=True, capture_output=True)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            "pvpython not on PATH. Activate conda env: conda activate paraview-training"
        ) from exc

    run([pvpython, "examples/01_channel_flow/visualize.py"], label="render 01_channel_flow")
    run([pvpython, "examples/02_temporal_slices/visualize.py"], label="render 02_temporal_slices")
    run([pvpython, "examples/03_fea_stress_panel/visualize.py"], label="render 03_fea_stress_panel")
    run([PY, "scripts/validate_outputs.py"], label="validate outputs")


if __name__ == "__main__":
    main()
