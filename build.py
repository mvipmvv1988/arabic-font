"""Build index.html from fonts.json.

Run: python build.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "fonts.json").read_text(encoding="utf-8"))

KIND_AR = {
    "sans": "ساده", "naskh": "نسخ", "kufi": "كوفي", "ruqaa": "رقعة",
    "nastaliq": "نستعليق", "display": "عرايض", "fun": "مرحة", "mono": "متساوي",
    "serif": "مشرشف", "handwriting": "خط إيد",
}

families = [f["f"] for f in DATA["fonts"]]
# css2 takes many families per request; chunk so no URL gets absurd.
links = []
for i in range(0, len(families), 15):
    q = "&".join("family=" + f.replace(" ", "+") for f in families[i:i + 15])
    links.append(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{q}&display=swap">')

PAGE = """<!doctype html>
<html lang="ar">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Arabic Google Fonts</title>
__LINKS__
<style>
:root {
  --bg: #fbfaf8; --fg: #1a1917; --dim: #6c6963; --line: #1a19171a;
  --card: #ffffff; --accent: #0f6b5c;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #121311; --fg: #ececea; --dim: #96948e; --line: #ececea1f;
  --card: #1b1c1a; --accent: #4fd1b4; color-scheme: dark;
}}
:root[data-theme="dark"] {
  --bg: #121311; --fg: #ececea; --dim: #96948e; --line: #ececea1f;
  --card: #1b1c1a; --accent: #4fd1b4; color-scheme: dark;
}
* { box-sizing: border-box }
body {
  margin: 0; background: var(--bg); color: var(--fg); direction: rtl;
  font-family: "IBM Plex Sans Arabic", system-ui, sans-serif;
  padding-inline: max(16px, env(safe-area-inset-left, 0px)) max(16px, env(safe-area-inset-right, 0px));
  padding-block: 32px 64px;
}
main { max-width: 980px; margin: 0 auto }
h1 { font-size: clamp(28px, 5vw, 40px); margin: 0 0 8px; font-weight: 600; text-wrap: balance }
.sub { color: var(--dim); margin: 0 0 28px; line-height: 1.7 }
.sub a { color: var(--accent) }
.bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; position: sticky; top: 0;
       background: var(--bg); padding-block: 12px; z-index: 2 }
button.f { font: inherit; font-size: 14px; padding: 6px 14px; border-radius: 999px; cursor: pointer;
           border: 1px solid var(--line); background: transparent; color: var(--dim) }
button.f[aria-pressed="true"] { background: var(--fg); color: var(--bg); border-color: var(--fg) }
#search { font: inherit; font-size: 14px; padding: 7px 14px; border-radius: 999px; flex: 1; min-width: 160px;
          border: 1px solid var(--line); background: var(--card); color: var(--fg) }
.grid { display: grid; gap: 14px }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px }
.head { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; margin-bottom: 14px }
.name { font-family: ui-monospace, monospace; font-size: 13px; color: var(--dim); direction: ltr }
.tag { font-size: 12px; color: var(--accent); border: 1px solid var(--line); border-radius: 999px; padding: 2px 9px }
.sample { font-size: 30px; line-height: 1.6; margin: 0 0 10px; word-break: break-word }
.sample.en { direction: ltr; text-align: left }
.d { color: var(--dim); font-size: 14px; line-height: 1.7; margin: 0 0 4px }
.u { color: var(--dim); font-size: 13px; margin: 0 }
.w { font-family: ui-monospace, monospace; font-size: 12px; color: var(--dim); direction: ltr; margin-top: 8px }
.copy { font: inherit; font-size: 12px; margin-top: 10px; padding: 5px 12px; border-radius: 8px; cursor: pointer;
        border: 1px solid var(--line); background: transparent; color: var(--dim) }
.copy:hover { color: var(--fg) }
h2 { font-size: 22px; margin: 48px 0 16px; font-weight: 600 }
.pair { display: grid; gap: 4px; background: var(--card); border: 1px solid var(--line);
        border-radius: 14px; padding: 16px 20px }
.pair .p { font-family: ui-monospace, monospace; font-size: 13px; direction: ltr; color: var(--fg) }
footer { margin-top: 56px; color: var(--dim); font-size: 13px; line-height: 1.8 }
</style>
<main>
<h1>خطوط Google العربية</h1>
<p class="sub">كل خط عربي على Google Fonts: الأوزان، نوع الخط، وشو بينفع فيه — مع عيّنة حيّة.
<br><span style="font-family:ui-monospace,monospace;direction:ltr;display:inline-block">__NAR__ Arabic families · __NTOTAL__ total · __NPAIRS__ pairs</span></p>

<div class="bar">
  <input id="search" placeholder="دوّر على خط…" aria-label="بحث">
  <button class="f" data-k="ar" aria-pressed="true">عربي</button>
  <button class="f" data-k="en" aria-pressed="false">إنجليزي</button>
  <button class="f" data-k="sans">ساده</button>
  <button class="f" data-k="naskh">نسخ</button>
  <button class="f" data-k="kufi">كوفي</button>
  <button class="f" data-k="display">عرايض</button>
  <button class="f" data-k="mono">متساوي</button>
</div>

<div class="grid" id="grid"></div>

<h2>أزواج عربي + إنجليزي</h2>
<div class="grid" id="pairs"></div>

<footer>
البيانات بـ <code>fonts.json</code>. الصفحة مبنيّة بـ <code>python build.py</code>.<br>
الخطوط نفسها تبع Google Fonts وكل واحد برخصته (غالباً OFL). هالمستودع بيوصّفهن بس.
</footer>
</main>
<script>
const DATA = __DATA__;
const KIND = __KIND__;
const SAMPLE_AR = "صِفْ خَلْقَ خَوْدٍ كَمِثْلِ الشَّمْسِ إِذ بَزَغَتْ";
const SAMPLE_EN = "Sphinx of black quartz, judge my vow";
const grid = document.getElementById('grid');
let kinds = new Set(['ar']);
let q = '';

function cardHTML(f) {
  const ar = f.s === 'ar';
  const sample = ar ? SAMPLE_AR : SAMPLE_EN;
  const weights = (f.w || []).join(' · ');
  const italic = f.i === true ? ' + مائل' : (Array.isArray(f.i) ? ' + مائل ' + f.i.join(',') : '');
  const imp = '@import url("https://fonts.googleapis.com/css2?family=' + f.f.replace(/ /g, '+') + ':wght@' + (f.w || [400]).join(';') + '&display=swap");';
  return `<div class="card">
    <div class="head"><strong>${f.f}</strong><span class="tag">${KIND[f.k] || f.k}</span>
      ${f.b ? '<span class="tag">عربي + لاتيني</span>' : ''}</div>
    <p class="sample${ar ? '' : ' en'}" style="font-family:'${f.f}',sans-serif">${sample}</p>
    ${f.d ? `<p class="d">${f.d}</p>` : ''}
    ${f.u ? `<p class="u">بينفع: ${f.u}</p>` : ''}
    <div class="w">${weights}${italic}</div>
    <button class="copy" data-imp='${imp.replace(/'/g, "&#39;")}'>انسخ @import</button>
  </div>`;
}

function render() {
  const picked = [...kinds];
  const scripts = picked.filter(k => k === 'ar' || k === 'en');
  const styles = picked.filter(k => k !== 'ar' && k !== 'en');
  const list = DATA.fonts.filter(f =>
    (!scripts.length || scripts.includes(f.s)) &&
    (!styles.length || styles.includes(f.k)) &&
    (!q || f.f.toLowerCase().includes(q) || (f.d || '').includes(q) || (f.u || '').includes(q)));
  grid.innerHTML = list.length ? list.map(cardHTML).join('') : '<p class="d">ما في خط بهالوصف.</p>';
}

document.querySelectorAll('button.f').forEach(b => b.addEventListener('click', () => {
  const k = b.dataset.k;
  kinds.has(k) ? kinds.delete(k) : kinds.add(k);
  b.setAttribute('aria-pressed', kinds.has(k));
  render();
}));
document.getElementById('search').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); render(); });
grid.addEventListener('click', e => {
  const b = e.target.closest('.copy'); if (!b) return;
  navigator.clipboard.writeText(b.dataset.imp).then(() => {
    b.textContent = 'انتنسخ ✓'; setTimeout(() => b.textContent = 'انسخ @import', 1400);
  }, () => { b.textContent = 'ما قدرت انسخ'; });
});

document.getElementById('pairs').innerHTML = DATA.pairs.map(p => `<div class="pair">
  <div class="p">${p.ar} <span style="color:var(--dim)">+</span> ${p.en}</div>
  <p class="d" style="margin:6px 0 0">${p.d || ''}</p>
  ${p.u ? `<p class="u">بينفع: ${p.u}</p>` : ''}</div>`).join('');

render();
</script>
"""

html = (PAGE
        .replace("__LINKS__", "\n".join(links))
        .replace("__DATA__", json.dumps(DATA, ensure_ascii=False))
        .replace("__KIND__", json.dumps(KIND_AR, ensure_ascii=False))
        .replace("__NAR__", str(sum(1 for f in DATA["fonts"] if f["s"] == "ar")))
        .replace("__NTOTAL__", str(len(DATA["fonts"])))
        .replace("__NPAIRS__", str(len(DATA["pairs"]))))
(HERE / "index.html").write_text(html, encoding="utf-8")
print(f"index.html written: {len(DATA['fonts'])} fonts, {len(DATA['pairs'])} pairs")
