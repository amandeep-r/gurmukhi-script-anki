"""Fill in each entry's sample word and word audio from the picture-words deck.

Only entries with no word yet are filled, so your own edits are kept. To change
a word, edit WORDS, set that entry's word fields back to null, and rerun.
"""

import html
import json
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "letters.json"
DECK = ROOT / "data" / "Punjabi_Picture_Words_Fluent_Forever_Style.apkg"

# entry id: sample word, exactly as it appears in the deck
WORDS = {
    "ura": "ਊਠ", "a": "ਅੰਬ", "iri": "ਇੱਟ", "sa": "ਸੱਪ", "ha": "ਹਾਥੀ",
    "ka": "ਕੇਲਾ", "kha": "ਖੇਤ", "ga": "ਗਾਂ", "gha": "ਘੋੜਾ", "nga": None,
    "ca": "ਚਾਹ", "cha": "ਛਤਰੀ", "ja": "ਜੇਬ", "jha": "ਝਾੜੂ", "nya": "ਜੰਞ",
    "tta": "ਟੋਪੀ", "ttha": "ਠੰਢ", "dda": "ਡਾਕਟਰ", "ddha": "ਕਢਾਈ", "nna": "ਕਣਕ",
    "ta": "ਤਾਲਾ", "tha": "ਪੱਥਰ", "da": "ਦੁੱਧ", "dha": "ਧਾਗਾ", "na": "ਨਿੰਬੂ",
    "pa": "ਪੱਖਾ", "pha": "ਫੁੱਲ", "ba": "ਬਿੱਲੀ", "bha": "ਭੁੱਖ", "ma": "ਮੋਰ",
    "ya": "ਯਾਦਗਾਰ", "ra": "ਰੋਟੀ", "la": "ਲੱਸੀ", "va": "ਵੇਚਣਾ", "rra": "ਆੜੂ",
    "sa-nukta": "ਸ਼ੇਰ", "kha-nukta": "ਖ਼ੂਨ", "ga-nukta": "ਕਾਗ਼ਜ਼",
    "ja-nukta": "ਜ਼ਮੀਨ", "pha-nukta": "ਫ਼ਸਲ", "la-nukta": "ਮੂਲ਼ੀ",
    "vowel-mukta": "ਅੱਗ", "vowel-kanna": "ਆਟਾ", "vowel-sihari": "ਇਮਲੀ",
    "vowel-bihari": "ਪਾਣੀ", "vowel-aunkar": "ਧੁੱਪ", "vowel-dulainkar": "ਚੂਹਾ",
    "vowel-lava": "ਤੇਲ", "vowel-dulava": "ਐਤਵਾਰ", "vowel-hora": "ਸੋਨਾ",
    "vowel-kanaura": "ਚੌਲ਼",
}

# Meanings to use instead of the deck's wording.
ENGLISH = {"bha": "Hunger", "ya": "Souvenir, memorial"}

# Recordings that list synonyms: (start, end) in seconds of the sample word.
TRIM = {"ya": (0.08, 1.12), "nya": (3.06, 3.95)}


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text)).replace("﻿", "")
    return unicodedata.normalize("NFC", " ".join(text.split()))


def read_notes(deck):
    """Return (words, romanizations, english, audio name) for every note."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "collection.db"
        path.write_bytes(deck.read("collection.anki21"))
        connection = sqlite3.connect(path)
        rows = [row[0].split("\x1f") for row in connection.execute("select flds from notes")]
        connection.close()
    notes = []
    for fields in rows:
        sound = re.search(r"\[sound:([^\]]+)\]", html.unescape(fields[3]))
        if sound:
            words = [w.strip() for w in clean(fields[0]).split(",")]
            romanized = [r.strip() for r in clean(fields[5]).split(",")]
            notes.append((words, romanized, clean(fields[7]), sound[1]))
    return notes


def find_note(notes, word):
    """Prefer a note for this word alone over one that lists synonyms."""
    matches = [note for note in notes if word in note[0]]
    if not matches:
        sys.exit(f"{word} is not in the deck.")
    words, romanized, english, sound = min(matches, key=lambda note: len(note[0]))
    index = words.index(word)
    spelling = romanized[index] if len(romanized) == len(words) else romanized[0]
    return spelling, english, sound, len(words) > 1


def encode_mp3(content):
    """Convert uncompressed audio to MP3 with ffmpeg."""
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed to convert an uncompressed recording.")
    command = ["ffmpeg", "-v", "error", "-i", "pipe:0", "-b:a", "64k", "-f", "mp3", "pipe:1"]
    return subprocess.run(command, input=content, capture_output=True, check=True).stdout


def trim_mp3(content, start, end):
    """Keep only the audio between start and end seconds, using ffmpeg."""
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is needed to trim a recording.")
    command = ["ffmpeg", "-v", "error", "-i", "pipe:0", "-ss", str(start), "-to", str(end)]
    command += ["-b:a", "32k", "-f", "mp3", "pipe:1"]
    return subprocess.run(command, input=content, capture_output=True, check=True).stdout


def mp3_bytes(content):
    """Return a deck recording as MP3.

    Most of the deck's .wav files already hold MP3 audio, which only needs
    unwrapping. A few are uncompressed and get converted.
    """
    if content[:4] == b"RIFF" and content[8:12] == b"WAVE":
        position, audio_format = 12, None
        while position + 8 <= len(content):
            chunk, size = struct.unpack_from("<4sI", content, position)
            body = content[position + 8 : position + 8 + size]
            if chunk == b"fmt ":
                audio_format = struct.unpack_from("<H", body)[0]
            elif chunk == b"data" and audio_format == 0x55:
                return body
            elif chunk == b"data" and audio_format == 1:
                return encode_mp3(content)
            position += 8 + size + size % 2
        sys.exit("Found a WAV file in an unsupported format.")
    if content[:3] == b"ID3" or (content[:1] == b"\xff" and content[1] & 0xE0 == 0xE0):
        return content
    sys.exit("Found an audio file in an unknown format.")


def main():
    if not DECK.is_file():
        sys.exit(f"Deck not found: {DECK}\nDownload it first; see 'Download these first' in the README.")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    folder = ROOT / "audio" / "words"
    folder.mkdir(parents=True, exist_ok=True)
    filled = 0

    with zipfile.ZipFile(DECK) as deck:
        notes = read_notes(deck)
        media = {name: key for key, name in json.loads(deck.read("media")).items()}
        for entry in data["letters"] + data.get("vowels", []):
            word = WORDS.get(entry["id"])
            if not word or any(entry["word"].values()):
                continue
            word = unicodedata.normalize("NFC", word)
            romanized, english, sound, shared = find_note(notes, word)
            path = f"audio/words/word_{entry['id']}.mp3"
            audio = mp3_bytes(deck.read(media[sound]))
            if entry["id"] in TRIM:
                audio = trim_mp3(audio, *TRIM[entry["id"]])
            (ROOT / path).write_bytes(audio)
            entry["word"] = {
                "gurmukhi": word,
                "romanized": romanized,
                "english": ENGLISH.get(entry["id"], english),
                "audio": path,
            }
            filled += 1
            if shared and entry["id"] not in TRIM:
                print(f"Check {path}: the recording is for several synonyms.")

    DATA.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Filled {filled} words")


if __name__ == "__main__":
    main()
