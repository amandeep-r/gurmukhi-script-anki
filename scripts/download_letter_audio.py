"""Download the letter MP3s linked from the saved Discover Sikhism page.

Files are saved under their original names in audio/, which is where
data/letters.json expects them. Files you already have are skipped.
"""

import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "data" / "Learn Punjabi_ Gurmukhi Alphabet _ Discover Sikhism.html"
OUTPUT_DIR = ROOT / "audio"
BASE_URL = "https://www.discoversikhism.com/punjabi_audio/"


def mp3_names(html):
    """Return the MP3 file names linked from the page's table."""
    soup = BeautifulSoup(html, "html.parser")
    links = soup.table.find_all(href=re.compile(r"\.mp3"))
    return [link["href"].split("/")[-1] for link in links]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in mp3_names(PAGE.read_text(encoding="utf-8")):
        if (OUTPUT_DIR / name).exists():
            print("already have", name)
            continue
        response = requests.get(BASE_URL + name, timeout=30)
        response.raise_for_status()
        (OUTPUT_DIR / name).write_bytes(response.content)
        print("saved", name)


if __name__ == "__main__":
    main()
