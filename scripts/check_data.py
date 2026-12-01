"""Check data/letters.json and report which fields still need filling in."""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "letters.json"

OPTIONAL_FIELDS = (
    "handwritten_image",
    "place",
    "word.gurmukhi",
    "word.romanized",
    "word.english",
    "word.audio",
)
FILE_FIELDS = ("letter_audio", "handwritten_image", "word.audio")


def get(letter, field):
    value = letter
    for key in field.split("."):
        value = (value or {}).get(key)
    return value


def all_entries(data):
    return data["letters"] + data.get("vowels", [])


def kind_of(entry, data):
    """'Vowel' or 'Consonant'. The vowel carriers ੳ ਅ ੲ are never consonants."""
    in_vowels = any(entry["id"] == vowel["id"] for vowel in data.get("vowels", []))
    return "Vowel" if in_vowels or entry.get("place") == "matra-vahak" else "Consonant"


def find_errors(data):
    errors = []
    letters = all_entries(data)
    places = data["places"]

    for key, count in Counter(letter["id"] for letter in letters).items():
        if count > 1:
            errors.append(f"duplicate id: {key}")

    # Anki keeps all media in one folder, so file names must not collide.
    media = {}
    for letter in letters:
        place = letter.get("place")
        if place and place not in places:
            errors.append(f"{letter['id']}: unknown place '{place}'")
        if not letter.get("letter_audio"):
            errors.append(f"{letter['id']}: letter_audio is missing")
        for field in FILE_FIELDS:
            path = get(letter, field)
            if not path:
                continue
            if not (ROOT / path).is_file():
                errors.append(f"{letter['id']}: {field} file not found: {path}")
            media.setdefault(Path(path).name, set()).add(path)

    for name, paths in media.items():
        if len(paths) > 1:
            errors.append(f"media name '{name}' used by: {', '.join(sorted(paths))}")
    return errors


def main():
    try:
        data = json.loads(DATA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"{DATA} not found. Run scripts/extract_letters.py first.")
    except json.JSONDecodeError as error:
        sys.exit(f"{DATA} is not valid JSON: {error}")

    letters = all_entries(data)
    kinds = Counter(kind_of(letter, data) for letter in letters)
    print(f"{kinds['Consonant']} consonants, {kinds['Vowel']} vowels")
    print("Entries still missing each field:")
    for field in OPTIONAL_FIELDS:
        missing = sum(not get(letter, field) for letter in letters)
        note = " (optional)" if field == "word.english" else ""
        print(f"  {field}: {missing}{note}")

    errors = find_errors(data)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        sys.exit(1)
    print("No errors.")


if __name__ == "__main__":
    main()
