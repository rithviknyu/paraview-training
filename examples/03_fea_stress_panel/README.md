# Example 03 — FEA stress panel (von Mises + warp)

Synthetic **structural post-processing** case: stress concentration near a circular hole, with optional **Warp By Vector** using a displacement field.

## Pipeline

1. `generate_data.py` → `data/fea_stress_panel.vtu`
2. `visualize.py` → contour and exaggerated warp PNGs under `outputs/03_fea_stress_panel/`

## Run

```bash
make data
pvpython examples/03_fea_stress_panel/visualize.py
```

## Validation

Peak `von_mises` on the mesh must be ≥ 2.9 (stress concentration at the hole).
