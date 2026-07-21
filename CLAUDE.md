# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

台灣郵局存證信函產生器 — a tool that generates Taiwan's official legal attest letter (存證信函) as a PDF. It overlays user text onto the Post Office's official blank letter template, respecting the fixed grid layout of the official form.

## Running

Use **`uv`** with Python 3.14. Dependencies (`reportlab>=4`, `pypdf>=4`) are declared as [PEP 723](https://peps.python.org/pep-0723/) inline metadata at the top of both entrypoint scripts, so `uv run` resolves them automatically — no `PYTHONPATH`, venv, or install step.

Preferred input is a **single JSON file** (see `res/schema.json`, `res/example.json`), which is the one source of truth — edit and re-run to regenerate:
```bash
uv run tw-lal-generator.py --json letter.json
```

Legacy per-flag CLI (still supported):
```bash
uv run tw-lal-generator.py article.txt \
    --senderName 王 小明 --senderAddr "台北市..." \
    --receiverName 陳 大文 --receiverAddr "新北市..."
```
- `--senderName`/`--receiverName`/`--ccName` take `nargs='+'` and `action='append'`: each occurrence is one recipient, and the multiple tokens are the parts of that one name (joined with spaces when drawn). Repeat the flag for multiple recipients.
- `--senderAddr`/`--receiverAddr`/`--ccAddr` are `action='append'`: one occurrence per recipient, positionally paired with the corresponding name.

GUI (Tkinter): `uv run tw-lal-generator-gui.py`

Tests (pytest, scoped to `tests/` via `pytest.ini`):
```bash
uv run --with pytest --with "reportlab>=4" --with "pypdf>=4" pytest
```

Dependencies come from PyPI via `uv` (PEP 723 metadata); there is no vendored copy and no `PYTHONPATH` setup. (The old vendored `dep/` and `set_pythonpath_*` scripts were removed — reportlab 3.3.0 could not run on Python ≥3.12 anyway.)

An AI-facing Claude Code skill lives at `.claude/skills/tw-attest-letter/`.

## Architecture

The core idea is a **two-layer PDF composition**: a transparent "content" layer of text is drawn at absolute coordinates, then merged on top of the official blank letter template page-by-page. All coordinates are expressed in PDF points relative to the official form's grid.

Flow (`lal_modules/core.py`):
1. `generate_text_and_letter(...)` produces two temp PDFs:
   - `content.pdf` — text drawn via `PDFPainter` at hard-coded grid coordinates.
   - `blank_letter.pdf` — the right number of blank official-template pages, assembled by `PDFPagePick`.
2. `merge_text_and_letter(output)` uses `PDFPageMerge` to stamp each content page onto the matching blank-letter page → final output PDF.
3. `clean_temp_files()` deletes the two temp files.

Both the CLI (`tw-lal-generator.py`) and GUI (`lal_modules/gui.py`) call this same 3-step sequence. In JSON mode the CLI delegates parsing to `lal_modules/jsoninput.py`, which turns the JSON into the same keyword params `core.generate_text_and_letter` expects (`load_from_json` does I/O; `build_params` is the pure, unit-tested core; `parties_to_lists` splits each `"name"` on spaces into the list-of-parts representation).

### Layout logic

`_parse_main_article` walks the article character-by-character, advancing an (x, y) cursor across the official form's grid. It wraps after `CONTENT_MAX_CHARACTER_PER_LINE` (20) characters and, on `\n`, starts a new line. When a page fills (`CONTENT_MAX_LINE_PER_PAGE`, 10 lines), it ends the page and picks another blank template page. Chinese text is one character per grid cell — no word-level wrapping.

**One-page vs. multi-page name/address handling** is a key branch in `generate_text_and_letter`:
- If every sender/receiver/cc has ≤1 name and ≤1 address (`_is_only_one_name_or_address`), names/addresses are written directly into their pre-printed slots on page 1 (`_fill_name_address_on_1st_page`, using `NAME_COORDINATE`/`ADDR_COORDINATE`).
- Otherwise, an extra appended "info box" page is drawn (`_draw_info_box`) listing all parties in a manually-drawn table, plus a blank page is inserted to receive it.

### Template method pattern

`core.fill_name_address(namelist, addresslist, do_when_empty, do_when_nonempty, **kwargs)` is a shared skeleton that iterates parties and dispatches to caller-supplied action callbacks. It is reused for three different outputs:
- `core._draw_info_box` — draw parties into the PDF info box.
- `gui.__show_info` — render the party list in the Tk info panel.
- `gui.__do_save` — serialize parties back into the saved `.txt` file.

When adding a new rendering of the party list, supply new empty/nonempty callbacks rather than duplicating the iteration.

### Modules

- `lal_modules/constants.py` — all layout constants and `VERSION`. Coordinates are `<inches> * _PDF_INCH` (72pt/inch). **This is the file to touch when tuning where text lands on the form.** Update `VERSION` here on release.
- `lal_modules/pdfpainter.py` — `PDFPainter`, a thin wrapper over reportlab `canvas` (draw string/line/rect, set TTF font, page breaks). Content-layer drawing.
- `lal_modules/pdfpage.py` — `PDFPagePick` (assemble/blank pages from a source) and `PDFPageMerge` (overlay two PDFs) over the modern `pypdf` API (`PdfReader`/`PdfWriter`, `.pages`, `add_page`, `merge_page`).
- `lal_modules/jsoninput.py` — JSON → params loader (`load_from_json` / `build_params` / `parties_to_lists`).
- `res/tw_lal.pdf` — the official blank letter template. `res/TW-Kai-98_1.ttf` — the embedded Traditional Chinese font (楷體). Both paths are referenced from `constants.py`.

## Notes

- Input article files must be UTF-8. `read_main_article` strips a leading BOM to tolerate Windows Notepad.
- Temp files `content.pdf` / `blank_letter.pdf` are written to the current working directory during generation, then removed by `clean_temp_files()`.
- In JSON mode, the JSON's `output` field takes precedence over `--outputFileName` (JSON is the source of truth).
- All layout paths (`res/tw_lal.pdf`, temp files) are relative to the current working directory, so run from the repo root.
