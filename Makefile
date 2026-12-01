# Build the Gurmukhi Anki deck. Run `make help` to see the targets.

PYTHON ?= python3
VENV   := .venv
PY     := $(VENV)/bin/python
STAMP  := $(VENV)/.installed
DATA   := data/letters.json

.DEFAULT_GOAL := deck
.PHONY: help venv deck all extract audio vowels images words check build clean clean-venv

help:
	@echo "make venv        create .venv and install requirements.txt"
	@echo "make deck        check the data and build the deck (the usual command)"
	@echo "make all         every step in the README, in order; steps already done are skipped"
	@echo ""
	@echo "The steps of 'make all', which you can also run on their own:"
	@echo "  make extract   create $(DATA) from the saved page (runs once)"
	@echo "  make audio     download the letter MP3s"
	@echo "  make vowels    download vowel audio and add the vowels (runs once)"
	@echo "  make images    draw the handwritten images (needs the Raajaa font)"
	@echo "  make words     fill empty sample words (needs the picture-words deck)"
	@echo "  make check     report errors and missing fields"
	@echo "  make build     build the .apkg in build/"
	@echo ""
	@echo "make clean       delete build/"
	@echo "make clean-venv  delete .venv"

# Reinstalls whenever requirements.txt changes.
venv: $(STAMP)

$(STAMP): requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install -r requirements.txt
	touch $@

deck: check build

all: venv extract audio vowels images words check build

# Run-once steps: skipped when their output already exists, because the
# scripts refuse to overwrite hand-edited data.
extract: venv
	@if [ -f $(DATA) ]; then echo "$(DATA) exists; skipping extract"; \
	else $(PY) scripts/extract_letters.py; fi

audio: venv
	$(PY) scripts/download_letter_audio.py

vowels: venv
	@if grep -q '"vowels"' $(DATA) 2>/dev/null; then echo "vowels already added; skipping"; \
	else $(PY) scripts/add_vowels.py; fi

images: venv
	$(PY) handwritten-font/render_images.py

words: venv
	$(PY) scripts/add_words.py

check: venv
	$(PY) scripts/check_data.py

build: venv
	$(PY) scripts/build_deck.py

clean:
	rm -rf build

clean-venv:
	rm -rf $(VENV)
