"""Draw the talk's diagrams as SVG, in the deck's look: an 80s neon line on a dark ground.

Usage: diagrams.py OUTDIR              every diagram, as OUTDIR/<name>.svg
       diagrams.py listing SOURCE SVG  a listing of the menabò's examples (derive.py writes SOURCE)

One colour per kind of actor, the same in every diagram: cyan is deterministic code (and its data), magenta is an
LLM, white is a person. Every diagram is 1600x640, the aspect of a content slide's body box.
"""

import math
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 1600, 640
INK = {"code": "#00E5FF", "llm": "#FF2BD6", "human": "#E6FBFF", "red": "#FF3B5C", "green": "#39FF88",
       "blue": "#4F8BFF"}
DIM = "#8FB3C4"
GROUND = "#02040A"
MONO, DISPLAY = "Share Tech Mono", "Orbitron"
MONO_WIDTH = 0.56  # the average glyph width of Share Tech Mono, in em, with a margin
MONO_ADVANCE = 0.54  # its exact advance, as rsvg draws it


@dataclass
class Drawing:
    """An SVG being drawn: its shapes, then its labels on top."""

    shapes: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    height: int = HEIGHT

    def text(self, x: float, y: float, line: str, size: int = 30, ink: str = INK["human"], anchor: str = "middle",
             font: str = MONO) -> None:
        self.labels.append(
            f'<text x="{x:.0f}" y="{y:.0f}" font-family="{font}" font-size="{size}" fill="{ink}" '
            f'text-anchor="{anchor}" dominant-baseline="central">{escape(line)}</text>')

    def box(self, x: float, y: float, w: float, h: float, label: str, kind: str = "code", sub: str = "") -> None:
        """A rounded box with a label of one or more lines and, under it, a dimmer line."""
        fits(label, 30, w, sub)
        ink = INK[kind]
        self.shapes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{ink}" fill-opacity="0.07" '
            f'stroke="{ink}" stroke-width="3" filter="url(#glow)"/>')
        lines = label.split("\n") + ([sub] if sub else [])
        top = y + h / 2 - (len(lines) - 1) * 19
        for index, line in enumerate(lines):
            dim = sub and index == len(lines) - 1
            self.text(x + w / 2, top + index * 38, line, 24 if dim else 30, DIM if dim else INK["human"])

    def store(self, x: float, y: float, w: float, h: float, label: str, sub: str = "") -> None:
        """A cylinder: data that code keeps."""
        fits(label, 30, w, sub)
        ink, rim = INK["code"], 22
        self.shapes.append(
            f'<path d="M{x},{y + rim} a{w / 2},{rim} 0 0 0 {w},0 a{w / 2},{rim} 0 0 0 {-w},0 v{h - 2 * rim} '
            f'a{w / 2},{rim} 0 0 0 {w},0 v{-(h - 2 * rim)}" fill="{ink}" fill-opacity="0.07" stroke="{ink}" '
            f'stroke-width="3" filter="url(#glow)"/>')
        middle = y + h / 2 + rim / 2
        if sub:
            self.text(x + w / 2, middle - 19, label)
            self.text(x + w / 2, middle + 19, sub, 24, DIM)
        else:
            self.text(x + w / 2, middle, label)

    def node(self, x: float, y: float, label: str) -> None:
        self.shapes.append(f'<circle cx="{x}" cy="{y}" r="38" fill="{INK["code"]}" fill-opacity="0.07" '
                           f'stroke="{INK["code"]}" stroke-width="3" filter="url(#glow)"/>')
        self.text(x, y, label, 30, INK["human"], font=DISPLAY)

    def arrow(self, path: str, kind: str = "code", label: str = "", at: tuple[float, float] | None = None,
              dashed: bool = False, size: int = 24, head: bool = True) -> None:
        """A line along an SVG path, with an arrowhead and an optional label on a dark plate."""
        dash = ' stroke-dasharray="12 9"' if dashed else ""
        end = f' marker-end="url(#head-{kind})"' if head else ""
        self.shapes.append(f'<path d="{path}" fill="none" stroke="{INK[kind]}" stroke-width="3"{dash}{end} '
                           f'filter="url(#glow)"/>')
        if label and at:
            self.plate(at[0], at[1], label, size, INK[kind])

    def plate(self, x: float, y: float, line: str, size: int = 24, ink: str = DIM) -> None:
        width = len(line) * size * MONO_WIDTH + 16
        self.labels.append(f'<rect x="{x - width / 2:.0f}" y="{y - size * 0.75:.0f}" width="{width:.0f}" '
                           f'height="{size * 1.5:.0f}" fill="{GROUND}" fill-opacity="0.85"/>')
        self.text(x, y, line, size, ink)

    def heading(self, x: float, y: float, line: str, kind: str = "code", anchor: str = "start") -> None:
        self.text(x, y, line.upper(), 26, INK[kind], anchor, DISPLAY)

    def legend(self, kinds: tuple[str, ...] = ("code", "llm", "human")) -> None:
        names = {"code": "codice", "llm": "LLM", "human": "persona"}
        x: float = WIDTH - 20
        for kind in reversed(kinds):
            width = len(names[kind]) * 22 * MONO_WIDTH
            self.text(x, HEIGHT - 22, names[kind], 22, DIM, "end")
            self.shapes.append(f'<rect x="{x - width - 30:.0f}" y="{HEIGHT - 31}" width="18" height="18" '
                               f'fill="{INK[kind]}"/>')
            x -= width + 60

    def svg(self) -> str:
        heads = "".join(
            f'<marker id="head-{kind}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="18" markerHeight="18" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="{ink}"/></marker>'
            for kind, ink in INK.items())
        # In user space: a box relative to a straight line is zero high, and the line would vanish.
        glow = (f'<filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="{WIDTH}" height="{self.height}">'
                '<feGaussianBlur stdDeviation="4" result="blur"/>'
                '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
        body = "\n".join(self.shapes + self.labels)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{self.height}" '
                f'viewBox="0 0 {WIDTH} {self.height}">\n<defs>{glow}{heads}</defs>\n{body}\n</svg>\n')


def fits(label: str, size: int, width: float, sub: str = "") -> None:
    """Fail on a label wider than its box, so a long word never runs over the line."""
    for line, line_size in [(line, size) for line in label.split("\n")] + [(sub, 24)]:
        if len(line) * line_size * MONO_WIDTH > width - 24:
            raise ValueError(f"{line!r} does not fit a box {width} wide")


def three_kinds(d: Drawing) -> None:
    """2.2: how much of each kind of system is code, and how much is prompt; agentic SDLC is no kind of its own."""
    rows = [("Agentic workflow", [("code", 260, ""), ("llm", 90, ""), ("code", 330, ""), ("llm", 90, ""),
                                  ("code", 230, "")], "codice con qualche domanda a un LLM"),
            ("Agent", [("code", 90, "MCP"), ("llm", 910, "")], "quasi tutto prompt, il codice è infrastruttura")]
    for index, (name, parts, sub) in enumerate(rows):
        y = 60 + index * 175
        d.heading(40, y + 45, name, "human")
        x = 480
        for kind, width, label in parts:
            d.shapes.append(f'<rect x="{x}" y="{y + 10}" width="{width - 6}" height="70" rx="6" fill="{INK[kind]}" '
                            f'fill-opacity="0.22" stroke="{INK[kind]}" stroke-width="3" filter="url(#glow)"/>')
            if label:
                d.text(x + (width - 6) / 2, y + 45, label, 26, INK["human"])
            x += width
        d.text(480, y + 115, sub, 24, DIM, "start")
    d.heading(40, 455, "Agentic SDLC?", "human")
    d.shapes.append('<rect x="480" y="420" width="994" height="70" rx="6" fill="none" stroke="#8FB3C4" '
                    'stroke-width="3" stroke-dasharray="12 9"/>')
    d.text(977, 455, "?", 40, INK["human"], font=DISPLAY)
    d.text(480, 525, "non un tipo a sé: un agent o un workflow, specializzato", 24, DIM, "start")
    d.legend(("code", "llm"))


def deterministic_first(d: Drawing) -> None:
    """2.3: a chain of responsibility; the LLM fills the holes."""
    d.box(30, 150, 250, 130, "Evento")
    d.box(370, 150, 330, 130, "Handler\ndeterministico")
    d.box(800, 150, 330, 130, "Agente piccolo", "llm", "Haiku")
    d.box(1230, 150, 330, 130, "Utente", "human", "architetto")
    d.arrow("M280,215 H362")
    d.arrow("M700,215 H792", label="non basta", at=(746, 120))
    d.arrow("M1130,215 H1222", "llm", "non basta", (1176, 120))
    d.box(370, 440, 1190, 100, "Decisione: un nuovo evento")
    for x, kind, share in [(535, "code", "quasi sempre"), (965, "llm", "a volte"), (1395, "human", "di rado")]:
        d.arrow(f"M{x},280 V432", kind, share, (x, 360))
    d.legend()


def double_loop(d: Drawing) -> None:
    """2.7: one agent audits the turns of another; a third rewrites the prompt that broke the rules."""
    d.box(40, 120, 330, 130, "Utente", "human", "dà un comando")
    d.box(635, 120, 330, 130, "Agente A", "llm", "direttive di massima")
    d.box(1230, 120, 330, 130, "Agente B", "llm", "audit dei turni")
    d.store(1230, 400, 330, 150, "Violazioni", "delle regole")
    d.box(635, 410, 330, 130, "Agente C", "llm", "riscrive il prompt")
    d.arrow("M370,185 H627", "human")
    d.arrow("M965,185 H1222", "llm", "i turni", (1095, 150), size=22)
    d.arrow("M1395,250 V392", "llm", "registra", (1395, 320), size=22)
    d.arrow("M1230,475 H973", "code")
    d.arrow("M800,410 V258", "llm", "nuovo prompt di A", (800, 334), dashed=True, size=22)
    d.plate(300, 475, "2° anello: correggi la regola", 24, INK["llm"])
    d.legend()


def json_in_out(d: Drawing) -> None:
    """2.11: an LLM as a pure function, between two schemas."""
    d.box(80, 170, 280, 130, "beck", sub="l'input")
    d.box(500, 150, 400, 170, "LLM", "llm", "zero tool, zero stato")
    d.box(1040, 170, 240, 130, "beck", sub="valida")
    d.box(1360, 170, 220, 130, "Azioni", sub="commit, test")
    d.arrow("M360,235 H492", label="JSON", at=(426, 150))
    d.arrow("M900,235 H1032", "llm", "JSON", (966, 150))
    d.arrow("M1280,235 H1352", label="ok", at=(1316, 150))
    d.arrow("M1160,300 V420 H700 V328", "code", "fuori schema: rifiutato", (930, 420))
    d.plate(800, 530, "entra JSON, esce JSON: una decisione", 28, INK["human"])
    d.legend(("code", "llm"))


def specs(d: Drawing) -> None:
    """2.6 and 2.7: the architecture says where to test, the domain what."""
    d.box(30, 70, 420, 150, "Spec architettura", sub="componenti, dipendenze")
    d.box(30, 400, 420, 150, "Domain spec", sub="invarianti, proprietà")
    d.store(620, 205, 340, 190, "Grafo", "ogni nodo ha un id")
    d.box(1150, 40, 420, 120, "Fitness function", sub="scritte da ford")
    d.box(1150, 250, 420, 120, "Test", sub="citano l'id")
    d.box(1150, 460, 420, 120, "Test property-based", sub="dalle proprietà")
    d.arrow("M450,130 C560,130 560,260 612,270")
    d.arrow("M450,470 C560,470 560,340 612,330")
    d.arrow("M450,100 H1142", label="dove testare", at=(800, 100))
    d.arrow("M450,520 H1142", label="cosa testare", at=(800, 520))
    d.arrow("M960,300 C1050,300 1050,310 1142,310")


def tdd(d: Drawing) -> None:
    """2.2: minime at first: the agent runs the tests itself, and linus only commits what the agent declares."""
    rows = [("rosso", "red", "unclebob", "scrive un test, lo esegue", "Commit rosso", "test:"),
            ("verde", "green", "unclebob", "scrive il codice, lo esegue", "Commit verde", "feat:"),
            ("blu", "blue", "martin", "refactor, esegue i test", "Commit blu", "un fixup")]
    for index, (name, kind, agent, task, commit, note) in enumerate(rows):
        top = 73 + index * 200
        d.heading(30, top - 25, name, kind)
        d.box(30, top, 440, 100, agent, "llm", task)
        d.box(700, top, 300, 100, "linus", sub="solo il commit")
        d.box(1190, top, 350, 100, commit, kind, note)
        d.arrow(f"M470,{top + 50} H692", "llm", "lo dice l'agente", (585, top + 15), dashed=True, size=22)
        d.arrow(f"M1000,{top + 50} H1182", kind)
    d.arrow("M1365,173 V223 H250 V265", "red")
    d.arrow("M1365,373 V423 H250 V465", "green", "unità finita", (800, 423), size=22)
    d.arrow("M1540,323 H1580 V18 H250 V65", "green", "prossimo test", (1100, 18), size=22)
    d.legend()


def tdd_review(d: Drawing) -> None:
    """2.3: the next step of minime: martin audits the red and green commits, linus squashes, then the reviews."""
    d.heading(30, 40, "per componente", "llm")
    d.box(30, 80, 360, 120, "unclebob", "llm", "scrive ed esegue i test")
    d.box(540, 80, 300, 120, "linus", sub="commit test: / feat:")
    d.arrow("M390,125 H532", "llm", "rosso, verde", (465, 60), size=20)
    d.arrow("M540,175 H398", "code", "prossimo test", (465, 230), size=20)
    d.box(960, 80, 340, 120, "martin", "llm", "audit rosso/verde")
    d.arrow("M840,140 H952", "code", "unità finita", (900, 60), size=20)
    d.box(1400, 80, 180, 120, "Utente", "human", "approva")
    d.arrow("M1300,140 H1392", "llm")
    d.box(1280, 380, 300, 120, "linus", sub="squash")
    d.arrow("M1490,200 V372", "human")
    d.box(780, 380, 380, 120, "martin", "llm", "review del commit")
    d.arrow("M1280,440 H1168", "code", "un commit per unità", (1220, 525), size=20)
    d.box(330, 380, 330, 120, "Utente", "human", "review, correzioni")
    d.arrow("M780,440 H668", "llm", "i rilievi", (724, 525), size=20)
    d.arrow("M330,440 H210 V208", "human", "fixup", (210, 300), dashed=True, size=20)
    d.legend()


def event_sourcing(d: Drawing) -> None:
    """2.10: beck is a reactor around its event store; the graph is the only projection."""
    d.store(620, 215, 360, 200, "Event store", "unica fonte di verità")
    d.box(60, 60, 380, 130, "Policy", sub="evento → comando")
    d.box(60, 440, 380, 130, "Executor", sub="beck, agente o utente")
    d.store(1160, 50, 380, 160, "Grafo", "la proiezione")
    d.box(1160, 440, 380, 130, "Agenti", "llm", "JSON in, JSON out")
    d.arrow("M620,280 C520,280 520,125 448,125", "code", "eventi", (520, 220))
    d.arrow("M250,190 V432", "code", "comando", (250, 310))
    d.arrow("M440,505 C540,505 540,360 612,360", "code", "nuovi eventi", (520, 440))
    d.arrow("M980,280 C1080,280 1080,130 1152,130", "code", "proietta", (1080, 210))
    d.arrow("M1350,210 V432", "code", "fetta JSON", (1350, 320))
    d.arrow("M1160,535 H448", "llm", "turno", (800, 535), head=True)
    d.plate(800, 600, "ogni evento si riesegue: replay, benchmark, A/B test", 24, INK["human"])


ARCHITECTURE = """architecture: 1
system: {id: pingpong-system}
elements:
- kind: component
  id: round-count
  boundary: concrete
- kind: component
  id: actors
  depends_on: [round-count]
- kind: component
  id: cli
  depends_on: [round-count, actors]"""


def beck_lifecycle(d: Drawing) -> None:
    """2.13: the DSLs fill the graph; beck walks it and emits events, the policies command the agents, and their
    commands become new events, which update the projection."""
    d.box(30, 100, 220, 120, "DSL", sub="ADL, spec")
    d.store(340, 85, 260, 150, "Grafo", "la projection")
    d.box(690, 100, 300, 120, "beck", sub="ripercorre il grafo")
    d.store(1080, 85, 260, 150, "Eventi", "event store")
    d.box(1080, 420, 260, 120, "Policy", sub="decidono")
    d.box(690, 420, 300, 120, "Agenti", "llm", "JSON in, JSON out")
    d.arrow("M250,160 H332", label="popola", at=(291, 128), size=20)
    d.arrow("M600,160 H682")
    d.arrow("M990,160 H1072", label="emette", at=(1031, 128), size=20)
    d.arrow("M1210,243 V412")
    d.arrow("M1080,480 H998", label="comandi", at=(1039, 448), size=20)
    d.arrow("M840,420 V228", "llm", "altri comandi", (840, 320), size=22)
    d.arrow("M1340,160 C1480,160 1480,20 900,20 C520,20 470,40 470,77", "code", "nuovi eventi: si aggiorna la projection",
            (900, 20), size=22)
    d.legend(("code", "llm"))


def architecture_units(d: Drawing) -> None:
    """2.11: each component of the architecture is a unit; the units run at once and land in dependency order."""
    code(d, 30, 40, ARCHITECTURE.split("\n"), 24, 44, "yaml")
    d.heading(30, 600, "architecture.yaml")
    for index, (line, name) in enumerate([(4, "round-count"), (7, "actors"), (10, "cli")]):
        y = 40 + line * 44
        start = 30 + len(f"  id: {name}") * 24 * MONO_WIDTH + 14
        d.arrow(f"M{start:.0f},{y} H632", "code", dashed=True)
        d.box(640, y - 50, 320, 100, "unclebob", "llm", name)
        d.box(1040, y - 50, 300, 100, "martin", "llm", name)
        d.arrow(f"M960,{y} H1032", "llm")
        d.arrow(f"M1340,{y} H1432", "code", f"{index + 1}°", (1386, y - 28), size=22)
    d.shapes.append(f'<rect x="1440" y="140" width="40" height="420" rx="6" fill="{INK["code"]}" fill-opacity="0.22" '
                    f'stroke="{INK["code"]}" stroke-width="3" filter="url(#glow)"/>')
    d.labels.append(f'<text x="1540" y="350" font-family="{DISPLAY}" font-size="26" fill="{INK["code"]}" '
                    f'text-anchor="middle" dominant-baseline="central" transform="rotate(90 1540 350)">'
                    'FEATURE BRANCH</text>')


def ab_test(d: Drawing) -> None:
    """2.16: an A/B test: one node of the graph, two unclebob and martin cycles on two models, then the measures."""
    d.box(30, 250, 280, 120, "round-count", sub="un nodo")
    for y, model in ((110, "Opus"), (390, "Sonnet")):
        d.heading(420, y - 25, model, "llm")
        d.box(420, y, 300, 120, "unclebob", "llm", model)
        d.box(810, y, 300, 120, "martin", "llm", model)
        d.arrow(f"M310,310 C365,310 360,{y + 60} 412,{y + 60}", "code", dashed=True)
        d.arrow(f"M720,{y + 60} H802", "llm")
        d.arrow(f"M1110,{y + 60} C1165,{y + 60} 1160,310 1212,310", "llm")
    d.box(1220, 250, 350, 120, "Confronto", sub="token, tempo, esito")
    d.plate(800, 590, "stesso nodo, stesso input: cambia solo il modello", 24, INK["human"])
    d.legend(("code", "llm"))


def agent(d: Drawing) -> None:
    """3.4: the agent row of 2.1 on its own, under the lines of its slide: all prompt, the code only infrastructure."""
    d.height = 440
    d.text(40, 50, "AGENT", 48, INK["human"], "start", DISPLAY)
    d.shapes.append(f'<rect x="40" y="110" width="220" height="300" rx="8" fill="{INK["code"]}" fill-opacity="0.22" '
                    f'stroke="{INK["code"]}" stroke-width="3" filter="url(#glow)"/>')
    d.text(150, 260, "MCP", 56, INK["human"])
    d.shapes.append(f'<rect x="270" y="110" width="1290" height="300" rx="8" fill="{INK["llm"]}" fill-opacity="0.22" '
                    f'stroke="{INK["llm"]}" stroke-width="3" filter="url(#glow)"/>')
    d.text(915, 260, "prompt", 56, INK["human"])


def minime_agents(d: Drawing) -> None:
    """2.6: minime, a coding agent where even the orchestrator is an LLM; linus, which commits, is its only script."""
    d.box(30, 255, 230, 110, "Utente", "human")
    d.box(360, 235, 300, 150, "kent", "llm", "orchestratore")
    d.box(360, 40, 300, 110, "simon", "llm", "documenta")
    d.box(360, 480, 300, 110, "joshua", "llm", "audit dei turni")
    d.box(30, 480, 270, 110, "argyris", "llm", "corregge i prompt")
    d.arrow("M260,290 H352", "human")
    d.arrow("M360,330 H268", "llm")
    d.arrow("M510,235 V158", "llm", dashed=True)
    d.arrow("M510,385 V472", "llm", dashed=True)
    d.arrow("M360,535 H308", "llm")
    d.arrow("M145,365 V472", "human", "approva", (145, 420), size=22)
    workers = [("hughes", "il dominio"), ("ford", "l'architettura"), ("unclebob", "il TDD"),
               ("martin", "il refactor"), ("marvin", "AGENTS.md")]
    for index, (name, task) in enumerate(workers):
        y = 30 + index * 120
        d.box(1180, y, 380, 96, name, "llm", task)
        d.arrow(f"M660,310 C900,310 940,{y + 48} 1172,{y + 48}", "llm")
    d.box(30, 60, 270, 110, "linus", sub="l'unico script")
    d.plate(920, 612, "tutto LLM, anche l'orchestratore", 24, INK["human"])


def beck_flow(d: Drawing) -> None:
    """2.10: an iteration of beck, from the interview to the close."""
    phases = [("Intervista", ["configurazione", "domande", "branch"], "kent", "risponde"),
              ("Ricognizione", ["toolchain", "ambiente, suite", "lista della spesa"], "kent", "approva la lista"),
              ("Modello", ["dominio", "architettura", "interfacce", "fitness function"], "kent", "approva il modello"),
              ("TDD", ["rosso verificato", "verde verificato", "commit a ogni fase"], "unclebob", ""),
              ("Refactor", ["review", "fixup verificati", "squash, landing"], "martin", "i trade-off"),
              ("Chiusura", ["integrazione", "suite e check", "review, PR"], "martin, kent", "review, chiude")]
    for index, (name, steps, agents, user) in enumerate(phases):
        x = 20 + index * 264
        d.box(x, 130, 228, 100, name)
        if index:
            d.arrow(f"M{x - 36},180 H{x - 8}")
        for step, line in enumerate(steps):
            d.text(x + 114, 270 + step * 32, line, 22, DIM)
        d.text(x + 114, 420, agents, 24, INK["llm"])
        if user:
            d.text(x + 114, 462, user, 22, INK["human"])
    d.arrow("M812,118 V105 H1304 V118", head=False)
    d.text(1058, 80, "per unità, in parallelo", 22, INK["code"])
    d.shapes.append(f'<rect x="20" y="510" width="1548" height="60" rx="8" fill="{INK["code"]}" fill-opacity="0.12" '
                    f'stroke="{INK["code"]}" stroke-width="3" filter="url(#glow)"/>')
    d.text(794, 540, "event store: ogni passo è un evento", 26, INK["human"])
    d.legend()


KEYWORD = re.compile(r"[A-Z][A-Z:]+[A-Z]")
YAML_LINE = re.compile(r"^(\s*)(- )?(?:([\w-]+)(:))?(.*)$")


def spans(line: str, lang: str) -> list[tuple[str, str]]:
    """One line of a listing in coloured pieces: YAML keys in cyan, ADL keywords in magenta, the rest in white."""
    if lang == "yaml":
        indent, dash, key, colon, rest = YAML_LINE.match(line).groups()  # type: ignore[union-attr]
        return [(indent, DIM), (dash or "", INK["llm"]), (key or "", INK["code"]), (colon or "", DIM),
                (rest, INK["human"])]
    pieces, last = [], 0
    for word in KEYWORD.finditer(line):
        pieces += [(line[last:word.start()], INK["human"]), (word.group(), INK["llm"])]
        last = word.end()
    return [*pieces, (line[last:], INK["human"])]


def code(d: Drawing, x: float, y: float, lines: list[str], size: int, pitch: float, lang: str) -> None:
    """A listing, each piece placed at its column: rsvg drops the spaces at the edges of a tspan."""
    advance = size * MONO_ADVANCE
    for index, line in enumerate(lines):
        column, tspans = 0, ""
        for piece, ink in spans(line, lang):
            text = piece.lstrip(" ")
            column += len(piece) - len(text)
            if text:
                tspans += f'<tspan x="{x + column * advance:.1f}" fill="{ink}">{escape(text)}</tspan>'
            column += len(text)
        d.labels.append(f'<text y="{y + index * pitch:.0f}" font-family="{MONO}" font-size="{size}" '
                        f'dominant-baseline="central" xml:space="preserve">{tspans}</text>')


def wrap(line: str, width: int) -> list[str]:
    """A line cut at its spaces to at most width characters; the pieces after the first are indented further."""
    margin = " " * (len(line) - len(line.lstrip(" ")))
    pieces, current = [], margin
    for word in line.lstrip(" ").split(" "):
        if current.strip() and len(current) + 1 + len(word) > width:
            pieces.append(current)
            current = margin + "  " + word
        else:
            current = f"{current} {word}" if current.strip() else current + word
    return [*pieces, current]


def listing(source: Path, target: Path) -> None:
    """Draw a listing in one or two columns, at the largest size that fits the diagram's box."""
    lang, *lines = source.read_text(encoding="utf-8").rstrip("\n").split("\n")
    for size in range(28, 13, -1):
        for columns in (1, 2):
            width = int((WIDTH - 60 - (columns - 1) * 60) / columns / (size * MONO_WIDTH))
            wrapped = [piece for line in lines for piece in wrap(line, width)]
            rows = math.ceil(len(wrapped) / columns)
            if rows * size * 1.35 <= HEIGHT - 40:
                drawing = Drawing()
                for column in range(columns):
                    x = 30 + column * (WIDTH - 60 + 60) / columns
                    chunk = wrapped[column * rows:(column + 1) * rows]
                    code(drawing, x, 20 + size * 0.7, chunk, size, size * 1.35, lang)
                target.write_text(drawing.svg(), encoding="utf-8", newline="\n")
                return
    raise ValueError(f"{source}: too long for a slide")


def code_mode(d: Drawing) -> None:
    """3.1: Uber's code mode and beck's test summary are the same move."""
    d.heading(30, 40, "Uber")
    d.box(30, 80, 400, 140, "Tool e API", sub="oltre 1.000 tool MCP")
    d.box(560, 80, 400, 140, "Python", sub="legge tutto il payload")
    d.box(1180, 80, 390, 140, "Modello", "llm", "solo i campi scelti")
    d.heading(30, 340, "beck")
    d.box(30, 380, 400, 140, "Report JUnit", sub="XML dei test")
    d.box(560, 380, 400, 140, "Parser", sub="deterministico")
    d.box(1180, 380, 390, 140, "unclebob", "llm", "ALL_OK o chi fallisce")
    d.arrow("M430,150 H552")
    d.arrow("M960,150 H1172", label="pochi campi", at=(1066, 115), size=22)
    d.arrow("M430,450 H552")
    d.arrow("M960,450 H1172", label="un riassunto", at=(1066, 415), size=22)
    d.arrow("M760,520 V580 H1052", "llm", dashed=True, head=True)
    d.text(1065, 580, "Haiku, se il parser non basta (mai successo)", 22, INK["llm"], "start")


DIAGRAMS: dict[str, Callable[[Drawing], None]] = {
    "three-kinds": three_kinds,
    "deterministic-first": deterministic_first,
    "double-loop": double_loop,
    "json-in-out": json_in_out,
    "specs": specs,
    "tdd": tdd,
    "tdd-review": tdd_review,
    "event-sourcing": event_sourcing,
    "beck-lifecycle": beck_lifecycle,
    "architecture-units": architecture_units,
    "minime-agents": minime_agents,
    "ab-test": ab_test,
    "agent": agent,
    "beck-flow": beck_flow,
    "code-mode": code_mode,
}


def main(args: list[str]) -> None:
    if args[0] == "listing":
        listing(Path(args[1]), Path(args[2]))
        return
    out = Path(args[0])
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in DIAGRAMS.items():
        drawing = Drawing()
        draw(drawing)
        (out / f"{name}.svg").write_text(drawing.svg(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
