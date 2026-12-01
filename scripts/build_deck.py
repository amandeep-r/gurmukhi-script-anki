"""Build build/Punjabi Gurmukhi Script (with Audio).apkg from data/letters.json.

Import the file into Anki. Rebuilding and importing again updates the same
notes, so review history is kept.
"""

import html
import json
import sys
from pathlib import Path

import genanki

from check_data import DATA, ROOT, all_entries, find_errors, kind_of

OUTPUT = ROOT / "build" / "Punjabi Gurmukhi Script (with Audio).apkg"

# Anki matches imports on these ids. Never change them.
MODEL_ID = 1731480265
DECK_ID = 1519076342

FIELDS = (
    "Id",
    "Kind",
    "Character",
    "Name",
    "NameGurmukhi",
    "Sound",
    "LetterAudio",
    "Handwritten",
    "Sign",
    "SignExample",
    "Place",
    "PlaceDescription",
    "Word",
    "WordRomanized",
    "WordEnglish",
    "WordAudio",
)

CHARACTER = '<div class="gurmukhi character">{{Character}}</div>'

NAME = """
<div class="name">{{Name}}{{#NameGurmukhi}} <span class="gurmukhi">{{NameGurmukhi}}</span>{{/NameGurmukhi}}</div>
<div class="kind">{{Kind}}</div>
<div>Sound: <b>{{Sound}}</b></div>
"""

DETAILS = """
{{#Handwritten}}<div class="handwritten">{{Handwritten}}</div>{{/Handwritten}}
{{#SignExample}}
<div class="section">
  {{#Sign}}Sign: <span class="gurmukhi sign">{{Sign}}</span><br>{{/Sign}}
  {{^Sign}}No vowel sign<br>{{/Sign}}
  On ਕ: <span class="gurmukhi sign">{{SignExample}}</span>
</div>
{{/SignExample}}
{{#Place}}
<div class="section">
  <b>{{Place}}</b><br>{{PlaceDescription}}
</div>
{{/Place}}
{{#Word}}
<div class="section">
  <div class="gurmukhi word">{{Word}}</div>
  <div>{{WordRomanized}}{{#WordEnglish}} — {{WordEnglish}}{{/WordEnglish}}</div>
  {{WordAudio}}
</div>
{{/Word}}
"""

TEMPLATES = [
    {
        "name": "Letter to sound",
        "qfmt": CHARACTER,
        "afmt": "{{FrontSide}}<hr id=answer>" + NAME + "{{LetterAudio}}" + DETAILS,
    },
    {
        "name": "Audio to letter",
        "qfmt": "<div>Which character is this?</div>{{LetterAudio}}",
        "afmt": "{{FrontSide}}<hr id=answer>" + CHARACTER + NAME + DETAILS,
    },
]

CSS = """
.card { font-family: sans-serif; font-size: 20px; text-align: center; }
.gurmukhi { font-family: "Noto Sans Gurmukhi", sans-serif; }
.kind { font-size: 14px; opacity: 0.6; text-transform: uppercase; margin-bottom: 4px; }
.character { font-size: 120px; line-height: 1.4; }
.name { font-size: 26px; }
.sign { font-size: 40px; }
.word { font-size: 48px; }
.section { margin-top: 24px; }
.handwritten img { max-width: 180px; margin-top: 16px; border-radius: 8px; }
"""


def text(value):
    return html.escape(value or "")


def sound(path):
    return f"[sound:{Path(path).name}]" if path else ""


def image(path):
    return f'<img src="{html.escape(Path(path).name)}">' if path else ""


def note_fields(entry, kind, places):
    place = places.get(entry.get("place"), {})
    word = entry["word"]
    values = {
        "Id": text(entry["id"]),
        "Kind": kind,
        "Character": text(entry["character"]),
        "Name": text(entry["name"]),
        "NameGurmukhi": text(entry.get("name_gurmukhi")),
        "Sound": text(entry["sound"]),
        "LetterAudio": sound(entry["letter_audio"]),
        "Handwritten": image(entry["handwritten_image"]),
        "Sign": text(entry.get("sign")),
        "SignExample": text(entry.get("sign_example")),
        "Place": text(place.get("label")),
        "PlaceDescription": text(place.get("description")),
        "Word": text(word["gurmukhi"]),
        "WordRomanized": text(word["romanized"]),
        "WordEnglish": text(word["english"]),
        "WordAudio": sound(word["audio"]),
    }
    return [values[field] for field in FIELDS]


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    errors = find_errors(data)
    if errors:
        sys.exit("Fix these first:\n" + "\n".join(errors))

    model = genanki.Model(
        MODEL_ID,
        "Gurmukhi character",
        fields=[{"name": field} for field in FIELDS],
        templates=TEMPLATES,
        css=CSS,
        sort_field_index=FIELDS.index("Character"),
    )
    deck = genanki.Deck(DECK_ID, "Punjabi Gurmukhi Script (with Audio)")
    media = []

    # all_entries lists letters then vowels, each in alphabet order.
    for position, entry in enumerate(all_entries(data), 1):
        kind = kind_of(entry, data)
        deck.add_note(
            genanki.Note(
                model=model,
                fields=note_fields(entry, kind, data["places"]),
                guid=genanki.guid_for(entry["id"]),
                due=position,
            )
        )
        paths = (
            entry["letter_audio"],
            entry["handwritten_image"],
            entry["word"]["audio"],
        )
        media += [str(ROOT / path) for path in paths if path]

    OUTPUT.parent.mkdir(exist_ok=True)
    genanki.Package(deck, media_files=media).write_to_file(OUTPUT)
    cards = len(deck.notes) * len(TEMPLATES)
    print(f"Wrote {OUTPUT}: {len(deck.notes)} notes, {cards} cards, {len(media)} media files")


if __name__ == "__main__":
    main()
