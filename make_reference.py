"""The look of the slides: pandoc's default reference.pptx, redrawn as an 80s neon grid.

Usage: make_reference.py DEFAULT.pptx REFERENCE.pptx

A dark background, a perspective grid in cyan towards a glowing horizon, titles in Orbitron, capitals, with a
glow; the text in Share Tech Mono; magenta for the accents. Everything is drawn in the slide master and the layouts
as vector shapes: no image, no font embedded (`make install-fonts` installs both fonts, under the SIL Open Font
License). The title and section slides have a full grid, the content slides a strip at the bottom.
"""

import re
import sys
import zipfile
from pathlib import Path

WIDTH, HEIGHT = 9144000, 5143500           # 16:9, in EMU
BACKGROUND = "02040A"
TEXT = "E6FBFF"
CYAN = "00E5FF"
MAGENTA = "FF2BD6"
TITLE_FONT, BODY_FONT = "Orbitron", "Share Tech Mono"

# The content slides: the title on top, a line below it, the text, a strip of grid at the bottom.
TITLE_BOX = (457200, 150000, 8229600, 960000)
RULE_Y = 1150000
BODY_BOX = (457200, 1250000, 8229600, 3300000)
STRIP_TOP = 4640000
CAPTION_HEIGHT = 1550000                   # the lines above the figure of a caption slide


def line(shape_id: int, x1: int, y1: int, x2: int, y2: int, color: str, width: int, alpha: int,
         glow: bool = False) -> str:
    """A straight line from (x1, y1) to (x2, y2), in EMU; width in EMU, alpha in thousandths of a percent."""
    flip = ' flipH="1"' if (x2 < x1) != (y2 < y1) else ""
    effect = (f'<a:effectLst><a:glow rad="76200"><a:srgbClr val="{color}"><a:alpha val="60000"/></a:srgbClr>'
              "</a:glow></a:effectLst>") if glow else ""
    return (f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{shape_id}" name="Grid {shape_id}"/><p:cNvCxnSpPr/><p:nvPr/>'
            f'</p:nvCxnSpPr><p:spPr><a:xfrm{flip}><a:off x="{min(x1, x2)}" y="{min(y1, y2)}"/>'
            f'<a:ext cx="{abs(x2 - x1)}" cy="{abs(y2 - y1)}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/>'
            f'</a:prstGeom><a:ln w="{width}"><a:solidFill><a:srgbClr val="{color}"><a:alpha val="{alpha}"/>'
            f"</a:srgbClr></a:solidFill></a:ln>{effect}</p:spPr></p:cxnSp>")


def band(shape_id: int, top: int, bottom: int) -> str:
    """The glow above the horizon: a band from magenta to transparent."""
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="Horizon glow"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="0" y="{top}"/><a:ext cx="{WIDTH}" cy="{bottom - top}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:gradFill rotWithShape="1"><a:gsLst>'
            f'<a:gs pos="0"><a:srgbClr val="{MAGENTA}"><a:alpha val="0"/></a:srgbClr></a:gs>'
            f'<a:gs pos="100000"><a:srgbClr val="{MAGENTA}"><a:alpha val="35000"/></a:srgbClr></a:gs>'
            '</a:gsLst><a:lin ang="5400000" scaled="0"/></a:gradFill><a:ln><a:noFill/></a:ln></p:spPr>'
            "<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr/></a:p></p:txBody></p:sp>")


def grid(first_id: int, horizon: int, glow_height: int) -> str:
    """A perspective grid from the horizon to the bottom of the slide, and the horizon's glow."""
    shapes = [band(first_id, max(0, horizon - glow_height), horizon)]
    depth = HEIGHT - horizon
    centre = WIDTH // 2
    for n in range(-14, 15):                        # the lines that run towards the vanishing point
        top_x = centre + n * WIDTH // 40
        bottom_x = centre + n * WIDTH // 7
        shapes.append(line(first_id + len(shapes), top_x, horizon, bottom_x, HEIGHT, CYAN, 9525, 45000))
    step = 0.08
    y = 0.0
    while True:                                     # the cross lines, closer and closer towards the horizon
        y += step
        step *= 1.35
        if y >= 1:
            break
        shapes.append(line(first_id + len(shapes), 0, horizon + int(depth * y), WIDTH, horizon + int(depth * y),
                           CYAN, 9525, 45000))
    shapes.append(line(first_id + len(shapes), 0, horizon, WIDTH, horizon, CYAN, 19050, 100000, glow=True))
    return "".join(shapes)


def run_style(size: int, color: str, font: str, caps: bool = False, glow: bool = False) -> str:
    effect = (f'<a:effectLst><a:glow rad="101600"><a:srgbClr val="{color}"><a:alpha val="40000"/></a:srgbClr>'
              "</a:glow></a:effectLst>") if glow else ""
    capitals = ' cap="all"' if caps else ""
    return (f'<a:defRPr sz="{size}" kern="1200"{capitals}><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'{effect}<a:latin typeface="{font}"/><a:ea typeface="{font}"/><a:cs typeface="{font}"/>'
            "</a:defRPr>")


def box(x: int, y: int, cx: int, cy: int) -> str:
    return f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'


def placeholder_box(xml: str, kind: str, frame: tuple[int, int, int, int]) -> str:
    """The placeholder of type `kind` (as written in its p:ph element) placed in `frame`."""
    pattern = re.compile(r'(<p:sp>(?:(?!</p:sp>).)*?<p:ph ' + kind + r'(?:(?!</p:sp>).)*?<p:spPr)(/>|>.*?</p:spPr>)',
                         re.S)
    replaced, count = pattern.subn(lambda m: m.group(1) + ">" + box(*frame) +
                                   '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>', xml, count=1)
    if not count:
        sys.exit(f"no placeholder {kind!r}: is this pandoc's default reference?")
    return replaced


def level_style(xml: str, kind: str, style: str, align: str | None = None) -> str:
    """The first-level text style of the placeholder of type `kind`, in its own list style."""
    pattern = re.compile(r'(<p:sp>(?:(?!</p:sp>).)*?<p:ph ' + kind + r'(?:(?!</p:sp>).)*?)<a:lstStyle>.*?</a:lstStyle>'
                         r'|(<p:sp>(?:(?!</p:sp>).)*?<p:ph ' + kind + r'(?:(?!</p:sp>).)*?)<a:lstStyle/>', re.S)
    where = f' algn="{align}"' if align else ""
    own = f'<a:lstStyle><a:lvl1pPr marL="0" indent="0"{where}><a:buNone/>{style}</a:lvl1pPr></a:lstStyle>'
    replaced, count = pattern.subn(lambda m: (m.group(1) or m.group(2)) + own, xml, count=1)
    if not count:
        sys.exit(f"no text style for {kind!r}: is this pandoc's default reference?")
    return replaced


def master(xml: str) -> str:
    xml = re.sub(r"<p:bg>.*?</p:bg>", f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{BACKGROUND}"/></a:solidFill>'
                 "<a:effectLst/></p:bgPr></p:bg>", xml, count=1, flags=re.S)
    xml = placeholder_box(xml, 'type="title"', TITLE_BOX)
    xml = placeholder_box(xml, 'type="body"', BODY_BOX)
    xml = xml.replace('anchor="ctr"><a:normAutofit/>', 'anchor="b"><a:normAutofit/>', 1)   # the title sits on its line
    decoration = (line(80, TITLE_BOX[0], RULE_Y, TITLE_BOX[0] + TITLE_BOX[2], RULE_Y, MAGENTA, 19050, 100000, glow=True)
                  + grid(100, STRIP_TOP, 250000))
    xml = xml.replace("</p:grpSpPr>", "</p:grpSpPr>" + decoration, 1)   # behind every placeholder
    title = re.search(r"<p:titleStyle>.*?</p:titleStyle>", xml, re.S)
    assert title is not None
    xml = xml.replace(title.group(0), "<p:titleStyle><a:lvl1pPr algn=\"l\" rtl=\"0\" eaLnBrk=\"1\" latinLnBrk=\"0\" "
                      'hangingPunct="1"><a:lnSpc><a:spcPct val="90000"/></a:lnSpc><a:spcBef><a:spcPct val="0"/>'
                      f"</a:spcBef><a:buNone/>{run_style(2600, CYAN, TITLE_FONT, caps=True, glow=True)}</a:lvl1pPr>"
                      "</p:titleStyle>")
    for level, size in ((1, 2400), (2, 2000), (3, 1800), (4, 1600), (5, 1600)):
        style = ('<a:spcBef><a:spcPts val="1200"/></a:spcBef>'
                 f'<a:buClr><a:srgbClr val="{MAGENTA}"/></a:buClr><a:buSzPct val="70000"/>'
                 '<a:buFont typeface="Arial"/><a:buChar char="&#9632;"/>' + run_style(size, TEXT, BODY_FONT))
        xml = re.sub(rf"(<p:bodyStyle>.*?<a:lvl{level}pPr[^>]*>).*?(</a:lvl{level}pPr>)",
                     rf"\g<1>{style}\g<2>", xml, count=1, flags=re.S)
    return xml


def full_grid_layout(xml: str, title_kind: str, title_frame: tuple[int, int, int, int],
                     other_kind: str | None, other_frame: tuple[int, int, int, int] | None, horizon: int,
                     title_size: int, other_style: str) -> str:
    """A layout with a grid of its own, from `horizon` down, instead of the master's decoration."""
    xml = xml.replace("<p:cSld", '<p:cSld', 1)
    xml = re.sub(r"<p:sldLayout ", '<p:sldLayout showMasterSp="0" ', xml, count=1)
    xml = placeholder_box(xml, title_kind, title_frame)
    xml = level_style(xml, title_kind, run_style(title_size, CYAN, TITLE_FONT, caps=True, glow=True), "ctr")
    if other_kind and other_frame:
        xml = placeholder_box(xml, other_kind, other_frame)
        xml = level_style(xml, other_kind, other_style, "ctr")
    return xml.replace("</p:grpSpPr>", "</p:grpSpPr>" + grid(100, horizon, 900000), 1)


def theme(xml: str) -> str:
    colors = {"dk1": TEXT, "lt1": BACKGROUND, "dk2": CYAN, "lt2": "0B1030", "accent1": CYAN, "accent2": MAGENTA,
              "accent3": "FF8A00", "accent4": "7B5CFF", "accent5": "39FF14", "accent6": "FFE600",
              "hlink": CYAN, "folHlink": MAGENTA}
    for name, value in colors.items():
        xml = re.sub(rf"<a:{name}>.*?</a:{name}>", f'<a:{name}><a:srgbClr val="{value}"/></a:{name}>', xml,
                     count=1, flags=re.S)
    xml = re.sub(r'(<a:majorFont><a:latin typeface=")[^"]*', rf"\g<1>{TITLE_FONT}", xml, count=1)
    return re.sub(r'(<a:minorFont><a:latin typeface=")[^"]*', rf"\g<1>{BODY_FONT}", xml, count=1)


def caption_layout(xml: str) -> str:
    """Content with Caption, the layout pandoc gives a slide of text and a picture: the text on top, as on a content
    slide, the picture below it, across the whole width."""
    for kind in ('type="title"', 'type="body" sz="half" idx="2"', 'idx="1"'):
        xml = re.sub(r'(<p:sp>(?:(?!</p:sp>).)*?<p:ph ' + re.escape(kind) + r'/>(?:(?!</p:sp>).)*?)'
                     r'<a:bodyPr[^>]*?/>\s*<a:lstStyle>.*?</a:lstStyle>', r"\g<1><a:bodyPr/><a:lstStyle/>", xml, count=1,
                     flags=re.DOTALL)
    xml = placeholder_box(xml, 'type="title"', TITLE_BOX)
    xml = placeholder_box(xml, 'type="body" sz="half" idx="2"', (BODY_BOX[0], BODY_BOX[1], BODY_BOX[2], CAPTION_HEIGHT))
    figure_top = BODY_BOX[1] + CAPTION_HEIGHT
    return placeholder_box(xml, 'idx="1"', (BODY_BOX[0], figure_top, BODY_BOX[2], STRIP_TOP - 90000 - figure_top))


def layout_name(xml: str) -> str:
    found = re.search(r'<p:cSld name="([^"]*)"', xml)
    return found.group(1) if found else ""


def build(default: Path, reference: Path) -> None:
    with zipfile.ZipFile(default) as source, zipfile.ZipFile(reference, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            data = source.read(item.filename)
            if item.filename == "ppt/theme/theme1.xml":
                data = theme(data.decode()).encode()
            elif item.filename == "ppt/slideMasters/slideMaster1.xml":
                data = master(data.decode()).encode()
            elif item.filename.startswith("ppt/slideLayouts/slideLayout") and item.filename.endswith(".xml"):
                xml = data.decode()
                subtitle = run_style(1600, MAGENTA, BODY_FONT)
                if layout_name(xml) == "Title Slide":
                    xml = full_grid_layout(xml, 'type="ctrTitle"', (685800, 600000, 7772400, 1600000),
                                           'type="subTitle"', (1371600, 2250000, 6400800, 950000), 3300000,
                                           3000, subtitle)
                elif layout_name(xml) == "Content with Caption":
                    xml = caption_layout(xml)
                elif layout_name(xml) == "Section Header":
                    xml = full_grid_layout(xml, 'type="title"', (685800, 1300000, 7772400, 1400000),
                                           None, None, 3100000, 3600, subtitle)
                data = xml.encode()
            target.writestr(item, data)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(Path(sys.argv[1]), Path(sys.argv[2]))
