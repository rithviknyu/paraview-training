# Example 02 — Temporal slices (PVD time series)

Propagating scalar `temperature` on a 2D grid; exported as PVD + per-timestep VTU.

## Pipeline

1. `generate_data.py` — writes `data/temporal.pvd` and `data/temporal/field_*.vtu`.
2. `visualize.py` — slice filter + one PNG per timestep under `outputs/02_temporal_slices/`.

## Run

```bash
make data
pvpython examples/02_temporal_slices/visualize.py
```

## Validation

Expects 5 frames listed in `outputs/02_temporal_slices/frames.txt`.
