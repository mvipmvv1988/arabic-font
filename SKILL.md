---
name: arabic-fonts
description: Choose and wire up the right Arabic webfont, and get Arabic typography right in CSS. Use this skill whenever a design, page, app, slide, poster, subtitle, chart or video will show Arabic (or Persian/Farsi, Urdu, Kurdish, Pashto) text — even when the user never says "font". Also use it when Arabic text renders in the wrong face, falls back to a system font, looks cramped or blurry, when picking a font to pair with a Latin one for a bilingual layout, or when deciding between naskh, kufi, ruqaa, nastaliq and sans for Arabic. Most Google Fonts have no Arabic glyphs at all, so Arabic silently falls back and the design breaks; this skill carries the index of the 58 that actually do, with their real weights, plus seven self-hosted faces Google does not serve — calligraphic Kufic for Quranic and historical work, a modern Kufic variable family, a pixel face, and the Islamic honorific ligatures — and the RTL rules that differ from Latin.
license: MIT
---

# Arabic fonts

Arabic is not Latin with different letters. Three things go wrong by default, and
all three are silent — nothing errors, the page just looks wrong to anyone who
reads Arabic:

1. **The font has no Arabic in it.** Inter, Poppins, Roboto, Montserrat, Playfair
   and almost every popular Google Font ship Latin only. Set
   `font-family: Inter` on Arabic text and the browser quietly substitutes a
   system face — Tahoma on Windows, Geeza Pro on macOS. Your type choice is gone
   and you can't see it unless you read Arabic.
2. **The wrong style for the job.** Amiri is a beautiful Quranic naskh; in a
   dashboard it reads like setting a SaaS app in blackletter. Reem Kufi is a
   display kufi; in a paragraph it's exhausting.
3. **Latin CSS habits that damage Arabic.** `letter-spacing`, faux bold, faux
   italic and `text-transform: uppercase` range from meaningless to actively
   broken, because Arabic letters *connect*.

This skill fixes all three. Work through it in order: pick the style, pick the
font, wire it up, then apply the RTL rules.

## 1. Pick by what the text is for

Arabic has real script families, the way Latin has serif and sans. Choosing the
family first narrows 58 fonts to about five, and it's the choice a reader
notices.

| The text is… | Script family | Safe picks |
|---|---|---|
| UI, dashboards, apps, body text on a site | `sans` | **IBM Plex Sans Arabic**, Tajawal, Almarai, Noto Sans Arabic |
| Long-form reading, books, articles, print | `naskh` | **Noto Naskh Arabic**, Markazi Text, Scheherazade New |
| Quran, hadith, classical religious text | `naskh` | **Amiri Quran**, Scheherazade New, Alkalami |
| Headlines, posters, titles | `display` / `kufi` | **Changa**, El Messiri, Reem Kufi, Rakkas |
| Logos, wordmarks, branding | `kufi` / `ruqaa` | **Reem Kufi**, Aref Ruqaa, Lalezar, Qahiri |
| Kids, games, playful, informal | `fun` | **Baloo Bhaijaan 2**, Marhey, Lemonada, Playpen Sans Arabic |
| Code, terminals, tabular figures | `mono` | **Cascadia Code** (pair the UI with IBM Plex Sans Arabic) |
| Persian / Farsi interface | `sans` | **Vazirmatn**, Estedad, Parastoo |
| Urdu, and calligraphic Persian | `nastaliq` | **Noto Nastaliq Urdu**, Gulzar |

If you take one line from this skill: **IBM Plex Sans Arabic** for interfaces,
**Noto Naskh Arabic** for long reading, **Reem Kufi** for headlines. Those three
cover most real work and none of them will embarrass you.

A few judgement calls worth knowing:

- **Cairo** is the Inter of Arabic — competent, everywhere, and therefore
  invisible as a choice. Fine as a default, weak as a brand.
- **Amiri vs Amiri Quran**: Amiri Quran adds the full vowel-mark and recitation
  apparatus. Use it for scripture, Amiri for literary text.
- **Noto Nastaliq Urdu** needs vertical room — nastaliq cascades diagonally, so
  it will collide with the line above at normal line-heights.
- **Vazirmatn, Estedad and Parastoo** are drawn for Persian. Persian uses a few
  letters Arabic doesn't (پ چ ژ گ) and prefers slightly different shapes for ک
  and ی. They render Arabic fine, but pick an Arabic-first font for Arabic.
- The `Ink` and `Hollow` variants (Reem Kufi Ink, Blaka Ink, Aref Ruqaa Ink) are
  colour/decorative cuts for display sizes only.

## 2. Get the exact font details

Don't guess weights. A font with no 300 will be faked by the browser, and faked
weights smear the joins between Arabic letters.

```bash
python pick.py                      # the use-case table and the safe picks
python pick.py --use ui             # candidates for one use case
python pick.py --kind naskh         # everything in one script family
python pick.py "Reem Kufi"          # one font: real weights, ready CSS, its Latin pair
python pick.py Cairo --with Inter   # a bilingual font stack, built correctly
```

`fonts.json` next to this file is the index: every Google Font family that has
Arabic coverage, with `f` family name, `s` script (`ar` means it has Arabic),
`k` script family, `w` the weights that genuinely exist, `b: 1` when the Arabic
font also covers Latin, and `i` for real italics. Read it directly if you need
to filter in a way the script doesn't cover.

## 3. Wire it up

Load only the weights you use — each one is a real download, and Arabic fonts
are large because of all the contextual letter shapes.

```html
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet"
      href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600&display=swap">
```

### Bilingual: Latin font first, Arabic font second

This is the part people get backwards. Font fallback in CSS is **per character**,
not per element. So list the Latin face first and the Arabic face after it, and
each script gets the right font automatically from one declaration:

```css
body {
  font-family: "Inter", "IBM Plex Sans Arabic", sans-serif;
}
```

Latin characters find their glyphs in Inter. Arabic characters don't exist in
Inter, so they fall through to IBM Plex Sans Arabic. Reverse the order and the
Arabic font — which usually ships Latin too (`b: 1` in the index) — swallows your
Latin text as well.

If you *want* one face for both scripts, that's what `b: 1` fonts are for: set
`font-family: "IBM Plex Sans Arabic", sans-serif` alone and both scripts match.

One consequence worth knowing, because it surprises people: the space character
exists in *both* fonts, so it comes from the first one. In a
`"Inter", "Reem Kufi"` stack the Arabic letters are Reem Kufi but the word
spaces are Inter's, which measurably changes the rhythm of an Arabic line (a
two-word phrase at 40px came out 3% wider than the same phrase set in Reem Kufi
alone). For a page that is mostly Arabic with occasional Latin, it reads better
to put the Arabic font first and accept its Latin, or to scope the stacks:
`:lang(ar) { font-family: "Reem Kufi", serif }`.

`pick.py <arabic> --with <latin>` prints the stack and the matching `<link>`.
The `pairs` list in `fonts.json` holds twelve Arabic+Latin combinations that are
already matched on x-height and weight, if you want a shortcut.

## 4. The CSS rules that differ from Latin

These are the ones that make Arabic look professionally set rather than merely
present.

- **Never `letter-spacing` on Arabic.** Arabic letters join into words. Adding
  tracking pulls the joins apart and produces broken-looking text. If a design
  system applies tracking globally, override it: `[lang="ar"] { letter-spacing: 0 }`.
- **Give it more line-height.** Arabic has deep descenders and dots stacked above
  and below. Use about `1.7` for body copy where Latin would take `1.5`, and
  `1.4`–`1.5` for headlines. Nastaliq needs `2` or more.
- **Bump the size slightly.** At the same `font-size`, Arabic usually reads
  smaller than Latin because its letterforms sit lower. One or two pixels up on
  mixed pages closes the gap.
- **Only use weights that exist.** Check the `w` list. Synthetic bold on Arabic
  thickens the connecting strokes unevenly and looks like a rendering bug.
- **There is no italic in Arabic.** `font-style: italic` produces a mechanical
  slant that no Arabic reader expects. For emphasis use a heavier weight, or
  colour.
- **`text-transform: uppercase` does nothing** — Arabic has no letter case. On a
  bilingual label it silently uppercases only the Latin half, which looks like a
  mistake. Drop it.
- **Set direction on the element, not globally**, when the page is mixed:
  `<p lang="ar" dir="rtl">`. Use `text-align: start` and the logical properties
  (`margin-inline-start`, `padding-inline-end`, `border-inline-start`) so the
  layout mirrors itself instead of needing a second stylesheet.
- **Digits are a character choice, not a font setting.** `0123` renders Western,
  `٠١٢٣` renders Arabic-Indic, in the same font. Decide which your audience reads
  — Gulf and Egyptian audiences often expect `٠١٢٣`, Levantine and Maghrebi
  readers usually read `0123` — and type those characters. Keep `font-variant-
  numeric: tabular-nums` for columns of figures.
- **Vowel marks (tashkeel) need headroom.** If the text carries diacritics,
  prefer a naskh face built for them (Scheherazade New, Amiri Quran) and don't
  tighten the leading.

## 5. Check it, don't assume it

Arabic failures are invisible to anyone who can't read the script, so verify
rather than trusting that the stylesheet loaded:

1. Render the page and look at the Arabic. In a browser, check the
   **Computed → Rendered Fonts** panel on an Arabic element — it names the face
   actually used. If it says Tahoma, Segoe UI, Geeza Pro or Arial, your font
   never applied and something is silently substituting.
2. Confirm the `<link>` returns CSS containing `@font-face` with an
   `arabic` unicode-range subset.
3. Set a short Arabic pangram and look for broken joins or clipped marks:
   `صِفْ خَلْقَ خَوْدٍ كَمِثْلِ الشَّمْسِ إِذ بَزَغَتْ`
4. If the layout is bilingual, check that a line of Latin inside Arabic (a brand
   name, a URL) doesn't flip the punctuation to the wrong end. That's a `dir`
   problem, not a font problem — wrap it in `<bdi>`.

## 6. When Google Fonts isn't enough: the faces you host yourself

Google Fonts has no real calligraphic Kufic, no pixel Arabic and no Islamic
honorifics. For a Qur'anic page, a museum title, a game, or anything that should
look written rather than typeset, the index carries seven faces that Google does
not serve. Run `python pick.py --self` to list them, or name one to get its CSS.

They work differently from everything above, in three ways that matter:

- **You ship the file.** There is no `<link>`. Download the release named in the
  entry, put the file next to your CSS and write the `@font-face` yourself — the
  picker prints it. Keep the licence file beside the font.
- **Check the licence per font; they are not all the same.** Four of the Kufic
  revivals (Raqq, Qashib, Astrolabe, Rana Kufi) are AGPL-3.0, a copyleft licence
  rather than the OFL: fine on a page or in a design, but keep the licence file,
  credit the source repository, and a font you modify stays AGPL. Firjar and
  Unixel are plain OFL-1.1. The honorifics font is CC BY 4.0, so it needs a
  credit. The picker prints the obligation with the font; when a client's legal
  team wants only permissive licences, stay in the Google Fonts index.
- **On the calligraphic four there is no bold. There is mashq.** They have one
  weight and a variable axis called `MSHQ`, which stretches the connecting
  strokes between letters — the kashida a calligrapher draws to emphasise a word
  or fill a line. Use `font-variation-settings: "MSHQ" <n>` for emphasis instead
  of `font-weight: 700`, which would only fake a bold and thicken the joins
  unevenly. Raise it slowly: half the range already reads as a banner, not as
  text. Some also carry `SPAC` (spacing that keeps the joins) and `jstf` (the
  font stretches words to justify a line) — real typographic controls, not
  decoration. Firjar is the exception on this shelf: it is an ordinary variable
  family with `wght` and `wdth`, so it takes a normal `font-weight`.

One of the seven is not a text font at all. **Arabic Honorifics** holds 63
glyphs and no ordinary letters: the ligatures ﷺ ﷻ ﷽ and the rest, which live in
the Arabic Presentation Forms-A block. Set it *after* your text font in the
stack and the browser takes only those characters from it. Set it as the page
font and you get nothing.

Two more things about this shelf, learned by rendering them rather than reading
about them:

- **Early manuscript Kufic has no dots.** Raqq revives a third-century-AH hand
  that genuinely wrote without them. That is the face working correctly, not a
  broken font — but it also means ordinary readers will struggle, so keep it for
  display.
- **Check the joins before you adopt any font from outside this index.** Some
  free Arabic faces are built for the Graphite engine, which browsers do not
  support; SIL's Awami Nastaliq is the common example. In a browser every letter
  stands alone and the word falls apart. It is excellent in print and in Blender,
  and unusable on a page — and nothing warns you. Set a word whose letters must
  all connect (`مكتبة`) and look at it.

## Files

| File | What it holds |
|---|---|
| `fonts.json` | the index: 130 families, the 58 with Arabic, their real weights, 12 Arabic+Latin pairs, and 7 self-hosted faces |
| `pick.py` | the picker — use cases, filters, ready-to-paste CSS and font stacks |
| `build.py`, `index.html` | an optional visual specimen page of the whole index |

The font files themselves are not in here. The 58 are served by Google Fonts,
each under its own licence — almost all SIL OFL, which permits commercial use.
The seven in section 6 you download from the repositories the index names,
under AGPL-3.0, OFL-1.1 or CC BY 4.0 — the picker says which, per font.
