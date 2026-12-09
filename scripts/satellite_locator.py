"""A real satellite "where is it" shot: a slow descent onto the place on NASA Blue Marble imagery.

NASA Blue Marble Next Generation (July 2004, 500 m per pixel) is public domain. The tile that holds
the place is downloaded once, a 9:16 window centred on the place is cut out, and FFmpeg renders a
smooth 3x push-in with a location ring and a label. The result is ordinary licensed footage.
"""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-base/july/"
PAGE = "https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/"
PX_PER_DEGREE = 240  # 21600 px per 90 degrees
WINDOW = (3240, 5760)
SECONDS = 8
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def location(topic_id):
    return json.loads((ROOT / "data" / "topic_locations.json").read_text(encoding="utf-8")).get(topic_id)


def tile_for(lat, lon):
    column = "ABCD"[min(3, int((lon + 180) // 90))]
    row = "1" if lat >= 0 else "2"
    left = -180 + 90 * "ABCD".index(column)
    top = 90 if row == "1" else 0
    return f"world.200407.3x21600x21600.{column}{row}.jpg", left, top


def window(lat, lon):
    """Crop box inside the tile, or None when the place sits too close to the tile edge."""
    name, left, top = tile_for(lat, lon)
    x = (lon - left) * PX_PER_DEGREE
    y = (top - lat) * PX_PER_DEGREE
    width, height = WINDOW
    box = (round(x - width / 2), round(y - height / 2), round(x + width / 2), round(y + height / 2))
    if box[0] < 0 or box[1] < 0 or box[2] > 21600 or box[3] > 21600:
        return name, None
    return name, box


def make(topic_id, folder, *, download=None):
    """Write locator.mp4 + locator.jpg into folder and return a receipt, or None if not possible."""
    place = location(topic_id)
    if not place:
        return None
    name, box = window(place["lat"], place["lon"])
    if not box:
        return None
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    cached = folder / "locator.json"
    if cached.is_file() and (folder / "locator.mp4").is_file():
        return json.loads(cached.read_text())
    tile = folder / name
    (download or _download)(BASE + name, tile)
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(tile) as image:
        crop = image.crop(box).convert("RGB")
    still = folder / "locator-source.jpg"
    crop.save(still, quality=93)
    tile.unlink(missing_ok=True)
    clip, poster = folder / "locator.mp4", folder / "locator.jpg"
    width, height = WINDOW
    frames = SECONDS * 30
    # Ease-out push-in to 3x over the first six seconds, then a short hold (zoompan: one output frame
    # per looped input frame; x/y keep the place in the centre).
    zoom = f"1+2*(1-pow(1-min(on/{(SECONDS - 2) * 30},1),3))"
    label = place["label"].replace(":", r"\:").replace("'", r"\'")
    graph = (f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1,"
             "eq=contrast=1.08:saturation=1.12,"
             "drawbox=x=516:y=936:w=48:h=48:color=0xffd27a@0.95:t=5,"
             f"drawtext=fontfile={FONT}:text='{label}':fontcolor=white:fontsize=54:borderw=4:bordercolor=0x000000@0.75:"
             "x=(w-text_w)/2:y=1010,"
             f"drawtext=fontfile={FONT}:text='UYDU GÖRÜNTÜSÜ · NASA':fontcolor=0xffffff@0.8:fontsize=28:"
             "borderw=3:bordercolor=0x000000@0.7:x=(w-text_w)/2:y=1080,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(still),
                    "-frames:v", str(frames),
                    "-vf", graph, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-movflags", "+faststart", str(clip)], check=True, timeout=600)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(clip), "-frames:v", "1", str(poster)],
                   check=True, timeout=60)
    still.unlink(missing_ok=True)
    receipt = {"file": poster.name, "video": clip.name, "title": f"{place['label']} satellite locator",
            "artist": "NASA Earth Observatory (Blue Marble NG)", "license": "Kamu malı (NASA)",
            "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
            "description_url": PAGE, "query": "satellite locator", "framing": "satellite_locator",
            "source_collection": "nasa"}
    cached.write_text(json.dumps(receipt, ensure_ascii=False))
    return receipt


def _download(url, target):
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "600", "-o", str(target), url], check=True)
