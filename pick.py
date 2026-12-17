#!/usr/bin/env python
"""Pick an Arabic webfont and print ready-to-paste CSS.

    python pick.py                      use-case table and safe picks
    python pick.py --use ui             candidates for one use case
    python pick.py --kind naskh         every font in one script family
    python pick.py "Reem Kufi"          one font: real weights, CSS, Latin pair
    python pick.py Cairo --with Inter   a bilingual font stack
"""
import argparse
import io
import json
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = json.loads((Path(__file__).parent / "fonts.json").read_text(encoding="utf-8"))
ARABIC = [f for f in DATA["fonts"] if f["s"] == "ar"]
PAIRS = {p["ar"]: p["en"] for p in DATA["pairs"]}

# use case -> (what it is, script kinds, the picks worth defaulting to)
USES = {
    "ui":       ("UI, dashboards, apps, body text", ["sans"],
                 ["IBM Plex Sans Arabic", "Tajawal", "Almarai", "Noto Sans Arabic"]),
    "reading":  ("long-form reading, books, articles", ["naskh"],
                 ["Noto Naskh Arabic", "Markazi Text", "Scheherazade New"]),
    "quran":    ("Quran, hadith, classical religious text", ["naskh"],
                 ["Amiri Quran", "Scheherazade New", "Alkalami"]),
    "headline": ("headlines, posters, titles", ["display", "kufi"],
                 ["Changa", "El Messiri", "Reem Kufi", "Rakkas"]),
    "logo":     ("logos, wordmarks, branding", ["kufi", "ruqaa", "display"],
                 ["Reem Kufi", "Aref Ruqaa", "Lalezar", "Qahiri"]),
    "playful":  ("kids, games, informal", ["fun"],
                 ["Baloo Bhaijaan 2", "Marhey", "Lemonada", "Playpen Sans Arabic"]),
    "code":     ("code, terminals, tabular figures", ["mono"],
                 ["Cascadia Code", "Cascadia Mono"]),
    "persian":  ("Persian / Farsi interface", ["sans"],
                 ["Vazirmatn", "Estedad", "Parastoo"]),
    "urdu":     ("Urdu, calligraphic Persian", ["nastaliq"],
                 ["Noto Nastaliq Urdu", "Gulzar"]),
}

SAMPLE = "صِفْ خَلْقَ خَوْدٍ كَمِثْلِ الشَّمْسِ إِذ بَزَغَتْ"


def find(name):
    low = name.strip().lower()
    for f in DATA["fonts"]:
        if f["f"].lower() == low:
            return f
    hits = [f for f in DATA["fonts"] if low in f["f"].lower()]
    if len(hits) == 1:
        return hits[0]
    if hits:
        print(f"'{name}' matches several: " + ", ".join(h["f"] for h in hits))
    else:
        print(f"'{name}' is not a Google Font with Arabic coverage.")
        print("Run with --kind or --use to see what is. If the design really needs")
        print("this family, check it has Arabic glyphs before using it for Arabic.")
    return None


def link(families_weights):
    """families_weights: list of (family, [weights])"""
    parts = []
    for fam, ws in families_weights:
        q = fam.replace(" ", "+")
        parts.append(f"family={q}:wght@" + ";".join(str(w) for w in ws) if ws else f"family={q}")
    return ("https://fonts.googleapis.com/css2?" + "&".join(sorted(parts))
            + "&display=swap")


def common_weights(f):
    """The weights worth loading: a regular plus the bold the font really has.

    Asking Google Fonts for a weight a family doesn't ship gets you a synthetic
    one, and faked weight on Arabic thickens the joins between letters unevenly.
    """
    w = f["w"]
    regular = 400 if 400 in w else min(w, key=lambda x: abs(x - 400))
    bold = 700 if 700 in w else next((x for x in w if x >= 600), max(w))
    return sorted({regular, bold})


GENERIC = {"naskh": "serif", "ruqaa": "serif", "nastaliq": "serif",
           "mono": "monospace"}


def show_font(f, latin=None):
    print(f"\n{f['f']}")
    print("-" * len(f["f"]))
    print(f"script family : {f['k']}")
    print(f"real weights  : {', '.join(str(w) for w in f['w'])}")
    print(f"covers Latin  : {'yes' if f.get('b') else 'no'}"
          + ("   (so it can set both scripts on its own)" if f.get("b") else ""))
    if f.get("i"):
        print("italics       : yes (Latin only — Arabic has no italic)")
    if f["f"] in PAIRS:
        print(f"matched Latin : {PAIRS[f['f']]}")
    if f["k"] == "nastaliq":
        print("note          : nastaliq cascades diagonally — give it line-height 2+")

    ws = common_weights(f)
    if latin:
        lf = find(latin)
        if not lf:
            return
        lws = common_weights(lf)
        print("\n<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>")
        print(f'<link rel="stylesheet" href="{link([(lf["f"], lws), (f["f"], ws)])}">')
        print("\n/* Latin first, Arabic second: fallback is per character, so each")
        print("   script picks up the right face from this one declaration. */")
        print(f'font-family: "{lf["f"]}", "{f["f"]}", {GENERIC.get(f["k"], "sans-serif")};')
    else:
        print("\n<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>")
        print(f'<link rel="stylesheet" href="{link([(f["f"], ws)])}">')
        print(f'\nfont-family: "{f["f"]}", {GENERIC.get(f["k"], "sans-serif")};')
        if not f.get("b"):
            print(f'/* {f["f"]} has no Latin glyphs — put a Latin family before it')
            print('   if the text is bilingual: --with <latin family> */')

    print(f"\nline-height: {2.0 if f['k'] == 'nastaliq' else 1.7};  /* Arabic needs more than Latin */")
    print("letter-spacing: 0;   /* never track Arabic — it breaks the joins */")
    print(f"\ncheck it renders: {SAMPLE}")


def show_list(fonts, title):
    print(f"\n{title}  ({len(fonts)})")
    print("-" * (len(title) + 8))
    for f in sorted(fonts, key=lambda x: (x["k"], x["f"])):
        pair = f"  + {PAIRS[f['f']]}" if f["f"] in PAIRS else ""
        latin = "" if f.get("b") else "  [no Latin]"
        print(f"  {f['k']:9} {f['f']:24} {str(f['w'])}{latin}{pair}")


def overview():
    print("Arabic Google Fonts — 58 families that actually contain Arabic\n")
    print(f"{'use':10} {'what it is':42} picks")
    print("-" * 100)
    for key, (what, _kinds, picks) in USES.items():
        print(f"{key:10} {what:42} {', '.join(picks[:3])}")
    print("\nIf you remember one line: IBM Plex Sans Arabic for interfaces,")
    print("Noto Naskh Arabic for long reading, Reem Kufi for headlines.")
    print("\n  python pick.py --use ui          candidates for one use case")
    print("  python pick.py --kind naskh      a whole script family")
    print("  python pick.py \"Reem Kufi\"       one font, with ready CSS")


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("font", nargs="?")
    ap.add_argument("--with", dest="latin", help="Latin family to pair with")
    ap.add_argument("--use", choices=sorted(USES))
    ap.add_argument("--kind", choices=sorted({f["k"] for f in ARABIC}))
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()

    if a.help:
        print(__doc__)
    elif a.font:
        f = find(a.font)
        if f:
            show_font(f, a.latin)
    elif a.use:
        what, kinds, picks = USES[a.use]
        print(f"\n{a.use}: {what}")
        print(f"start with: {', '.join(picks)}")
        show_list([f for f in ARABIC if f["k"] in kinds], f"everything in {', '.join(kinds)}")
    elif a.kind:
        show_list([f for f in ARABIC if f["k"] == a.kind], a.kind)
    else:
        overview()


def _selftest():
    assert len(ARABIC) == 58, len(ARABIC)
    cairo = find("Cairo")
    assert cairo["k"] == "sans" and cairo.get("b") == 1
    assert common_weights(cairo) == [400, 700]
    # a family with neither 400 nor 700 still gets a real regular and a real bold
    assert common_weights({"w": [300, 500]}) == [300, 500]
    assert common_weights({"w": [400]}) == [400]
    url = link([("Reem Kufi", [400, 700])])
    assert url == ("https://fonts.googleapis.com/css2?family=Reem+Kufi:wght@400;700"
                   "&display=swap"), url
    assert find("Inter")["s"] == "en"       # Latin families are findable for --with
    assert find("Nonesuch Font") is None
    print("ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        main()
