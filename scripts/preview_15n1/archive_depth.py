"""Prepare the reviewed Edfu crop and estimate mesh depth on CPU."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scripts.motion_layers import estimate_depth
from scripts.preview_15n1.build import digest, write

PAGE = "https://commons.wikimedia.org/wiki/File:Temple_of_Edfu,_Columns,_Egypt.jpg"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("original", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("model", type=Path)
    cli.add_argument("--source-sha256", required=True)
    args = cli.parse_args()
    if digest(args.original) != args.source_sha256:
        raise ValueError("The rights-reviewed photo fingerprint changed")
    args.output.mkdir(exist_ok=True, parents=True)
    photo = args.output / "photo.jpg"
    with Image.open(args.original) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGB")
        width, height = source.size
        # Compose on the lit column shafts above the modern supports.
        crop = source.crop((0, 0, width, round(height * .78)))
        ImageOps.fit(crop, (1080, 1920), Image.Resampling.LANCZOS,
                     centering=(.54, .42)).save(photo, quality=95)
    depth = args.output / "depth.png"
    license_receipt = {"commercial_use_reviewed": True, "license": "CC-BY-4.0",
                       "source": PAGE, "attribution": "Vyacheslav Argenberg", "sha256": digest(photo)}
    receipt = estimate_depth(photo, license_receipt, args.model, depth)
    receipt["original_asset_sha256"] = args.source_sha256
    receipt["path"] = depth.name
    with Image.open(depth) as png:
        small = png.convert("F").resize((72, 128), Image.Resampling.BILINEAR)
        values = (np.asarray(small, dtype=np.float32) / 65535).round(5).ravel().tolist()
    write(args.output / "depth.json", {"width": 72, "height": 128, "values": values})
    write(args.output / "depth-receipt.json", {**receipt, "asset": license_receipt,
                                              "mesh_input_sha256": digest(args.output / "depth.json")})


if __name__ == "__main__":
    main()
