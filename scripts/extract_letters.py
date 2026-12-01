"""Create data/letters.json from the saved Discover Sikhism page.

Run once. The data file is edited by hand afterwards, so this script refuses
to overwrite it.
"""

import json
import sys
import unicodedata
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "data" / "Learn Punjabi_ Gurmukhi Alphabet _ Discover Sikhism.html"
OUTPUT = ROOT / "data" / "letters.json"


def letter_id(character):
    """Build an id from Unicode names, e.g. 'ka', 'tta', 'kha-nukta'."""
    parts = []
    for codepoint in character:
        name = unicodedata.name(codepoint)
        for prefix in ("GURMUKHI ", "LETTER ", "SIGN "):
            name = name.removeprefix(prefix)
        parts.append(name.lower().replace(" ", "-"))
    return "-".join(parts)


def extract_letters(html):
    soup = BeautifulSoup(html, "html.parser")
    letters = []
    seen = set()
    for cell in soup.find_all("td"):
        glyph = cell.find(class_="punj1")
        details = cell.find_all(class_="punj2")
        link = cell.find("a", href=lambda href: href and href.endswith(".mp3"))
        if not (glyph and len(details) >= 2 and link):
            continue
        # The page encodes dotted letters inconsistently, so normalize them.
        character = unicodedata.normalize("NFC", glyph.get_text(strip=True))
        if not character or character in seen:
            continue
        seen.add(character)
        letters.append(
            {
                "id": letter_id(character),
                "order": len(letters) + 1,
                "character": character,
                "name": details[0].get_text(strip=True),
                "sound": details[1].get_text(strip=True),
                "letter_audio": "audio/" + link["href"].split("/")[-1],
                "handwritten_image": None,
                "place": None,
                "word": {
                    "gurmukhi": None,
                    "romanized": None,
                    "english": None,
                    "audio": None,
                },
            }
        )
    return letters


def main():
    if OUTPUT.exists():
        sys.exit(f"{OUTPUT} already exists; not overwriting it.")
    letters = extract_letters(PAGE.read_text(encoding="utf-8"))
    if not letters:
        sys.exit(f"No letters found in {PAGE}.")
    OUTPUT.parent.mkdir(exist_ok=True)
    data = {"places": {}, "letters": letters}
    OUTPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(letters)} letters to {OUTPUT}")


if __name__ == "__main__":
    main()
