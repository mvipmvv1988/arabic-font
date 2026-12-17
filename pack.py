#!/usr/bin/env python
"""Build the marketplace ZIP (SKILL.md + a self-contained pick.py).

Agensi runs each script alone from a temporary file, so a packaged script
cannot read fonts.json beside it. Here the index is inlined into pick.py; the
repo copy keeps reading the file, which index.html and build.py also use.

    python pack.py            ->  dist/arabic-fonts.zip
"""
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
LOADER = 'DATA = json.loads((Path(__file__).parent / "fonts.json").read_text(encoding="utf-8"))'

data = HERE.joinpath("fonts.json").read_text(encoding="utf-8")
json.loads(data)                                  # refuse to ship broken JSON
src = HERE.joinpath("pick.py").read_text(encoding="utf-8")
assert LOADER in src, "pick.py no longer loads fonts.json the expected way"
# a bare string literal keeps the data out of the logic a reviewer reads
packed = src.replace(LOADER, "DATA = json.loads(FONTS)  # inlined for Agensi\n") \
            .replace('"""\nimport argparse', '"""\nFONTS = r""" ' + data + ' """\nimport argparse')

# the packaged copy ships one script with the index inside it, not three files
TABLE = """| `fonts.json` | the index: 130 families, the 58 with Arabic, their real weights, 12 Arabic+Latin pairs, and 4 self-hosted calligraphic faces |
| `pick.py` | the picker — use cases, filters, ready-to-paste CSS and font stacks |
| `build.py`, `index.html` | an optional visual specimen page of the whole index |"""
skill = HERE.joinpath("SKILL.md").read_text(encoding="utf-8")
assert TABLE in skill, "the Files table in SKILL.md has changed"
skill = skill.replace(TABLE, "| `pick.py` | the picker, with the index of 130 families "
                             "inside it — use cases, filters, ready-to-paste CSS and font stacks |")
for old, new in [
    ("`fonts.json` next to this file is the index: every",
     "The `FONTS` block at the top of `pick.py` is the index: every"),
    ("Read it directly if you need\nto filter in a way the script doesn't cover.",
     "Read that block directly if you need\nto filter in a way the script doesn't cover."),
    ("The `pairs` list in `fonts.json` holds",
     "The `pairs` list in the index holds"),
]:
    assert old in skill, old[:40]
    skill = skill.replace(old, new)

out = HERE / "dist" / "arabic-fonts.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("arabic-fonts/SKILL.md", skill)
    z.writestr("arabic-fonts/pick.py", packed)
print(f"{out}  ({out.stat().st_size // 1024} KB)")
