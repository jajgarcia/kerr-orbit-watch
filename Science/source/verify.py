"""Check grid completeness, image dimensions and spectral grids."""
import csv
import math
import struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = root / "data"
angles = [20, 35, 55, 72, 87]
pairs = [f"a{a}_i{i}" for a in (0, 250, 500, 750, 998) for i in angles]
images = set()
curves = set()
reference = None
for key in pairs:
    binary = (data / f"disk_{key}.png").read_bytes()
    assert binary[:8] == bytes.fromhex("89504e470d0a1a0a")
    assert struct.unpack(">II", binary[16:24]) == (438, 438)
    images.add(binary)
for key in pairs + [f"x_i{i}" for i in angles]:
    with (data / f"{key}.csv").open() as stream:
        rows = csv.reader(stream)
        assert next(rows) == ["E_keV", "E2_dN_dE"]
        energy, flux = zip(*[tuple(map(float, row)) for row in rows])
    assert len(energy) == 1000 and 1 < energy[0] < 1.01 and 99 < energy[-1] < 100
    assert all(e1 < e2 for e1, e2 in zip(energy, energy[1:]))
    assert all(math.isfinite(f) and f > 0 for f in flux)
    if reference is None:
        reference = energy
    assert energy == reference
    curves.add(flux)
assert len(images) == 25 and len(curves) == 30
print("Verified 25 distinct images and 30 distinct spectra on a common energy grid.")
