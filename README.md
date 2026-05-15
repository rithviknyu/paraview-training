# ParaView Training — Production Batch Pipelines

[![CI](https://github.com/YOUR_USERNAME/paraview-training/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/paraview-training/actions/workflows/ci.yml)

Headless, reproducible **ParaView** workflows for scientific visualization — structured for portfolio review and CI. Each example is a complete **data → render → validate** pipeline with pinned dependencies, Docker, and numeric checks.

> Replace `YOUR_USERNAME` in the badge URL after you push to GitHub.

## Highlights (portfolio)

| Capability | How this repo demonstrates it |
|------------|----------------------------------|
| Batch / headless | `pvpython` scripts, no GUI required |
| Reproducibility | Conda `environment.yml`, `Dockerfile`, pinned ParaView 5.12 |
| Data contracts | Synthetic VTK/VTU + PVD time series in `data/` |
| QA | `scripts/validate_outputs.py` — numeric tolerances + artifact size checks |
| CI | GitHub Actions builds Docker image and runs `make all` |
| Layout | One folder per use case under `examples/` |

## Repository layout

```
paraview-training/
├── examples/
│   ├── 01_channel_flow/      # Steady VTU, velocity colormap
│   ├── 02_temporal_slices/   # PVD time series, slice + frame export
│   └── 03_fea_stress_panel/  # FEA von Mises + warp deformation
├── scripts/
│   ├── lib/                  # Shared paths + VTK I/O
│   ├── validate_outputs.py
│   └── run_all.py
├── data/                     # Generated VTU/PVD (gitignored blobs)
├── outputs/                  # PNG renders (gitignored)
├── environment.yml           # conda-forge: paraview, vtk, numpy
├── Dockerfile
├── Makefile
└── .github/workflows/ci.yml
```

## Quick start

### Prerequisites

- [Miniforge](https://github.com/conda-forge/miniforge) or Miniconda (recommended)
- Optional: Docker for identical CI runs locally

### Local (conda)

```bash
cd paraview-training
make setup          # creates env: paraview-training
conda activate paraview-training
make all            # data → render → validate
```

Outputs:

- `outputs/01_channel_flow/velocity_magnitude.png`
- `outputs/02_temporal_slices/frame_*.png`
- `outputs/03_fea_stress_panel/von_mises_*.png`

### Docker (matches CI)

```bash
docker build -t paraview-training:local .
docker run --rm -v "$(pwd)/outputs:/workspace/outputs" paraview-training:local make all
```

## Examples

| # | Case | Input | Output |
|---|------|-------|--------|
| 01 | Channel flow | `data/channel_flow.vtu` | Velocity screenshot + VTU numeric check |
| 02 | Temporal slices | `data/temporal.pvd` | 5 slice frames + manifest |
| 03 | FEA stress panel | `data/fea_stress_panel.vtu` | von Mises contour + warped view |

See per-example READMEs in `examples/*/README.md`.

## Development

```bash
make lint           # ruff
make data           # VTK generators only (fast)
make render         # requires pvpython
make validate
make ci-local       # lint + full pipeline
```

Single entrypoint:

```bash
conda activate paraview-training
python scripts/run_all.py
```

## CI

On every push/PR, GitHub Actions:

1. Lints Python with **ruff** (conda env).
2. Builds the **Docker** image and runs `make all` headlessly.
3. Uploads PNG artifacts from `outputs/` (when present on the runner).

## Extending for your portfolio

Add a new example by copying the pattern:

1. `examples/NN_name/generate_data.py` — VTK-only dataset (or document external download).
2. `examples/NN_name/visualize.py` — `paraview.simple` batch script.
3. Register paths in `Makefile` and `scripts/validate_outputs.py`.
4. Add 2–3 screenshots to your portfolio site; link this repo.

## License

MIT — see [LICENSE](LICENSE).

## Author

**Your Name** — [LinkedIn](https://linkedin.com/in/yourprofile) · [Email](mailto:you@example.com)

_Update the author block before publishing._
