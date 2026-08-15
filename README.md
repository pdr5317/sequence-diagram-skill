# sequence-diagram

A [Claude Code](https://claude.com/claude-code) skill that renders UML sequence
diagrams to **PNG** or **SVG** from a compact text DSL.

Ask Claude for a diagram in plain language — "draw a sequence diagram of the
OAuth flow" — and it writes the source, renders it, and checks the result.

## Why not just call an API?

[sequencediagram.org](https://sequencediagram.org) has **no REST API**. All
parsing and drawing happens client side. The only programmatic surface is a
JavaScript API on the loaded page:

```js
SEQ.api.generatePngDataUrl(source, callback)
SEQ.api.generateSvgDataUrl(source, callback)
```

This skill drives that API in headless Chromium via Playwright. Two consequences
worth knowing:

- **No account, no API key, no rate limit.**
- **Your diagram source is never uploaded.** Rendering happens in the local
  browser context; only the static page assets are fetched.

## Install

### As a plugin (recommended)

```
/plugin marketplace add pdr5317/sequence-diagram-skill
/plugin install sequence-diagram@sequence-diagram-skill
```

### Manually

Copy the skill into your skills directory:

```bash
# all projects
cp -r skills/sequence-diagram ~/.claude/skills/

# or a single project
cp -r skills/sequence-diagram .claude/skills/
```

### Prerequisites

```bash
pip install playwright
playwright install chromium
```

Chromium is a ~115 MB one-time download.

## Usage

Claude invokes this automatically when you ask for a sequence diagram. To run
the renderer directly:

```bash
python skills/sequence-diagram/scripts/render.py flow.txt              # -> flow.png
python skills/sequence-diagram/scripts/render.py flow.txt -f svg       # -> flow.svg
python skills/sequence-diagram/scripts/render.py flow.txt -f both -o docs/flow
python skills/sequence-diagram/scripts/render.py a.txt b.txt -d out    # batch
echo "title Hi" | python skills/sequence-diagram/scripts/render.py - -o hi
```

| Flag | Meaning |
|---|---|
| `-f, --format` | `png` (default), `svg`, or `both` |
| `-o, --out` | output path **without** extension; single source only |
| `-d, --outdir` | output directory for batch mode |
| `--base-url` | self-hosted / Docker on-prem instance |
| `--timeout` | milliseconds, default 45000 |
| `-q, --quiet` | suppress progress output |

Batch mode renders every file from a single browser launch — four diagrams in
under two seconds. Prefer it over looping the script; starting Chromium
dominates the runtime.

## Example

```
title Auth Flow
participant "Client" as C
participant "Auth Server" as A
database "User DB" as D
autonumber

C->A: POST /login
activate A
A->D: lookup user
D-->A: user record
alt valid credentials
  A-->C: 200 + token
else invalid
  A-->C: 401
end
deactivate A
```

## Gotcha: quote your aliases

```
participant Researcher as R     # WRONG — fails silently
participant "Researcher" as R   # RIGHT
```

The unquoted form does not error. The participant is named the literal string
`Researcher as R`, and the first `R->...` message then auto-creates a *second*,
empty lifeline. You get a diagram with duplicate columns and no warning. The
same applies to `actor`, `database`, `boundary`, `control`, and `entity`.

This is why the skill instructs Claude to read the rendered PNG back before
presenting it.

## Syntax

`skills/sequence-diagram/references/syntax.md` carries the full DSL: message
arrow types, activation, fragments (`alt`/`opt`/`loop`/`par`/`ref`), notes and
boxes, participant groups, create/destroy, dividers and spacing, named styles,
text markup, icons, and links.

Upstream documentation: <https://sequencediagram.org/instructions.html>

## Troubleshooting

| Symptom | Cause |
|---|---|
| `playwright is not installed` | Run the prerequisites above. |
| `SEQ.api ... not available` | Page loaded but the JS bundle was blocked. Check proxy settings. TLS-inspecting antivirus (Avast, Kaspersky, ESET) is a common cause. |
| `render timed out` | Very large diagram — raise `--timeout`. |
| Duplicate or empty lifelines | Unquoted alias. See above. |
| Blank output | Source was empty or contained only comments. |

## Self-hosted

If you run the Docker on-prem build of sequencediagram.org, point the renderer
at it:

```bash
python render.py flow.txt --base-url http://localhost:8080
```

The JavaScript API is identical; only the origin changes.

## Credits

Diagram rendering by [sequencediagram.org](https://sequencediagram.org).
This project is an unaffiliated client wrapper around its public JS API.

## License

MIT — see [LICENSE](LICENSE).
