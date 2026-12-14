#!/usr/bin/env python3
"""Redraw KiCad IDs (uuid / tstamp) that contain a run of five or more digits.

KiCad fills boards and schematics with random IDs. A long digit run in one can happen to look like a
private number (a postcode, a phone number) and trip the repository's private-terms check on main, as
it did on 0.10.46. Every occurrence of such an ID is replaced with one derived from it (uuid5 with a
counter), so references stay consistent and a rebuild gives the same result.

    python3 tools/fix_ids.py board.kicad_pcb board.kicad_sch ...
"""
import re
import sys
import uuid
from pathlib import Path

ID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")
DIGITS = re.compile(r"\d{5}")
NS = uuid.UUID("2b0f3c4e-8a7d-4e1b-b6a2-c9d8e7f6a5b4")


def clean(old: str) -> str:
    n = 0
    new = old
    while DIGITS.search(new):
        n += 1
        new = str(uuid.uuid5(NS, f"{old}#{n}"))
    return new


def fix(path: Path) -> int:
    text = path.read_text()
    bad = {m for m in ID.findall(text) if DIGITS.search(m)}
    for old in bad:
        text = text.replace(old, clean(old))
    if bad:
        path.write_text(text)
    return len(bad)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(f"{arg}: {fix(Path(arg))} ID(s) redrawn")
