"""Check the built deck against its Markdown source: layouts, titles, notes and text that fits its box.

Usage: check_deck.py SLIDES.md DECK.pptx

A placeholder takes its box and its text style from its layout, or else from the slide master; the fit is an
estimate from a conservative average glyph width of each font (measured on Italian text, capitals for the titles):
it needs no fonts and no renderer.
"""

import json
import posixpath
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EMU_PER_POINT = 12700
GLYPH_WIDTH = {"Orbitron": 0.68, "Share Tech Mono": 0.56, "Calibri": 0.52}   # in em
LINE_HEIGHT = 1.2
INSET = 91440         # the text box's margin, on each side, in EMU
MASTER_TYPE = {"obj": "body", "subTitle": "body", "ctrTitle": "title"}   # where a placeholder inherits from


@dataclass(frozen=True)
class Expected:
    layout: str
    title: str
    notes: bool


def plain(node: object) -> str:
    """The text of a pandoc AST node."""
    if isinstance(node, list):
        return "".join(plain(child) for child in node)
    if not isinstance(node, dict):
        return ""
    if node.get("t") in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if node.get("t") == "Str":
        return str(node["c"])
    if node.get("t") == "Code":
        return str(node["c"][1])
    if node.get("t") == "Quoted":
        return '"' + plain(node["c"][1]) + '"'
    return plain(node.get("c"))


def has_div(node: object, name: str) -> bool:
    if isinstance(node, list):
        return any(has_div(child, name) for child in node)
    if not isinstance(node, dict):
        return False
    return (node.get("t") == "Div" and name in node["c"][0][1]) or has_div(node.get("c"), name)


def has_node(node: object, kind: str) -> bool:
    if isinstance(node, list):
        return any(has_node(child, kind) for child in node)
    if not isinstance(node, dict):
        return False
    return node.get("t") == kind or has_node(node.get("c"), kind)


def layout_of(level: int, body: list[object]) -> str:
    if level == 1:
        return "Section Header"
    if has_div(body, "columns"):
        return "Two Content"
    text = [block for block in body if isinstance(block, dict) and block.get("t") != "Div"]
    if has_node(text, "Image") and any(not has_node(block, "Image") for block in text):
        return "Content with Caption"
    return "Title and Content"


def expected_slides(source: Path) -> tuple[list[Expected], dict[str, str]]:
    """The slides the source asks for (a level-1 heading is a section, a level-2 one a slide) and its metadata."""
    run = subprocess.run(["pandoc", "-t", "json", str(source)], check=True, capture_output=True, text=True,
                         encoding="utf-8")
    document = json.loads(run.stdout)
    meta = {key: plain(value) for key, value in document["meta"].items()}
    groups: list[tuple[int, str, list[object]]] = []
    for block in document["blocks"]:
        if block["t"] == "Header" and block["c"][0] <= 2:
            groups.append((block["c"][0], plain(block["c"][2]), []))
        elif groups:
            groups[-1][2].append(block)
    slides = [Expected("Title Slide", meta["title"], False)]
    for level, title, body in groups:
        layout = layout_of(level, body)
        slides.append(Expected(layout, title, has_div(body, "notes")))
    return slides, meta


class Deck:
    def __init__(self, path: Path) -> None:
        self.zip = zipfile.ZipFile(path)

    def xml(self, part: str) -> ET.Element:
        return ET.fromstring(self.zip.read(part))

    def related(self, part: str, kind: str) -> str | None:
        """The part `part` refers to with a relationship of type `kind`."""
        folder, name = posixpath.split(part)
        for relation in self.xml(f"{folder}/_rels/{name}.rels"):
            if relation.get("Type", "").endswith("/" + kind):
                return posixpath.normpath(posixpath.join(folder, relation.get("Target", "")))
        return None

    def slides(self) -> list[str]:
        """The slides, in the order of the presentation."""
        targets = {r.get("Id"): r.get("Target", "") for r in self.xml("ppt/_rels/presentation.xml.rels")}
        ids = self.xml("ppt/presentation.xml").iter(f"{P}sldId")
        return [posixpath.join("ppt", targets[slide.get(f"{R}id")]) for slide in ids]


def placeholders(root: ET.Element) -> dict[tuple[str, str], ET.Element]:
    """The placeholder shapes, by type and index, as pandoc writes both."""
    found = {}
    for shape in root.iter(f"{P}sp"):
        holder = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
        if holder is not None:
            found[holder.get("type", "obj"), holder.get("idx", "0")] = shape
    return found


def straight(words: str) -> str:
    """The text with the typographic quotes pandoc writes made straight."""
    return words.translate(str.maketrans("‘’“”", "''\"\""))


def text(element: ET.Element) -> str:
    return "".join(run.text or "" for run in element.iter(f"{A}t"))


def wrapped_lines(words: str, columns: int) -> int:
    """The lines of a greedy wrap; a word longer than a line is an overflow, reported by the caller."""
    lines, used = 1, 0
    for word in words.split():
        needed = len(word) + (1 if used else 0)
        if used + needed > columns:
            lines, used = lines + 1, len(word)
        else:
            used += needed
    return lines


@dataclass(frozen=True)
class Box:
    width: float    # points
    height: float
    size: float     # the text's size, in points
    glyph: float    # the average width of a character, in points
    left: float     # the paragraph's left margin, in points
    before: float   # the space before a paragraph, as a fraction of the size


def box(kind: str, layout_shape: ET.Element, master: ET.Element) -> Box | None:
    """The box and the text style of a placeholder, from its layout or else from the master."""
    holders = {k: shape for (k, _), shape in placeholders(master).items()}
    inherited = holders.get(MASTER_TYPE.get(kind, kind))
    extent = None
    for shape in (layout_shape, inherited):
        found = None if shape is None else shape.find(f"{P}spPr/{A}xfrm/{A}ext")
        if found is not None and int(found.get("cx", "0")):
            extent = found
            break
    family = MASTER_TYPE.get(kind, kind)
    text_style = "titleStyle" if family == "title" else "bodyStyle" if family == "body" else "otherStyle"
    style = master.find(f"{P}txStyles/{P}{text_style}/{A}lvl1pPr")
    if extent is None or style is None:
        return None
    size, font = 0, "Calibri"
    own = (shape.find(f"{P}txBody/{A}lstStyle/{A}lvl1pPr") for shape in (layout_shape, inherited) if shape is not None)
    for level in (*own, style):
        run = None if level is None else level.find(f"{A}defRPr")
        if run is not None and run.get("sz"):
            size = int(run.get("sz", "0"))
            latin = run.find(f"{A}latin")
            font = latin.get("typeface", font) if latin is not None else font
            break
    percent, points = style.find(f"{A}spcBef/{A}spcPct"), style.find(f"{A}spcBef/{A}spcPts")
    before = (int(percent.get("val", "0")) / 100000 if percent is not None
              else int(points.get("val", "0")) / 100 / (size / 100) if points is not None and size else 0)
    return Box(int(extent.get("cx", "0")) / EMU_PER_POINT, int(extent.get("cy", "0")) / EMU_PER_POINT, size / 100,
               size / 100 * GLYPH_WIDTH.get(font, max(GLYPH_WIDTH.values())),
               int(style.get("marL", "0")) / EMU_PER_POINT, before)


def overflow(shape: ET.Element, frame: Box) -> str | None:
    """Why the text of `shape` does not fit its box, if it does not."""
    columns = int((frame.width - 2 * INSET / EMU_PER_POINT - frame.left) / frame.glyph)
    used = 0.0
    for paragraph in shape.iter(f"{A}p"):
        words = text(paragraph)
        if not words.strip():
            continue
        longest = max(words.split(), key=len)
        if len(longest) > columns:
            return f"{longest!r} is longer than a line of {columns} characters"
        used += wrapped_lines(words, columns) * frame.size * LINE_HEIGHT + frame.size * frame.before
    height = frame.height - 2 * 3.6
    return f"about {used:.0f} pt of text in a box of {height:.0f} pt" if used > height else None


def check(source: Path, built: Path) -> list[str]:
    expected, meta = expected_slides(source)
    deck = Deck(built)
    parts = deck.slides()
    errors = []
    if len(parts) != len(expected):
        errors.append(f"{len(parts)} slides, the source asks for {len(expected)}")
    for number, (part, want) in enumerate(zip(parts, expected), start=1):
        where = f"slide {number} ({want.title})"
        slide = deck.xml(part)
        layout_part = deck.related(part, "slideLayout")
        assert layout_part is not None
        master_part = deck.related(layout_part, "slideMaster")
        assert master_part is not None
        layout, master = deck.xml(layout_part), deck.xml(master_part)
        content = layout.find(f"{P}cSld")
        name = "" if content is None else content.get("name", "")
        if name != want.layout:
            errors.append(f"{where}: layout {name!r} instead of {want.layout!r}")
        boxes = placeholders(slide)
        titles = [text(shape) for (kind, _), shape in boxes.items() if kind in ("title", "ctrTitle")]
        if [straight(title) for title in titles] != [straight(want.title)]:
            errors.append(f"{where}: its title is {titles}")
        if number == 1:
            for field in ("author", "date"):
                if meta[field] not in text(slide):
                    errors.append(f"{where}: the {field} is missing")
        if want.notes and not deck.related(part, "notesSlide"):
            errors.append(f"{where}: its notes are missing")
        layout_boxes = placeholders(layout)
        for key, shape in boxes.items():
            frame = box(key[0], layout_boxes[key], master) if key in layout_boxes else None
            if frame is None:
                errors.append(f"{where}: no box for the placeholder {key}")
            elif reason := overflow(shape, frame):
                errors.append(f"{where}: the {key[0]} overflows: {reason}")
    return errors


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    problems = check(*(Path(argument) for argument in sys.argv[1:]))
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{len(problems)} problems" if problems else "the deck is sound")
    sys.exit(1 if problems else 0)
