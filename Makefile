# The slides: menabo.md, derived into slides.md, through pandoc, with the look make_reference.py draws (an 80s neon grid).
PYTHON ?= python3
PANDOC ?= pandoc

BUILD := build
DECK := $(BUILD)/beck.pptx
REFERENCE := $(BUILD)/reference.pptx
LISTINGS := $(BUILD)/listings
# The diagrams and the listings slides.md shows, drawn by diagrams.py: read from slides.md when make starts,
# so the deck makes them in a second make, once slides.md is up to date.
PICTURES := $(sort $(shell grep -oE '$(BUILD)/(diagrams|listings)/[a-z0-9-]*\.png' slides.md))
FONTS ?= $(HOME)/.local/share/fonts
GOOGLE_FONTS := https://github.com/google/fonts/raw/main/ofl

# The suites make open looks for, the most faithful to .pptx first; make open OFFICE=libreoffice picks one.
OFFICE ?= $(firstword $(foreach suite,onlyoffice-desktopeditors libreoffice soffice,$(if $(shell command -v $(suite)),$(suite))))

.PHONY: all pictures help check open install-fonts install-onlyoffice install-libreoffice clean
.DELETE_ON_ERROR:
.SECONDARY:

all: $(DECK)

help:
	@echo "make        the slides, in $(DECK)"
	@echo "           the diagrams need rsvg-convert (librsvg), and the fonts of make install-fonts"
	@echo "make check  the slides, then their layouts, titles, notes and text that must fit its box"
	@echo "make open   the slides, opened in OnlyOffice or LibreOffice, whichever is installed"
	@echo "make install-fonts      Orbitron and Share Tech Mono (SIL Open Font License), in $(FONTS)"
	@echo "make install-onlyoffice   OnlyOffice, on Arch Linux: from the repositories, else from the AUR"
	@echo "make install-libreoffice  LibreOffice, on Arch Linux and Ubuntu"
	@echo "make clean  remove $(BUILD)/"

$(DECK): slides.md $(REFERENCE) diagrams.py $(wildcard images/*)
	$(MAKE) --no-print-directory pictures
	$(PANDOC) $< --from markdown --slide-level 2 --fail-if-warnings --reference-doc $(REFERENCE) --output $@

pictures: $(PICTURES)

# derive.py writes the listings' text too.
slides.md: menabo.md derive.py
	$(PYTHON) derive.py menabo.md slides.md $(LISTINGS)

$(LISTINGS)/%.txt: slides.md
	$(PYTHON) derive.py menabo.md slides.md $(LISTINGS)

$(REFERENCE): make_reference.py | $(BUILD)
	$(PANDOC) -o $(BUILD)/default.pptx --print-default-data-file reference.pptx
	$(PYTHON) make_reference.py $(BUILD)/default.pptx $@

$(BUILD):
	mkdir -p $@

$(BUILD)/diagrams/%.png: $(BUILD)/diagrams/%.svg
	rsvg-convert --width 3200 $< --output $@

$(BUILD)/diagrams/%.svg: diagrams.py
	$(PYTHON) diagrams.py $(BUILD)/diagrams

$(LISTINGS)/%.png: $(LISTINGS)/%.svg
	rsvg-convert --width 3200 $< --output $@

$(LISTINGS)/%.svg: $(LISTINGS)/%.txt diagrams.py
	$(PYTHON) diagrams.py listing $< $@

check: $(DECK)
	$(PYTHON) check_deck.py slides.md $(DECK)

open: $(DECK)
	@test -n "$(OFFICE)" || { echo "No office suite: make install-onlyoffice or make install-libreoffice" >&2; exit 1; }
	@command -v "$(OFFICE)" >/dev/null || { echo "$(OFFICE): not installed" >&2; exit 1; }
	@echo "$(DECK): opening in $(OFFICE)"
	@setsid -f "$(OFFICE)" "$(abspath $(DECK))" >/dev/null 2>&1

install-fonts:
	mkdir -p $(FONTS)
	curl -sSfL -o $(FONTS)/Orbitron.ttf "$(GOOGLE_FONTS)/orbitron/Orbitron%5Bwght%5D.ttf"
	curl -sSfL -o $(FONTS)/ShareTechMono-Regular.ttf "$(GOOGLE_FONTS)/sharetechmono/ShareTechMono-Regular.ttf"
	fc-cache -f $(FONTS)

install-onlyoffice:
	@command -v pacman >/dev/null || { echo "Unsupported distribution: install OnlyOffice by hand (https://www.onlyoffice.com)." >&2; exit 1; }
	@if pacman -Si onlyoffice-bin >/dev/null 2>&1; then sudo pacman -S --needed onlyoffice-bin; \
	elif command -v paru >/dev/null; then paru -S --needed onlyoffice-bin; \
	elif command -v yay >/dev/null; then yay -S --needed onlyoffice-bin; \
	else echo "onlyoffice-bin is in the AUR: install paru or yay first." >&2; exit 1; fi

install-libreoffice:
	@. /etc/os-release; case "$$ID $$ID_LIKE" in \
		*arch*) sudo pacman -S --needed libreoffice-fresh ;; \
		*ubuntu*|*debian*) sudo apt-get update && sudo apt-get install libreoffice-impress ;; \
		*) echo "Unsupported distribution: install LibreOffice by hand." >&2; exit 1 ;; \
	esac

clean:
	rm -rf $(BUILD)
