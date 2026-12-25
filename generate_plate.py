# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "trimesh", "manifold3d"]
# ///
"""Generate the BTicino Magic 3+3 cover plates (all dimensions in mm).

Run with:  uv run generate_plate.py [--help]

Modelling frame: X = 114 mm side (screws and clips left/right), Y = 116 mm
side, Z = 0 at the wall, Z = HEIGHT at the visible face. The STL files are
exported face down, which is the orientation they should be printed in.
"""
import argparse
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh

# Outer shell: measured on the original plate, widest at the wall, narrowest at the face
BASE = (114.0, 116.0)
TOP = (113.0, 113.0)
HEIGHT = 7.0          # from the first printed version
FACE = 1.2            # face thickness, from the first printed version
WALL = 1.6            # rim thickness, from real.stl (4 lines with a 0.4 mm nozzle)
EDGE_R = 1.0          # rounding between face and rim, from the first printed version
INNER_R = 1.4         # rounding inside the rim, from the first printed version
CORNER_R = 2.0

# Switch windows: 2 rows of 3
WINDOW_W = 17.5       # measured
COLUMN_PITCH = 23.4   # from the photos
WINDOW_R = 1.5        # from the photos
WINDOW_EDGE_R = 0.5   # from the first printed version

# Recessed screw seats: 6 mm head, 3 mm shank
POCKET_D = 7.0
POCKET_DEPTH = 1.4    # straight part, followed by a 45 degree cone down to HOLE_D
HOLE_D = 4.0          # leaves 0.5 mm of play around the shank
BOSS_D = 9.8
BOSS_TIP_D = 7.0
BOSS_DEPTH = 3.6      # from the face to the back of the boss

# Side clips: a half-round rib inside the rim, above a notch, at each window row
CLIP_R = 0.9
CLIP_LENGTH = 17.0
CLIP_Z = 2.9          # height of the rib axis above the wall
NOTCH_W = 8.7
NOTCH_H = 2.0

SEG = 96

# file name -> (screw seats, side clips)
VARIANTS = {
    "bticino-x6-screws.stl": (True, False),
    "bticino-x6-screws-clips.stl": (True, True),
    "bticino-x6-clips.stl": (False, True),
    "bticino-x6-plain.stl": (False, False),
}


def rounded_rect(w, h, r, z):
    """Points of a w x h rectangle with corner radius r, at height z."""
    a = np.linspace(0, np.pi / 2, 13)
    pts = []
    for k, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        t = a + k * np.pi / 2
        pts.append(np.c_[sx * (w / 2 - r) + r * np.cos(t), sy * (h / 2 - r) + r * np.sin(t)])
    p = np.vstack(pts)
    return np.c_[p, np.full(len(p), z)]


def shell(inset, z_top, r_edge, r_corner, z_bottom=0.0):
    """Convex drafted block following the plate outline, inset by `inset`."""
    z_round = HEIGHT - EDGE_R                    # TOP is measured here, where rounding starts
    def size(z):
        k = z / z_round
        return [b + (t - b) * k - 2 * inset for b, t in zip(BASE, TOP)]
    layers = [rounded_rect(*size(z_bottom), r_corner, z_bottom)]
    for t in np.linspace(0, np.pi / 2, 17):
        z = z_top - r_edge * (1 - np.sin(t))
        w, h = size(z_top - r_edge)
        d = 2 * r_edge * (1 - np.cos(t))
        layers.append(rounded_rect(w - d, h - d, max(r_corner - d / 2, 0.3), z))
    return mf.Manifold.hull_points(np.vstack(layers))


def window(length):
    """Cutter for one switch window, flared to round the visible edge."""
    cut = mf.Manifold.hull_points(np.vstack([
        rounded_rect(WINDOW_W, length, WINDOW_R, z) for z in (-1, HEIGHT + 1)]))
    prev = None
    for t in np.linspace(0, np.pi / 2, 9):
        d = WINDOW_EDGE_R * (1 - np.cos(t))
        z = HEIGHT - WINDOW_EDGE_R * (1 - np.sin(t))
        ring = rounded_rect(WINDOW_W + 2 * d, length + 2 * d, WINDOW_R + d, z)
        if prev is not None:
            cut += mf.Manifold.hull_points(np.vstack([prev, ring]))
        prev = ring
    lid = prev.copy()
    lid[:, 2] = HEIGHT + 1
    return cut + mf.Manifold.hull_points(np.vstack([prev, lid]))


def cylinder(z0, z1, d0, d1=None):
    return mf.Manifold.cylinder(z1 - z0, d0 / 2, (d1 or d0) / 2, SEG).translate([0, 0, z0])


def add_screw_seats(plate, screw_x, screw_y):
    z_back = HEIGHT - BOSS_DEPTH
    z_mid = HEIGHT - 2.0
    z_seat = HEIGHT - POCKET_DEPTH
    z_cone = z_seat - (POCKET_D - HOLE_D) / 2
    boss = cylinder(z_mid, HEIGHT - 0.1, BOSS_D) + cylinder(z_back, z_mid, BOSS_TIP_D, BOSS_D)
    # the cutters overlap slightly so that no coincident faces are left behind
    seat = (cylinder(z_seat, HEIGHT + 1, POCKET_D)
            + cylinder(z_cone, z_seat, HOLE_D, POCKET_D)
            + cylinder(-1, HEIGHT, HOLE_D))
    spots = [(sx * screw_x / 2, sy * screw_y / 2, 0) for sx in (-1, 1) for sy in (-1, 1)]
    for p in spots:
        plate += (boss - cylinder(HEIGHT - 0.1, HEIGHT, BOSS_D)).translate(p)
    for p in spots:
        plate -= seat.translate(p)
    return plate


def add_clips(plate, row_pitch):
    x_wall = BASE[0] / 2 + (TOP[0] - BASE[0]) / 2 * CLIP_Z / (HEIGHT - EDGE_R) - WALL
    rib = (mf.Manifold.cylinder(CLIP_LENGTH, CLIP_R, CLIP_R, SEG, True)
           .rotate([90, 0, 0]).translate([x_wall, 0, CLIP_Z]))
    notch = mf.Manifold.cube([10, NOTCH_W, NOTCH_H + 1], True).translate([BASE[0] / 2, 0, (NOTCH_H - 1) / 2])
    for side in (0, 180):
        for row in (-0.5, 0.5):
            y = row * row_pitch
            plate += rib.rotate([0, 0, side]).translate([0, y, 0])
            plate -= notch.rotate([0, 0, side]).translate([0, y, 0])
    return plate


def build(window_length=34.0, row_pitch=45.9, screw_x=96.4, screw_y=45.9, screws=True, clips=False):
    plate = shell(0, HEIGHT, EDGE_R, CORNER_R)
    plate -= shell(WALL, HEIGHT - FACE, INNER_R, 1.0, z_bottom=-1.0)
    if screws:
        plate = add_screw_seats(plate, screw_x, screw_y)
    if clips:
        plate = add_clips(plate, row_pitch)

    cut = window(window_length)
    for col in (-1, 0, 1):
        for row in (-0.5, 0.5):
            plate -= cut.translate([col * COLUMN_PITCH, row * row_pitch, 0])
    return plate


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--window-length", type=float, default=34.0, help="long side of a switch window (default 34)")
    ap.add_argument("--row-pitch", type=float, default=45.9, help="distance between the two window rows (default 45.9)")
    ap.add_argument("--screw-x", type=float, default=96.4, help="screw spacing along the 114 mm side (default 96.4)")
    ap.add_argument("--screw-y", type=float, default=45.9, help="screw spacing along the 116 mm side (default 45.9)")
    ap.add_argument("--output-dir", default="stl", help="folder for the STL files (default stl)")
    a = ap.parse_args()
    if a.row_pitch - a.window_length < 3:
        ap.error("the bar between the two window rows would be thinner than 3 mm")

    out = Path(a.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, (screws, clips) in VARIANTS.items():
        plate = build(a.window_length, a.row_pitch, a.screw_x, a.screw_y, screws, clips)
        plate = plate.rotate([180, 0, 0]).translate([0, 0, HEIGHT])   # face down for printing
        g = plate.to_mesh()
        mesh = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
        if not mesh.is_watertight or len(plate.decompose()) != 1:
            raise SystemExit(f"{name}: generated mesh is not a single watertight solid")
        mesh.export(out / name)
        print(f"{out / name}: size {mesh.extents.round(2).tolist()} mm, volume {mesh.volume / 1000:.1f} cm3")


if __name__ == "__main__":
    main()
