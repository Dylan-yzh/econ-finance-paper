# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Optional local format conversion of two pinned ggmapcn files. No network access."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import warnings

FILES = {
    "province": ("China_sheng.rda", "dd08fd8b4fd04175d146d90a5ba41d1534601476429075aceb1517bb6d039b85"),
    "city": ("China_shi.rda", "b6e47eb36437066ddbe51ae6db4c9f4a9bbc1e116c08f501e3239ef6c35d0182"),
}


def convert(folder, level):
    import rdata
    name, expected = FILES[level]
    raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Check the source version of " + name)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Missing constructor for R class.*")
        df, = rdata.read_rda(BytesIO(raw)).values()
    objects = []
    names = df.name_cn if level == "province" else df.name
    for title, code, geom in zip(names, df.gb, df.geometry):
        if code:
            kind = "MultiPolygon"
            coords = [[ring.tolist() for ring in poly] for poly in geom]
        else:
            kind = "MultiLineString"
            coords = [line.tolist() for line in geom]
        objects.append(dict(type="Feature", properties=dict(name=str(title), gb=str(code)),
                            geometry=dict(type=kind, coordinates=coords)))
    collection = dict(type="FeatureCollection", features=objects)
    return json.dumps(collection, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="Directory containing the two local RDA files")
    cli.add_argument("output", type=Path, help="New local directory outside the repository")
    args = cli.parse_args()
    converted = {k: convert(args.folder, k) for k in FILES}
    args.output.mkdir(parents=True, exist_ok=False)
    for key, text in converted.items():
        p = args.output / (key + ".geojson")
        with p.open("xb") as stream:
            stream.write(text.encode("utf-8"))
        print(key, hashlib.sha256(p.read_bytes()).hexdigest())
