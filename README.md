# High order engineering

The slides of the talk, by Federico Caprari and Filippo Minutella.
`menabo.md` is the source: the outline, slide by slide, with the speaker's
notes. Edit it, never `slides.md`, which the build derives from it. The deck
is `build/beck.pptx`; git ignores `build/`.

## What you need

* Python 3.10 or later;
* [pandoc](https://pandoc.org);
* an SVG renderer for the diagrams: `rsvg-convert` (librsvg), `resvg` or
  Inkscape, on the PATH;
* an office suite to look at the deck: OnlyOffice, LibreOffice or PowerPoint;
* the fonts Orbitron and Share Tech Mono (SIL Open Font License), which the
  build installs for the current user.

## On Windows

From the repository's folder, in PowerShell:

```
winget install JohnMacFarlane.Pandoc
```

Download `resvg-win64.zip` from the
[resvg releases](https://github.com/linebender/resvg/releases), unzip it into
a folder and add that folder to the PATH (Settings, "Edit environment
variables for your account", `Path`). Open a new PowerShell, then:

```
py build.py install-fonts
py build.py open
```

Restart the office suite if it was open before the fonts were installed.
`py build.py check` builds the deck and checks it; `py build.py clean`
removes `build/`.

## On Linux

```
make install-fonts
make open
```

`make check` builds and checks the deck; `make install-onlyoffice` or
`make install-libreoffice` install an office suite. Install pandoc and
`rsvg-convert` (Arch: `pandoc-cli librsvg`; Ubuntu: `pandoc librsvg2-bin`)
from the distribution.

## Before a commit

Run `make check` (or `py build.py check`): it verifies each slide's layout,
title and notes, and that no text overflows its box. `next.md` holds what is
left to do on the talk and how the build works.
