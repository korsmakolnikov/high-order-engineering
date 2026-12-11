# The slides: a thin wrapper around build.py, which does the same on Linux, macOS and Windows (python build.py).
PYTHON ?= python3

.PHONY: all check open install-fonts install-onlyoffice install-libreoffice clean help

all:
	$(PYTHON) build.py deck

help:
	@echo "make        the slides, in build/beck.pptx (pandoc, and rsvg-convert, resvg or Inkscape for the diagrams)"
	@echo "make check  the slides, then their layouts, titles, notes and text that must fit its box"
	@echo "make open   the slides, opened in OnlyOffice or LibreOffice, whichever is installed"
	@echo "make install-fonts      Orbitron and Share Tech Mono (SIL Open Font License), for the current user"
	@echo "make install-onlyoffice   OnlyOffice, on Arch Linux: from the repositories, else from the AUR"
	@echo "make install-libreoffice  LibreOffice, on Arch Linux and Ubuntu"
	@echo "make clean  remove build/"
	@echo "On Windows, without make: python build.py [deck|check|open|install-fonts|clean]"

check open install-fonts clean:
	$(PYTHON) build.py $@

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
