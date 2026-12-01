# Gurmukhi Script Anki Deck

Anki flashcards for learning the Gurmukhi script (used to write Punjabi): 38 consonants and 12 vowel characters (the 10 vowels plus the vowel carriers ੳ and ੲ), each with pronunciation audio, a handwritten-style image, tongue position and a sample word.

<!-- Add a screenshot of a card back here, e.g. ![Card](docs/card.png) -->

The deck is generated from a single data file, [data/letters.json](data/letters.json), by a few small Python scripts, so every field can be edited, checked and rebuilt.

## Motivation

``` txt
"Unlike you, at least he can speak his own language."
An attack on character.
Sweet center acknowledging belonging,
dipped in bitter comparision.
```

## Cards

Each consonant and vowel has two cards (100 in total):

| Card | Front | Back |
|---|---|---|
| Letter to sound | The typed character | Name, "Consonant" or "Vowel", sound, letter audio, handwritten image, tongue position, sample word |
| Audio to letter | The recording | Typed character, name, "Consonant" or "Vowel", sound, handwritten image, tongue position, sample word |

Parts with no data are hidden. The three vowel carriers ੳ ਅ ੲ count as vowels, never consonants.

| Field | Description |
|---|---|
| Character | The letter as Unicode text, e.g. ਕ |
| Letter audio | Pronunciation of the letter |
| Handwritten image | The letter drawn in a handwritten-style font |
| English spelling | Romanized name and sound, e.g. kakkaa, Ka |
| Tongue position | Where the tongue goes (dental, retroflex, etc.) and a short description; letters only |
| Sample word | A Punjabi word that uses the letter (ਙ has none on purpose) |
| Word audio | Pronunciation of the sample word |

## Use the deck

You don't need to build anything to use the deck. Download the ready-made `.apkg` file from the [latest release](https://github.com/amandeep-r/gurmukhi-script-anki/releases/latest), then open Anki, choose **File > Import** and pick the downloaded file. The font, the picture-words deck and the Python scripts are only needed if you want to rebuild the deck. Because the deck contains third-party recordings, use it for personal study (see [Licensing and credits](#licensing-and-credits)).

After changing the data, rebuild and import again: the same notes are updated and review history is kept. If the card design changed, choose to update note types in the import dialog.

For best display, install a Gurmukhi font such as Noto Sans Gurmukhi on the device that runs Anki. This is separate from the Raajaa font under "Build it yourself", which is not needed to use the deck. To install a font:

- **Linux:** copy the `.ttf` file to `~/.local/share/fonts/` and run `fc-cache -f`.
- **macOS:** double-click the font file and choose **Install Font**.
- **Windows:** right-click the font file and choose **Install**.

Restart Anki afterwards. You do not need to put any files in Anki's media folder: importing the `.apkg` copies the audio and images there for you.

## Build it yourself

Requires Python 3.12+, `ffmpeg`, and a Pillow install with Raqm support (needed for correct Gurmukhi layout).

### Download these first

Two third-party files are not included in this repository. Download them and save them at these paths (they are listed in `.gitignore`, so they will not be committed):

1. **Raajaa handwritten font** by Paul Alan Grosse, from the [author's page](http://www.billie.grosse.is-a-geek.com/resources-03r.html). Unzip it so that `raajaa_5.ttf` and `raajaa_3.ttf` are in `handwritten-font/raajaa/`.
2. **Punjabi Picture Words (Fluent Forever style) deck**, which contains the sample words and recordings from [Learn Punjabi](https://www.learnpunjabi.org/vocabulary/vocabulary1.asp?id=46). Save it as `data/Punjabi_Picture_Words_Fluent_Forever_Style.apkg`. <!-- TODO: add the link to where this deck is downloaded from -->

Both files are only inputs to the build. Do not install the font on your system and do not import the picture-words deck into Anki. The build script reads them from the paths above, and the finished deck already contains the handwritten images and the word recordings it needs.

### Run

With `make`:

```bash
make          # creates .venv, installs requirements, checks the data and builds the deck
make all      # every step below, in order; steps that are already done are skipped
make help     # lists the other targets: venv, extract, audio, vowels, images, words, check, build, clean
```

`make all` needs the two downloads above. `extract` and `vowels` run once: each is skipped when its output already exists, because the scripts never overwrite hand-edited data.

Or step by step:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/extract_letters.py         # creates data/letters.json; never overwrites it
python3 scripts/download_letter_audio.py   # downloads the letter MP3s to audio/
python3 scripts/add_vowels.py              # downloads vowel audio and adds the vowels; runs once
python3 handwritten-font/render_images.py  # draws the handwritten images; safe to rerun
python3 scripts/add_words.py               # fills empty sample words from the deck
python3 scripts/check_data.py              # reports errors and missing fields
python3 scripts/build_deck.py              # builds build/Punjabi Gurmukhi Script (with Audio).apkg
```

The repository already contains the generated `data/letters.json`, so you only need to rerun the steps whose inputs you change. With the repository's data, `make` alone is enough to rebuild the deck.

## Data

[data/letters.json](data/letters.json) holds every field for the 41 characters of the alphabet chart (`letters`, which includes the vowel carriers ੳ ਅ ੲ) and the 9 other vowels (`vowels`). Edit it by hand to fill in the missing values, which are `null`. File paths are relative to the repo root.

Letters are grouped as in the letter table of Wikipedia's [Gurmukhi](https://en.wikipedia.org/wiki/Gurmukhi) article. Each group is described once under `places`, and letters refer to it by key:

```json
"places": {
  "kavarg": {"label": "Velars", "group": "kavarg ṭollī", "description": "..."}
}
```

Not every group is a tongue position: vowels, fricatives, sonorants and the supplementary letters are grouped as the article lists them. Entries in `vowels` have no `place`.

Entries in `vowels` also have `sign` (the vowel mark), `sign_example` (the mark on ਕ) and `name_gurmukhi`. ਅ in `letters` has `sign: null` and `sign_example` too, since it is mukta, the vowel with no sign.

The letters' `sound` values come from the source page, except that repeated spellings were told apart with dots: Ṭa, Ṭha, Ḍa, Ḍha, Ṇa, Ṛa and Ḷa for ਟ ਠ ਡ ਢ ਣ ੜ ਲ਼, and Ġa for ਗ਼.

Give new media files names that are unique across folders, because Anki keeps all media in one folder.

### Edit the data by hand

`data/letters.json` is plain JSON, so you can change it in any text editor. Keep the file in UTF-8 and keep it valid JSON (commas between entries, `null` and not `None`). Then:

1. Edit and save `data/letters.json`.
2. Run `python3 scripts/check_data.py`. It lists errors (which stop the build) and how many entries still lack each field.
3. Run `python3 scripts/build_deck.py` and import the new `.apkg` into Anki. The build refuses to run while `check_data.py` reports errors.

What you can change:

| To change | Edit |
|---|---|
| A name or sound | `name` and `sound` of the entry |
| A sample word | the four fields under `word`: `gurmukhi`, `romanized`, `english` (optional) and `audio`. Leave all four `null` to hide the word section |
| Which group a consonant is in | `place`, which must be a key under `places`. Use `null` for none |
| A group's label or description | the entry under `places`, once for all its letters |
| An audio file or image | `letter_audio`, `handwritten_image` and `word.audio`: the path from the repo root, for a file that exists |
| A vowel sign | `sign` and `sign_example` (`sign` is `null` for ਅ, which has no sign) |

Rules to know:

- Every entry needs a unique `id` and a `letter_audio` file. A `place` must exist under `places`, and every file path must point to a real file. `check_data.py` reports any that do not. Fields that are `null` are hidden on the card.
- Each entry's `id` identifies its note in Anki. Do not rename it once you have imported the deck, or Anki will add a new note and leave the old one behind.
- "Consonant" or "Vowel" is not stored. An entry is a vowel if it is in `vowels` or its `place` is `matra-vahak`, and a consonant otherwise. To change this, move the entry or change its `place`.
- To add a character, copy an existing entry, give it a new `id` and `order`, and fill in its fields. Put it in `letters`, or in `vowels` for a vowel with a sign.
- Your edits are kept when you rerun the scripts. `extract_letters.py` never overwrites `letters.json`, and `add_words.py` fills only entries with no word. To redo a word, set its four `word` fields back to `null` and rerun it. `render_images.py` redraws an image only when its `handwritten_image` is the default `handwritten-font/images/handwritten_<id>.png` or `null`, so point the field at your own file to keep it.

## Licensing and credits

| Material | License |
|---|---|
| Code: `scripts/` (including the card design), `handwritten-font/render_images.py` | [MIT](LICENSE) |
| My own content: this README, the group descriptions in `data/letters.json` and the images in `handwritten-font/images/` | [CC BY-NC-SA 4.0](LICENSE-CONTENT) |

Copyright (c) 2026 amandeep-r. To credit the content, name amandeep-r and link to this repository.

These licenses do **not** cover third-party material, which stays under its owners' terms:

- the recordings in `audio/` and the built deck in `build/`, which includes them
- the saved Discover Sikhism page in `data/`
- the other data in `data/letters.json` taken from Discover Sikhism and Wikipedia
- the sample words, meanings and word recordings from the picture-words deck
- the Raajaa font, which you download yourself

The recording sources do not clearly license their audio, so use the built deck for personal study unless you get permission from them.

Sources and credits:

- **Discover Sikhism**: [alphabet page](https://www.discoversikhism.com/punjabi/) with letter recordings, and vowel recordings from the [Muharni page](https://www.discoversikhism.com/punjabi/muharni.html)
- **Wikipedia**, [Gurmukhi](https://en.wikipedia.org/wiki/Gurmukhi): vowel names, romanization and letter groups (the group descriptions are my own summaries)
- **Research Centre for Punjabi Language Technology, Punjabi University, Patiala**: sample words and word recordings, from [Learn Punjabi](https://www.learnpunjabi.org/vocabulary/vocabulary1.asp?id=46)
- **Raajaa font** by Paul Alan Grosse, copyright 2008, used to draw the handwritten images. The author's page allows free personal or commercial use but forbids charging for the fonts or modifying and distributing them; the font files say they are released under the [GNU GPL](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html) (version 2 or later).
