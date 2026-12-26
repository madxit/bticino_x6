# BTicino Magic 3+3 cover plate

3D-printable replacement for a metal wall plate. See `README.md` for the public documentation.
The user writes in Italian; the README and code are in English.

## Workflow

- `uv run generate_plate.py` regenerates the four STL files in `stl/` and the four-colour 3MF files in `3mf/`. Never edit them by hand: change the script.
- If a dimension changes, update the script defaults, the generated files, the README tables and, if the shape changes visibly, `media/images/` and `media/video/`.
- Model frame: X = 114 mm side (screws and clips left/right), Y = 116 mm side, Z = 0 at the wall. STL files are exported face down.
- Order chosen by the user everywhere (files, README, images, video): 1-plain, 2-screws, 3-clips, 4-screws-clips. The number in the file name keeps it.
- File names are burned into the videos and the `variants*.jpg` images: a rename means rendering them again. The render script is not in the repository.
- "Senza buchi" variants have no screw seats; the six switch windows stay in all variants (confirmed by the user).

## Measurements given by the user (mm, by hand on the original)

The user described the plate with the screws at the top and bottom, i.e. rotated 90 degrees from the model frame.

| Feature | Value | Model axis |
|---|---|---|
| "Top" side, widest / narrowest | 116 / 113 | Y |
| "Lateral" side, widest / narrowest | 114 / 113 | X |
| Switch window | 39 x 17.5 | Y x X |
| Screw head / shank | 6 / 3 | |

The 39 is wrong (perhaps 34 was meant): the photos, `real_front.stl` and v1 all contradict it. Do not use it.

## Derived from the photos

Perspective-corrected from one front and two back photos, scaled to the 114 x 116 base and 113 face, allowing for parallax. Scale uncertainty is about 0.7%.

- Windows 17.1 x 33.6; the model uses 17.5 x 34 for clearance
- Column pitch 23.4, row pitch 45.9
- Screws 96.4 (X) x 45.9 (Y), centred on the window rows
- Original height about 5.8; the model keeps the 7 of v1

## Four-colour 3MF files

- Requested by the user: 7 equal bands, 4 colours, A B C D A B C from corner to corner, edges at 45 degrees, rising to the right when seen from the front with the screws at the top and bottom (falling in the model frame). The coloured images and video use that orientation. The four actual colours were chosen by Claude.
- One solid per colour, cut through the full thickness. Bambu Studio and OrcaSlicer read the filaments from `Metadata/model_settings.config`; PrusaSlicer reads them from `Metadata/Slic3r_PE_model.config` and sees four separate objects.
- Checked on 2026-12-26 from the command line with OrcaSlicer 2.5.4, Bambu Studio 2.9.2 (both import only) and PrusaSlicer 2.9.8 (sliced: 35 layers, about 105 filament changes).

## Reference models

`reference/real*.stl` have no real-world scale (side is about 0.85 units).
`real_front.stl` is the most reliable. `real.stl` has wrong windows, and `real_back.stl` has distorted ones. `real_front` and `real_back` stand upright: the plate plane is XZ.

## History

- v1: 118 x 134 x 7, windows 17.5 x 33.5, column pitch 23.25, row pitch 50, side clips, no screws. Printed by the user, "fairly close" fit.
- v3 was wrong (39 mm windows, screws 92.2 x 44.5). v4 is now `stl/bticino-x6-2-screws.stl`.
- The user approved the recessed screw seat design. The hole was later widened from 3.6 to 4 mm for tolerance.
- Clips copy v1: half-round rib, radius 0.9, length 17, axis at Z 2.9, over an 8.7 x 2 notch. Tip-to-tip distance is 108.5, against 111.8 on v1.
- v1-v4, the `magic_*` models, `Prompts.txt` and the full-resolution photos were moved to the macOS Trash on 2026-12-25 (`bticino_x6_archive_20261225_182037`). They were never in git.

## Open points

- None of the current plates, single colour or four colours, has been test-printed. Clip grip is untested.
- Still to confirm on the original: screw spacing 96.4 and total height (6 or 7).
- No licence chosen yet (CC BY 4.0 was suggested).
- The original photos contain GPS data: strip metadata before adding any to the repository.
