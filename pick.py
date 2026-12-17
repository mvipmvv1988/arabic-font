#!/usr/bin/env python
"""Pick an Arabic webfont and print ready-to-paste CSS.

    python pick.py                      use-case table and safe picks
    python pick.py --use ui             candidates for one use case
    python pick.py --kind naskh         every font in one script family
    python pick.py "Reem Kufi"          one font: real weights, CSS, Latin pair
    python pick.py Cairo --with Inter   a bilingual font stack
    python pick.py --self               free Arabic faces Google Fonts doesn't host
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
# Faces Google Fonts does not host, so there is no <link> — you ship the file.
# They carry a licence that is not OFL, so the licence is part of the answer.
SELF = DATA.get("selfhosted", [])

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
    for f in DATA["fonts"] + SELF:
        if f["f"].lower() == low:
            return f
    hits = [f for f in DATA["fonts"] + SELF if low in f["f"].lower()]
    if len(hits) == 1:
        return hits[0]
    if hits:
        print(f"'{name}' matches several: " + ", ".join(h["f"] for h in hits))
    else:
        print(f"'{name}' is not a Google Font with Arabic coverage.")
        print("Run with --kind or --use to see what is, or --self for the free")
        print("calligraphic faces Google doesn't host. If the design really needs")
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

# The axes these calligraphic faces ship instead of a weight axis.
AXES = {
    "MSHQ": "mashq: stretches the letters themselves — classical emphasis",
    "SPAC": "letter spacing, built into the font so the joins survive it",
    "jstf": "justification: the font stretches words to fill a line",
    "ASCD": "ascender height, for stacking ornamented lines",
    "wght": "weight, the ordinary one",
    "wdth": "width, from condensed to expanded",
}

# What each licence actually asks of you, in one paragraph.
LICENCES = {
    "AGPL-3.0": (
        "AGPL-3.0 is a copyleft licence, not the OFL. Using the font on a page or\n"
        "in a design is fine, but keep the licence file with it and credit the\n"
        "source. If you modify the font, your modified font must stay AGPL too.\n"
        "When a client needs a permissive licence, pick an OFL family from the\n"
        "Google Fonts index instead."),
    "OFL-1.1": (
        "OFL-1.1, the same licence almost every Google font uses: free for\n"
        "commercial work, keep the licence file with the font, and don't sell the\n"
        "font on its own."),
    "CC-BY-4.0": (
        "CC BY 4.0: free for commercial work as long as you credit the author.\n"
        "Put the credit where your project keeps its attributions, and keep the\n"
        "licence file with the font."),
}


def show_self(f):
    """A face you host yourself: the @font-face, the axes, and the licence."""
    ws = f["w"]
    print(f"\n{f['f']}")
    print("-" * len(f["f"]))
    print(f"script family : {f['k']}")
    print(f"licence       : {f['lic']}")
    print(f"source        : github.com/{f['repo']}, release {f['ver']}")
    print(f"file to ship  : {f['file']}")
    print(f"what it is    : {f['d']}")
    print(f"use it for    : {f['u']}")
    print(f"real weights  : {', '.join(str(w) for w in ws)}"
          + ("   (one weight — there is no bold cut)" if ws == [400] else ""))
    print(f"covers Latin  : {'yes' if f.get('b') else 'no'}")
    if f.get("ax"):
        print("\nvariable axes:")
        for tag, (lo, hi) in f["ax"].items():
            print(f"  {tag:5} {lo} .. {hi}   {AXES.get(tag, '')}")
        if "MSHQ" in f["ax"]:
            print("  ^ with no weight axis, mashq is how this face emphasises.")
    if f.get("n"):
        print(f"\nnote: {f['n']}")

    fmt = "opentype" if f["file"].endswith(".otf") else "truetype"
    rng = f"{min(ws)} {max(ws)}" if len(ws) > 1 else str(ws[0])
    print(f"""
/* Google Fonts does not serve this family, so download the release above,
   put the file beside your CSS, and declare it yourself. */
@font-face {{
  font-family: "{f['f']}";
  src: url("/fonts/{f['file']}") format("{fmt}");
  font-weight: {rng};
  font-display: swap;
}}

{f'font-family: "Amiri", "{f["f"]}", serif;   /* a symbol font goes LAST */'
 if f["k"] == "symbols" else f'font-family: "{f["f"]}", sans-serif;'}
line-height: 1.7;
letter-spacing: 0;   /* never track Arabic — it breaks the joins */""")
    if "MSHQ" in f.get("ax", {}):
        lo, hi = f["ax"]["MSHQ"]
        print(f'font-variation-settings: "MSHQ" {hi // 5};'
              f"   /* mashq: {lo} is unstretched, {hi} draws a long kashida.")
        print("                                        Half the range is already a")
        print("                                        banner — raise it slowly. */")
    if not f.get("b") and f["k"] != "symbols":
        print(f"""
{f['f']} has no Latin glyphs. For bilingual text put a Latin family first:
font-family: "Inter", "{f['f']}", sans-serif;""")
    print("\n" + LICENCES.get(f["lic"], f"Licence: {f['lic']}. Read it before shipping."))
    print("\ncheck it renders: "
          + ("ﷺ ﷻ ﷽ ﷴ" if f["k"] == "symbols" else SAMPLE))


def show_font(f, latin=None):
    if f.get("lic"):
        return show_self(f)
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
    print(f"  python pick.py --self            {len(SELF)} calligraphic faces you host yourself")


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("font", nargs="?")
    ap.add_argument("--with", dest="latin", help="Latin family to pair with")
    ap.add_argument("--use", choices=sorted(USES))
    ap.add_argument("--kind", choices=sorted({f["k"] for f in ARABIC}))
    ap.add_argument("--self", dest="selfhosted", action="store_true")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()

    if a.help:
        print(__doc__)
    elif a.selfhosted:
        print("\nFree Arabic faces Google Fonts does not host")
        print("-" * 44)
        print("You download the file and ship it yourself. Check the licence column:")
        print("these are not all OFL. Name one to get its CSS and its obligation.\n")
        for f in SELF:
            print(f"  {f['k']:8} {f['f']:18} {f['lic']:10} {f['d']}")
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
    assert len(SELF) == 7, len(SELF)
    raqq = find("Raqq")
    assert raqq["lic"] == "AGPL-3.0" and "MSHQ" in raqq["ax"]
    assert "lic" not in find("Cairo")       # a Google family never claims a licence
    firjar = find("Firjar")                 # not every self-hosted face is AGPL,
    assert firjar["lic"] == "OFL-1.1"       # one weight, or Arabic-only
    assert firjar["w"] == [100, 200, 300, 400, 500, 600, 700, 800] and firjar["b"] == 1
    assert all(f["lic"] in LICENCES for f in SELF), "a licence with no stated obligation"
    print("ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        main()
