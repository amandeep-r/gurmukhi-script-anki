"""Download the 9 vowel sounds and add a 'vowels' list to data/letters.json.

Audio comes from the Discover Sikhism Muharni page. Names and romanization come
from Wikipedia. Mukta (ਅ with no sign) is not in the list: ਅ is already in 'letters'.
Run once: it refuses to replace an existing 'vowels' list.
"""

import json
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "letters.json"
AUDIO = ROOT / "audio"
BASE_URL = "https://www.discoversikhism.com/punjabi_audio/muharni/"

# id, character, sign, sign on ਕ, name, Gurmukhi name, sound, audio file
VOWELS = (
    ("kanna", "ਆ", "ਾ", "ਕਾ", "kannā", "ਕੰਨਾ", "ā", "002_airhaa_kanna.mp3"),
    ("sihari", "ਇ", "ਿ", "ਕਿ", "siā̀rī", "ਸਿਹਾਰੀ", "i", "003_eerhee_sihari.mp3"),
    ("bihari", "ਈ", "ੀ", "ਕੀ", "biā̀rī", "ਬਿਹਾਰੀ", "ī", "004_eerhee_bihari.mp3"),
    ("aunkar", "ਉ", "ੁ", "ਕੁ", "auṅkaṛă", "ਔਂਕੜ", "u", "005_oorhaa_aunkar.mp3"),
    ("dulainkar", "ਊ", "ੂ", "ਕੂ", "dulaiṅkaṛă", "ਦੁਲੈਂਕੜ", "ū", "006_oorhaa_dulainkar.mp3"),
    ("lava", "ਏ", "ੇ", "ਕੇ", "lā̃/lāvā̃", "ਲਾਂ/ਲਾਵਾਂ", "ē", "007_eerhee_lava.mp3"),
    ("dulava", "ਐ", "ੈ", "ਕੈ", "dulāvā̃", "ਦੁਲਾਵਾਂ", "ai", "008_airhaa_dulava.mp3"),
    ("hora", "ਓ", "ੋ", "ਕੋ", "hōṛā", "ਹੋੜਾ", "ō", "009_oorhaa_hora.mp3"),
    ("kanaura", "ਔ", "ੌ", "ਕੌ", "kanauṛā", "ਕਨੌੜਾ", "au", "010_airhaa_kanaura.mp3"),
)


def is_mp3(content):
    """True if the bytes start with an ID3 tag or an MPEG frame header."""
    if content.startswith(b"ID3"):
        return True
    return len(content) > 1 and content[0] == 0xFF and content[1] & 0xE0 == 0xE0


def download(filename):
    path = AUDIO / filename
    if path.exists():
        print(f"Already have {path.name}")
        return
    response = requests.get(BASE_URL + filename, timeout=30)
    response.raise_for_status()
    if not is_mp3(response.content):
        sys.exit(f"{response.url} did not return an MP3.")
    path.write_bytes(response.content)
    print(f"Downloaded {path.name}")


def vowel_entry(order, row):
    key, character, sign, example, name, name_gurmukhi, sound, filename = row
    return {
        "id": f"vowel-{key}",
        "order": order,
        "character": character,
        "sign": sign,
        "sign_example": example,
        "name": name,
        "name_gurmukhi": name_gurmukhi,
        "sound": sound,
        "letter_audio": f"audio/{filename}",
        "handwritten_image": None,
        "place": None,
        "word": {"gurmukhi": None, "romanized": None, "english": None, "audio": None},
    }


def main():
    if not DATA.exists():
        sys.exit(f"{DATA} not found. Run scripts/extract_letters.py first.")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if "vowels" in data:
        sys.exit(f"{DATA} already has vowels; not overwriting them.")

    AUDIO.mkdir(exist_ok=True)
    for row in VOWELS:
        download(row[-1])

    data["vowels"] = [vowel_entry(order, row) for order, row in enumerate(VOWELS, 1)]
    DATA.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Added {len(VOWELS)} vowels to {DATA}")


if __name__ == "__main__":
    main()
