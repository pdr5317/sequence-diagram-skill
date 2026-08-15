---
name: sequence-diagram
description: Generate UML sequence diagrams as PNG or SVG using sequencediagram.org's client-side JavaScript API driven by headless Chromium. Use when asked to draw, render, or update a sequence diagram; to visualize a call flow, protocol handshake, API interaction, or service-to-service exchange; or to turn a described process into a diagram image.
allowed-tools: [Read, Write, Edit, Bash]
---

# Sequence Diagram (sequencediagram.org)

Render sequence diagrams to PNG/SVG from a compact text DSL.

## How this works (read once)

sequencediagram.org has **no REST API**. All parsing and drawing is client
side, and the only programmatic surface is a JavaScript API on the loaded
page:

```js
SEQ.api.generatePngDataUrl(source, callback)
SEQ.api.generateSvgDataUrl(source, callback)
```

`scripts/render.py` loads the page in headless Chromium, calls that API, and
decodes the returned `data:` URL to a file. Do not look for an HTTP endpoint;
there isn't one. Diagram source is sent to the page but never uploaded --
rendering happens locally in the browser context.

## Prerequisites

```bash
pip install playwright
playwright install chromium
```

If `render.py` exits telling you playwright is missing, run the above. Do not
fall back to hand-drawn ASCII or Mermaid unless the user asks -- fix the
dependency instead.

## Workflow

1. Write the diagram source to a `.txt` file (keep it, so it can be revised).
2. Render it.
3. Read the PNG back to check it before showing the user -- silent syntax
   mistakes produce a *valid but wrong* diagram (see Gotchas).

```bash
python scripts/render.py flow.txt                 # -> flow.png
python scripts/render.py flow.txt -f svg          # -> flow.svg
python scripts/render.py flow.txt -f both -o docs/flow
python scripts/render.py a.txt b.txt c.txt -d out # one browser launch
echo "title Hi" | python scripts/render.py - -o hi
```

| Flag | Meaning |
|---|---|
| `-f, --format` | `png` (default), `svg`, or `both` |
| `-o, --out` | output path **without** extension; single source only |
| `-d, --outdir` | output directory for batch mode |
| `--base-url` | point at a self-hosted / Docker on-prem instance |
| `--timeout` | milliseconds, default 45000 |
| `-q, --quiet` | suppress progress on stderr |

Batch mode reuses one browser for all files. Prefer it over looping the
script -- launching Chromium dominates the runtime.

## Gotchas (verified, not guessed)

**Aliases must quote the display name.** This is the big one:

```
participant Researcher as R     # WRONG: one participant named "Researcher as R"
participant "Researcher" as R   # RIGHT
```

The wrong form fails *silently*. The literal name becomes "Researcher as R",
and the first `R->...` message then auto-creates a second, empty participant.
You get a diagram with duplicate lifelines and no error. Same rule for
`actor`, `database`, `boundary`, `control`, `entity`.

**Undeclared participants are auto-created** in first-use order. That is
convenient for quick sketches, but declare participants explicitly whenever
column order matters -- otherwise a typo becomes a new lifeline.

**Message text after the colon is literal** and may contain spaces and
quotes. `A->B: GET /users?id=1` is fine.

**Indentation inside `alt`/`loop`/`opt` blocks is cosmetic.** Every block
still needs a closing `end`.

## Syntax

Common forms:

```
title My Title
participant "Name" as A
actor "User" as U
database "DB" as D

U->A: sync request          A-->U: sync reply (dashed)
A->>B: async                A<<--B: async reply
A-xB: failure               A->A: self-call
[->A: from outside          A->]: to outside

activate A / deactivate A / autoactivation on
autonumber / autonumber 10 / autonumber off

alt cond ... else other ... end
opt cond ... end
loop cond ... end
par ... else ... end
group label ... end

note over A: text           note over A,B: text
note left of A: text        box over A: text
==divider==                 space 2
```

Full reference -- fragment types, participant groups, styling, named styles,
text markup, icons, links: **`references/syntax.md`**.

## Choosing a format

- **PNG** for chat, issues, quick review. Read it back to verify.
- **SVG** for docs and repos -- scalable, diffable, smaller for large diagrams.
- **both** when committing to a repo that also renders in a browser.

## Self-hosted

If the user runs the Docker on-prem build, pass `--base-url http://host:port`.
The JS API is identical; only the origin changes.

## Troubleshooting

| Symptom | Cause |
|---|---|
| `SEQ.api ... not available` | Page loaded but bundle blocked -- check network/proxy. TLS-inspecting antivirus can break this. |
| `render timed out` | Very large diagram; raise `--timeout`. |
| Duplicate/empty lifelines | Unquoted alias -- see Gotchas. |
| Blank or tiny output | Source was empty or only comments. |
