# Arabic Google Fonts

Every Arabic-capable family on Google Fonts, described and sorted, in one JSON file and one browsable page.

Google Fonts has no filter that answers "which of these actually have Arabic glyphs, what weights does each
ship, and what is this one good for?" — so this is that list, built by hand.

- **130 families** — all **58** Google families with Arabic coverage, plus 72 Latin families worth pairing with them.
- **7 faces Google doesn't host** — manuscript and geometric Kufic with a mashq axis instead of a bold, a modern Kufic variable family, a pixel face, and the Islamic honorific ligatures. Self-hosted; AGPL-3.0, OFL-1.1 or CC BY 4.0, stated per font.
- Every weight and italic per family, so `@import` lines are correct the first time.
- A `kind` for each Arabic family: `naskh`, `kufi`, `ruqaa`, `nastaliq`, `sans`, `display`, `mono`, `fun`.
- **12 Arabic + Latin pairs** that actually work together.
- A short note per family on what it is and where it fits (in Levantine Arabic).

## Use it

**As a Claude skill** — this repository is also an installable skill (`SKILL.md`). Clone it into your
skills folder and your agent stops guessing at Arabic typography:

```
git clone https://github.com/mvipmvv1988/arabic-google-fonts ~/.claude/skills/arabic-fonts
```

It then knows which families contain Arabic at all, which weights really exist, how to build a
bilingual font stack so each script gets the right face, and the RTL rules that differ from Latin
(no `letter-spacing` on Arabic, no italics, more line-height). Works in any agent that reads
`SKILL.md`.

**The picker** — `pick.py`, no dependencies:

```
python pick.py                      # use-case table and safe picks
python pick.py --use ui             # candidates for one use case
python pick.py --kind naskh         # a whole script family
python pick.py "Reem Kufi"          # one font: real weights and ready CSS
python pick.py Cairo --with Inter   # a bilingual font stack, built correctly
python pick.py --self               # the four you host yourself
```

**The page** — open `index.html`. Live samples in every family, filter by script and kind, search,
and a copy button that gives you the exact `@import` with that family's real weights.

**The data** — `fonts.json`:

```json
{
  "fonts": [
    { "f": "Cairo", "s": "ar", "k": "sans", "w": [200,300,400,500,600,700,800,900,1000], "b": 1,
      "d": "…", "u": "…" }
  ],
  "pairs": [
    { "ar": "IBM Plex Sans Arabic", "en": "IBM Plex Mono", "d": "…", "u": "…" }
  ]
}
```

| key | meaning |
|---|---|
| `f` | family name, exactly as on Google Fonts |
| `s` | `ar` (has Arabic) or `en` (Latin only) |
| `k` | kind — `naskh`, `kufi`, `ruqaa`, `nastaliq`, `sans`, `serif`, `display`, `mono`, `fun`, `handwriting` |
| `w` | every weight the family ships |
| `i` | `true` if it has italics, or the list of italic weights |
| `b` | `1` if an Arabic family also covers Latin |
| `d` | what the font is |
| `u` | what it is good for |

Rebuild the page after editing the data:

```
python build.py
```

No dependencies, no build step beyond that.

## Licence

The code and the data in this repository: MIT (see `LICENSE`).

The fonts themselves are not here. They belong to their authors and each has its own licence
(most are SIL OFL). This repository only describes them.

Contributions welcome — a missing family, a wrong weight list, a better description.
