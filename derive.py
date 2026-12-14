"""Derive the slides from the menabò: its titles, its Slide lines, its Note points, its pictures and its examples.

Usage: derive.py MENABO.md SLIDES.md LISTINGS_DIR

A slide of the menabò is a `## N.M Title` section with these parts, each opening a paragraph:

* `**Slide**`, then the lines on the slide;
* `**Note**`, then the speaker's points;
* `**Colonna**`, then the lines of a second column, beside those of `**Slide**`;
* `**Foto**: images/x.jpg`, a picture beside the lines (the slide gets two columns), or alone under the title;
* `**Schema**: name`, a diagram of diagrams.py, on a slide of its own after this one (more than one is allowed);
  in a section with no `**Slide**`, the first picture (diagram or example) is the section's own slide, with its notes;
* `**Figura**: name`, a diagram of diagrams.py under the lines, on the same slide;
* `**Esempio**`, then a fenced block: its text drawn as a listing, on a slide of its own after this one.

A part (`# Name`) may have a `**Sottotitolo**: line`, which build.py writes under its title (build/subtitles.tsv).
The `## Titolo del talk` section gives the title (`**Slide**: title`) and the authors (`**Autori**`, one point each).
Anything else (`**Da fare**`, `**Fonti**`) stays in the menabò. Each listing's text is written to LISTINGS_DIR as
`<slug>.txt`, its language on the first line.
"""

import re
import sys
from pathlib import Path

DATE = "dicembre 2026"


def part(block: str, name: str) -> str:
    """The paragraphs after `**name**`, up to the next part."""
    found = re.search(rf"^\*\*{name}\*\*\n\n(.*?)(?=\n\n\*\*|\Z)", block, re.S | re.M)
    return found.group(1).strip() if found else ""


def field(block: str, name: str) -> list[str]:
    """The values of every `**name**: value` line."""
    return re.findall(rf"^\*\*{name}\*\*: *(\S+)", block, re.M)


def slide(block: str, listings: Path) -> list[str]:
    number, title = re.match(r"## (\d+\.\d+) (.*)", block).groups()  # type: ignore[union-attr]
    lines, notes = part(block, "Slide"), part(block, "Note")
    column = part(block, "Colonna")
    if column:
        lines = "\n".join([":::::: columns", "::: column", lines, ":::", "::: column", column, ":::", "::::::"])
    pictures = field(block, "Foto")
    if pictures and not lines:
        lines = "\n\n".join(f"![]({picture})" for picture in pictures)
    elif pictures:
        lines = "\n".join([":::::: columns", "::: column", lines, ":::", "::: column",
                           *(f"![]({picture})" for picture in pictures), ":::", "::::::"])
    for name in field(block, "Figura"):
        lines += f"\n\n![](build/diagrams/{name}.png)"
    pictures = [f"build/diagrams/{name}.png" for name in field(block, "Schema")]
    example = re.search(r"^\*\*Esempio\*\*.*?\n```(\w*)\n(.*?)\n```", block, re.S | re.M)
    if example:
        slug = "example-" + number.replace(".", "-")
        (listings / f"{slug}.txt").write_text(f"{example.group(1)}\n{example.group(2)}\n", encoding="utf-8", newline="\n")
        pictures.append(f"{listings.as_posix()}/{slug}.png")
    if not lines and pictures:
        lines = f"![]({pictures.pop(0)})"
    out = [f"## {title}", "", lines, ""] + (["::: notes", notes, ":::", ""] if notes else [])
    for picture in pictures:
        out += [f"## {title}", "", f"![]({picture})", ""]
    return out


def derive(menabo: str, listings: Path, subtitles: list[str]) -> str:
    front = re.search(r"^## Titolo del talk\n(.*?)(?=\n---|\n#)", menabo, re.S | re.M).group(1)  # type: ignore[union-attr]
    title = re.search(r"^\*\*Slide\*\*: (.*)", front, re.M).group(1)  # type: ignore[union-attr]
    authors = [f'  - "{author}"' for author in re.findall(r"^- (.*)", part(front, "Autori"), re.M)]
    out = ["---", f'title: "{title}"', "author:", *authors, f'date: "{DATE}"', "lang: it-IT", "---", ""]
    for block in re.split(r"\n(?=# |## )", menabo):
        block = re.sub(r"\n---\s*$", "", block.rstrip())
        if block.startswith("# ") and not block.startswith("# Menabò"):
            heading = re.sub(r"^Parte \d+\. ", "", block.splitlines()[0][2:])
            out += ["# " + heading, ""]
            subtitles += [f"{heading}\t{line}" for line in re.findall(r"^\*\*Sottotitolo\*\*: *(.+)$", block, re.M)]
        elif re.match(r"## \d+\.\d+ ", block):
            out += slide(block, listings)
    return "\n".join(out).rstrip() + "\n"


def main(menabo: str, slides: str, listings: str) -> None:
    Path(listings).mkdir(parents=True, exist_ok=True)
    subtitles: list[str] = []
    Path(slides).write_text(derive(Path(menabo).read_text(encoding="utf-8"), Path(listings), subtitles), encoding="utf-8",
                            newline="\n")
    (Path(listings).parent / "subtitles.tsv").write_text("".join(line + "\n" for line in subtitles), encoding="utf-8",
                                                         newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
