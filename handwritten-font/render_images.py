"""Draw every letter and vowel in a handwritten font and link the images.

Safe to rerun, for example with --font to switch variants. Images you linked
yourself (any other file name) are left alone.
"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parent
DATA = ROOT / "data" / "letters.json"
DEFAULT_FONT = FOLDER / "raajaa" / "raajaa_5.ttf"
# Letters drawn with another variant, by id. These apply even with --font.
# nna: the small loop fills in at medium weight.
FONT_OVERRIDES = {"nna": FOLDER / "raajaa" / "raajaa_3.ttf"}
FONT_SIZE = 300
PADDING = 40


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, default=DEFAULT_FONT)
    args = parser.parse_args()

    # Without Raqm, vowel signs and dots can be drawn in the wrong place.
    if not features.check("raqm"):
        sys.exit("This Pillow install lacks Raqm, which Gurmukhi layout needs.")
    for path in (args.font, *FONT_OVERRIDES.values()):
        if not path.is_file():
            sys.exit(f"Font not found: {path}\nDownload it first; see 'Download these first' in the README.")

    data = json.loads(DATA.read_text(encoding="utf-8"))
    entries = data["letters"] + data.get("vowels", [])
    fonts = {
        e["id"]: ImageFont.truetype(
            str(FONT_OVERRIDES.get(e["id"], args.font)),
            FONT_SIZE,
            layout_engine=ImageFont.Layout.RAQM,
        )
        for e in entries
    }

    targets = []
    for entry in entries:
        path = f"handwritten-font/images/handwritten_{entry['id']}.png"
        if entry["handwritten_image"] in (None, path):
            targets.append((entry, path))
    if not targets:
        print("Nothing to draw.")
        return

    # One canvas size and baseline for all, measured over every character so
    # that images line up and no vowel sign is clipped.
    boxes = {
        e["id"]: fonts[e["id"]].getbbox(e["character"], anchor="ls") for e in entries
    }
    top = min(box[1] for box in boxes.values())
    bottom = max(box[3] for box in boxes.values())
    width = max(box[2] - box[0] for box in boxes.values())
    side = max(width, bottom - top) + 2 * PADDING
    baseline = (side - (bottom - top)) // 2 - top

    (FOLDER / "images").mkdir(exist_ok=True)
    for entry, path in targets:
        left, _, right, _ = boxes[entry["id"]]
        image = Image.new("L", (side, side), "white")
        x = (side - (right - left)) // 2 - left
        ImageDraw.Draw(image).text(
            (x, baseline),
            entry["character"],
            font=fonts[entry["id"]],
            fill="black",
            anchor="ls",
        )
        image.save(ROOT / path, optimize=True)
        entry["handwritten_image"] = path

    DATA.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Drew {len(targets)} images with {args.font.name}")


if __name__ == "__main__":
    main()
