# Next: finish the presentation on the PC that holds the benchmarks

Instructions for the Claude Code session that continues this work. Talk to
the user in Italian; the slides are in Italian, this file and the code in
English. Read the repository's `CLAUDE.md` first: the repository is public.
Delete this file once everything here is done, if the user agrees.

State as of 2026-11-25, branch `docs/beck-presentation`.

Since 2026-12-08 the talk follows a new outline, `menabo.md` (30 minutes, no
code yet): `slides.md` is derived from it by hand. What follows is about the
earlier deck (minime, beck and the benchmarks); its figures are the material
of part 3, still to be written.

## Done: tokens and time, as percentages of minime's

The slides give beck's **tokens and agents' minutes** as percentages of
minime's (minime = 100 %). The user settled the definition: only the agents
count, so the minutes are what the models took to generate, read from the
Claude Code transcripts of both, the same way. The commands, the tests, the
waits and whatever beck itself runs are left out; agents in parallel are
summed, like their tokens. Only complete runs are compared; the sums with
the stopped runs were removed.

`beck benchmark <iteration> --minime <transcripts>` computes both figures
(branch `feat/benchmark-time`, on `event_sourced_core`; its time needs the
transcripts of beck's agents in `~/.claude/projects`). Open copies of the event
stores: the command opens them read-write. It gives exactly these:

| Pilot | First round, tokens | First round, minutes | Rerun, tokens | Rerun, minutes |
|---|---|---|---|---|
| hello | 6 % | 8 % | 11 % | 19 % |
| pingpong, run 2 | 21 % | 22 % | 36 % | 54 % |
| pingpong, run 3 | 17 % | 19 % | - | - |
| paddles | 6 % | 16 % | 14 % | 49 % |
| alien-attack | 34 % | 34 % | 70 % | 84 % |

hello world r2, the clean run: 15 % of the tokens, 31 % of the minutes.
Paddles with kent left out of both (by a throwaway script, not by `beck
benchmark`): 25 % and 24 % in the first round, 59 % and 83 % in the rerun.

The first round had kent on opus, unclebob and martin on sonnet; the rerun had
all of them on opus. minime ran on Opus 5.5 (hello: joshua and simon on Sonnet
5.5), and was never rerun. New runs of beck (r2) change nothing on the slides
until one closes: then run the command and add its figures.

## To verify, then report

1. "hughes e ford … sono tornati il 23 novembre": confirmed on
   `event_sourced_core` (`docs/minime-agents.md`, dated 2026-11-23;
   `src/beck/agents/scopes.py` exists).
2. "argyris … per ora un log", and the user closing the double loop:
   confirmed by `src/beck/argyris.py` on `event_sourced_core`.
3. Pingpong examples: the slides show reconstructed ones. minime's own
   `spec.yaml` and `system.adl` exist in its pingpong pilot (`.sources/`). They
   differ: the ADL has only the cli and actors components, and the properties
   are of kind `model`. To decide: replace the examples, or keep them.
4. Eliminated agents: "joshua, marvin, linus, unclebob-pair" is a reading of
   the docs; simon as a mode of work is a TODO in the README. Not verified.
5. Argyris: 1923-2013, HBR 1977 and the thermostat come from memory (20
   degrees is an adaptation). Verify them before they are presented.
6. A likely objection: "I limiti di minime" says the tokens end before one
   component is done, yet the benchmark compares completed minime runs. The
   pilots are small; a clarifying sentence was suggested, not decided.

Also suggested, not decided: moving the two example slides right after "Perché
ha funzionato: i DSL" (they follow the double loop learning slide now).

## The build

`build.py` builds everything, the same way on Linux, macOS and Windows; the
Makefile only calls it. It needs Python 3.10 or later (standard library only),
`pandoc` (3.11 was used) and an SVG renderer for the diagrams: `rsvg-convert`
(librsvg), `resvg` or Inkscape, the first one on the PATH. The look needs two
fonts under the SIL Open Font License, Orbitron and Share Tech Mono:
`make install-fonts` (the machine that presents needs them too).

* On Linux: `make install-fonts`, then `make open`; `make install-onlyoffice`
  or `make install-libreoffice` if no office suite is installed.
* On Windows, from the repository's folder:
  `winget install JohnMacFarlane.Pandoc`; resvg from its releases
  (https://github.com/linebender/resvg/releases, `resvg-win64.zip`), its
  folder on the PATH; then `py build.py install-fonts` (for the current user,
  no administrator needed) and `py build.py open`, which opens the deck with
  the suite `.pptx` files open with. `py build.py check` checks it.

* `menabo.md` is the source: `derive.py` turns it into `slides.md` (never
  edit `slides.md` by hand). A slide's `**Foto**` puts a picture of
  `images/` beside its lines; `**Schema**` adds a slide with a diagram of
  `diagrams.py`; `**Esempio**` adds a slide with its fenced block drawn as a
  listing. The title's `**Autori**`, one point each, go on the cover.
  The diagrams share one code: cyan is deterministic code, magenta
  an LLM, white a person.
* `make` builds `build/beck.pptx` (ignored by git). `make_reference.py` draws
  the look on pandoc's default reference: an 80s neon grid, all vector shapes,
  no image. No still of any film goes into this repository: it is public.
* `make check` verifies the layouts, the titles, the notes and the text that
  fits its box (an estimate from each font's average glyph width).
* A content title holds about 29 characters per line, on two lines.
