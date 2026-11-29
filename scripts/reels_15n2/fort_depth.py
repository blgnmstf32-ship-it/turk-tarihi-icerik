"""Prepare a depth-guided camera plate from a reviewed photograph of Rashid Fort."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scripts.motion_layers import estimate_depth
from scripts.preview_15n1.build import digest, write

SOURCE = "https://commons.wikimedia.org/wiki/Category:Qait_Bey_Fort_at_Rashid"
FORT_SHA = "dcee99607ea4ba9af8562a14c97b69b8f3ce2d1a773815d05f6dc1b2a56830cb"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("image", "model", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if digest(args.image) != FORT_SHA:
        raise ValueError("The reviewed Rashid Fort photograph changed")
    args.out.mkdir(exist_ok=True, parents=True)
    photo = args.out / "photo.jpg"
    with Image.open(args.image) as image:
        source = ImageOps.exif_transpose(image).convert("RGB")
        ImageOps.fit(source, (1080, 1920), Image.Resampling.LANCZOS,
                     centering=(.49, .48)).save(photo, quality=95)
    depth = args.out / "depth.png"
    license_receipt = {"commercial_use_reviewed": True, "license": "CC-BY-SA-4.0",
                       "source": SOURCE, "attribution": "Alexguide", "sha256": digest(photo)}
    result = estimate_depth(photo, license_receipt, args.model, depth)
    result["path"] = depth.name
    with Image.open(depth) as png:
        small = png.convert("F").resize((72, 128), Image.Resampling.BILINEAR)
        values = (np.asarray(small, dtype=np.float32) / 65535).round(5).ravel().tolist()
    write(args.out / "depth.json", {"width": 72, "height": 128, "values": values})
    write(args.out / "depth-receipt.json", {**result, "source_original_sha256": FORT_SHA,
                                          "license_receipt": license_receipt,
                                          "mesh_input_sha256": digest(args.out / "depth.json")})


if __name__ == "__main__":
    main()
