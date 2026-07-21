---
name: tw-attest-letter
description: Generate a Taiwan legal attest letter (台灣郵局存證信函) as PDF from a single JSON file. Use when the user wants to draft, produce, fill in, or regenerate a 存證信函 / attest letter / 存證信 — collecting senders, receivers, cc, and the article body, then rendering onto the official Post Office template. Triggers on 存證信函, 存證信, attest letter, 郵局存證, or requests to make/adjust such a letter.
---

# 台灣郵局存證信函產生器 (JSON 驅動)

This project overlays text onto the official Taiwan Post Office 存證信函 template
and outputs a PDF. The clean way to drive it — especially for iteration — is a
single JSON file that is the **one source of truth**: edit the JSON, re-run,
get an updated PDF.

## Workflow

1. Draft a letter JSON following `res/schema.json` (a filled sample is in
   `res/example.json`). Save it, e.g. `letter.json`.
2. Generate the PDF:
   ```bash
   uv run tw-lal-generator.py --json letter.json
   ```
   `uv` resolves the deps (reportlab, pypdf) automatically from the script's
   inline metadata — no venv or `PYTHONPATH` setup needed.
3. Review the PDF. To adjust anything (wording, a name, an address), **edit the
   same JSON and re-run step 2**. Do not hand-assemble CLI flags.

## JSON shape

```json
{
  "senders":   [ { "name": "王 大明", "address": "台北市..." } ],
  "receivers": [ { "name": "陳 小華", "address": "新北市..." } ],
  "cc":        [],
  "article":   "第一行...\n第二行...",
  "output":    "output.pdf"
}
```

- `senders` / `receivers` / `cc` are **arrays** — one object per person. `cc` may
  be `[]`.
- `article` is the **only required** field. `output` defaults to `output.pdf`.

## Rules that keep the output correct

- **Name spacing** — put a half-width space between characters of a name
  (`"王 大明"`). The spaces spread the characters across the pre-printed name
  slot on the form. A name with no spaces (`"王大明"`) is drawn tight.
- **Article line length** — each line holds **20 full-width (Chinese)
  characters**; longer lines auto-wrap. Prefer inserting your own `\n` at
  sensible break points so the letter reads well rather than relying on wrapping.
- **Indentation is honored** — leading spaces at the start of a line appear in
  the letter, so you can indent paragraphs (customary: 內文首行空兩格).
- **Page layout is automatic** — 10 lines per page; the tool adds pages as
  needed. When any party has more than one entry, an extra "info box" page
  listing all parties is appended automatically.
- `output` in the JSON wins over any `--outputFileName` flag — the JSON is the
  source of truth.

## Content guidance

存證信函 is a formal legal notice. Typical structure: state the parties'
relationship / the underlying fact, state the demand and a deadline (常見
「文到○日內」), and a closing (常見「以免訟累，特此函達」). Keep it factual and
unambiguous. When the user's facts are incomplete (dates, amounts, addresses),
ask before inventing them — this is a legal document.

## Legacy CLI (still supported)

The per-flag interface remains for backward compatibility, but is error-prone
for an assistant to assemble; prefer `--json`:

```bash
uv run tw-lal-generator.py article.txt \
    --senderName 王 大明 --senderAddr "台北市..." \
    --receiverName 陳 小華 --receiverAddr "新北市..."
```
