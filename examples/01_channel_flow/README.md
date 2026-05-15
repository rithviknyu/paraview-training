# Example 01 — Channel flow (steady VTU)

Synthetic 2D Poiseuille-like velocity field on a structured quad mesh.

## Pipeline

1. `generate_data.py` — writes `data/channel_flow.vtu` (VTK only, no GUI).
2. `visualize.py` — `pvpython` colormap render → `outputs/01_channel_flow/velocity_magnitude.png`.

## Run

```bash
make data
make render   # or: pvpython examples/01_channel_flow/visualize.py
```

## Validation

`scripts/validate_outputs.py` checks `max|velocity| ≈ 1.0` and non-empty PNG output.
