"""Build the slides on Linux, macOS and Windows alike: menabo.md, derived into slides.md, through pandoc.

Usage: python build.py [deck | check | open | install-fonts | clean]   (deck when none is given)

* deck: build/beck.pptx, rebuilding only what is older than its sources;
* check: the deck, then its layouts, titles, notes and the text that must fit its box (check_deck.py);
* open: the deck, opened in the office suite of the system (OnlyOffice, LibreOffice or PowerPoint);
* install-fonts: Orbitron and Share Tech Mono (SIL Open Font License), for the current user;
* clean: remove build/.

It needs pandoc and an SVG renderer: rsvg-convert (librsvg), resvg or Inkscape, the first one found.
"""

import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
BUILD = Path("build")
DECK = BUILD / "beck.pptx"
REFERENCE = BUILD / "reference.pptx"
LISTINGS = BUILD / "listings"
DIAGRAMS = BUILD / "diagrams"
SUBTITLES = BUILD / "subtitles.tsv"
WIDTH = 3200  # pixels of every picture
GOOGLE_FONTS = "https://github.com/google/fonts/raw/main/ofl"
FONTS = {"Orbitron.ttf": "orbitron/Orbitron%5Bwght%5D.ttf",
         "ShareTechMono-Regular.ttf": "sharetechmono/ShareTechMono-Regular.ttf"}
FONT_NAMES = {"Orbitron.ttf": "Orbitron (TrueType)", "ShareTechMono-Regular.ttf": "Share Tech Mono (TrueType)"}
OFFICES = ("onlyoffice-desktopeditors", "libreoffice", "soffice")


def run(*command: str | Path) -> None:
    print(" ".join(str(part) for part in command), flush=True)
    subprocess.run([str(part) for part in command], check=True)


def python(*arguments: str | Path) -> None:
    run(sys.executable, *arguments)


def stale(target: Path, *sources: Path) -> bool:
    """Whether target is missing or older than any of its sources."""
    return not target.exists() or any(source.stat().st_mtime > target.stat().st_mtime for source in sources)


def tool(name: str, hint: str) -> str:
    found = shutil.which(name)
    if not found:
        sys.exit(f"{name}: not found. {hint}")
    return found


def pandoc() -> str:
    return tool("pandoc", "Install it from https://pandoc.org (on Windows: winget install JohnMacFarlane.Pandoc).")


def render(svg: Path, png: Path) -> None:
    """The SVG as a PNG, with the first renderer found."""
    if renderer := shutil.which("rsvg-convert"):
        run(renderer, "--width", str(WIDTH), svg, "--output", png)
    elif renderer := shutil.which("resvg"):
        run(renderer, "--width", str(WIDTH), svg, png)
    elif renderer := shutil.which("inkscape"):
        run(renderer, svg, f"--export-width={WIDTH}", f"--export-filename={png}")
    else:
        sys.exit("No SVG renderer: install rsvg-convert (librsvg), resvg (https://github.com/linebender/resvg) "
                 "or Inkscape, and put it on the PATH.")


def subtitle_shape(line: str) -> str:
    """A line under a section's title, as the cover's subtitle: Share Tech Mono, magenta, centred."""
    return ('<p:sp><p:nvSpPr><p:cNvPr id="900" name="Subtitle"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="685800" y="2700000"/><a:ext cx="7772400" cy="380000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr wrap="square"/>'
            '<a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="it-IT" sz="1800"><a:solidFill>'
            '<a:srgbClr val="FF2BD6"/></a:solidFill><a:latin typeface="Share Tech Mono"/></a:rPr>'
            f"<a:t>{escape(line)}</a:t></a:r></a:p></p:txBody></p:sp>")


def add_subtitles(deck: Path, table: Path) -> None:
    """pandoc puts the text under a section's title on a slide of its own: the subtitles are added to the deck."""
    rows = [line.split("\t", 1) for line in table.read_text("utf-8").splitlines() if line] if table.exists() else []
    if not rows:
        return
    with zipfile.ZipFile(deck) as source:
        parts = {item.filename: source.read(item.filename) for item in source.infolist()}
    for name, data in parts.items():
        if not re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
            continue
        xml = data.decode("utf-8")
        title = re.search(r'<p:ph type="title"\s*/>.*?<a:t>([^<]*)</a:t>', xml, re.S)
        for heading, line in rows:
            if title and title.group(1) == escape(heading):
                xml = xml.replace("</p:spTree>", subtitle_shape(line) + "</p:spTree>", 1)
        parts[name] = xml.encode("utf-8")
    with zipfile.ZipFile(deck, "w", zipfile.ZIP_DEFLATED) as target:
        for name, data in parts.items():
            target.writestr(name, data)


def deck() -> None:
    images = sorted(Path("images").glob("*"))
    slides = Path("slides.md")
    if stale(slides, Path("menabo.md"), Path("derive.py")):
        python("derive.py", "menabo.md", slides, LISTINGS)
    if stale(REFERENCE, Path("make_reference.py")):
        BUILD.mkdir(exist_ok=True)
        default = BUILD / "default.pptx"
        run(pandoc(), "-o", default, "--print-default-data-file", "reference.pptx")
        python("make_reference.py", default, REFERENCE)
    pictures = sorted(set(re.findall(r"build/(?:diagrams|listings)/[a-z0-9-]*\.png", slides.read_text("utf-8"))))
    for picture in map(Path, pictures):
        svg = picture.with_suffix(".svg")
        if picture.parent == DIAGRAMS:
            if stale(svg, Path("diagrams.py")):
                python("diagrams.py", DIAGRAMS)
        else:
            text = picture.with_suffix(".txt")
            if not text.exists():
                python("derive.py", "menabo.md", slides, LISTINGS)
            if stale(svg, text, Path("diagrams.py")):
                python("diagrams.py", "listing", text, svg)
        if stale(picture, svg):
            render(svg, picture)
    if stale(DECK, slides, REFERENCE, SUBTITLES, *map(Path, pictures), *images):
        try:
            run(pandoc(), slides, "--from", "markdown", "--slide-level", "2", "--fail-if-warnings",
                "--reference-doc", REFERENCE, "--output", DECK)
            add_subtitles(DECK, SUBTITLES)
        except subprocess.CalledProcessError:
            DECK.unlink(missing_ok=True)
            raise


def check() -> None:
    deck()
    python("check_deck.py", "slides.md", DECK)


def open_deck() -> None:
    deck()
    if sys.platform == "win32":
        os.startfile(DECK.resolve())  # type: ignore[attr-defined]
        return
    if sys.platform == "darwin":
        run("open", DECK)
        return
    office = os.environ.get("OFFICE") or next((suite for suite in OFFICES if shutil.which(suite)), None)
    if office is None:
        sys.exit("No office suite: make install-onlyoffice or make install-libreoffice")
    print(f"{DECK}: opening in {office}")
    subprocess.Popen([office, str(DECK.resolve())], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def font_folder() -> Path:
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Fonts"
    return Path(os.environ.get("FONTS", Path.home() / ".local" / "share" / "fonts"))


def install_fonts() -> None:
    folder = font_folder()
    folder.mkdir(parents=True, exist_ok=True)
    for name, source in FONTS.items():
        print(f"{folder / name}")
        with urllib.request.urlopen(f"{GOOGLE_FONTS}/{source}") as response:
            (folder / name).write_bytes(response.read())
    if sys.platform == "win32":
        import winreg  # only on Windows: a font of the user is known by its registry entry

        key = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key) as fonts:  # type: ignore[attr-defined]
            for name, title in FONT_NAMES.items():
                winreg.SetValueEx(fonts, title, 0, winreg.REG_SZ, str(folder / name))  # type: ignore[attr-defined]
        print("Restart the office suite to see the fonts.")
    elif shutil.which("fc-cache"):
        run("fc-cache", "-f", folder)


def clean() -> None:
    shutil.rmtree(BUILD, ignore_errors=True)


COMMANDS = {"deck": deck, "check": check, "open": open_deck, "install-fonts": install_fonts, "clean": clean}


def main(arguments: list[str]) -> None:
    os.chdir(HERE)
    for name in arguments or ["deck"]:
        if name not in COMMANDS:
            sys.exit(__doc__)
        try:
            COMMANDS[name]()
        except subprocess.CalledProcessError as error:
            sys.exit(error.returncode)


if __name__ == "__main__":
    main(sys.argv[1:])
