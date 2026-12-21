"""Assemble src/_head.html + hero + chapters (src/chNN.html) + src/_tail.html into index.html.

Each chapter file starts with a line:  <!-- id: some-id | nav: short label | title: full title -->
Layout: a sidebar on the right with the chapter list, and one view (home or a chapter) shown at a time.
Each chapter gets a "previous chapter" link at the top and a "next chapter" link at the bottom.
"""
import pathlib, re

root = pathlib.Path(__file__).parent
src = root / "src"
chapters = []
for f in sorted(src.glob("ch*.html")):
    text = f.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--\s*id:\s*(\S+)\s*\|\s*nav:\s*(.*?)\s*\|\s*title:\s*(.*?)\s*-->", text)
    if not m:
        raise SystemExit(f"bad header in {f.name}")
    chapters.append((*m.groups(), text[m.end():].strip()))

nav = ['<a href="#home">פתיחה</a>']
body = []
for n, (cid, short, title, content) in enumerate(chapters, 1):
    nav.append(f'<a href="#{cid}"><b>{n}</b> {short}</a>')
    if n == 1:
        prev = '<a class="pn prev" href="#home"><span>→</span> חזרה לפתיחה</a>'
    else:
        p = chapters[n - 2]
        prev = f'<a class="pn prev" href="#{p[0]}"><span>→</span> פרק קודם: {n - 1}. {p[1]}</a>'
    if n < len(chapters):
        q = chapters[n]
        nxt = f'<a class="pn next" href="#{q[0]}">פרק הבא: {n + 1}. {q[1]} <span>←</span></a>'
    else:
        nxt = '<a class="pn next" href="#home">סיימת את כל הפרקים. חזרה לפתיחה <span>←</span></a>'
    body.append(
        f'<section class="ch view" id="{cid}">{prev}<div class="chhead"><span class="chnum">פרק {n}</span>'
        f'<h2>{title}</h2></div>\n{content}\n{nxt}</section>'
    )

first = chapters[0]
home = (
    '<section class="view" id="home">'
    + (src / "_hero.html").read_text(encoding="utf-8")
    + f'<div class="homego"><a class="pn next" href="#{first[0]}">להתחיל: פרק 1. {first[1]} <span>←</span></a></div>'
    + "</section>"
)

PALETTES = [
    ("", "כחול ומג'נטה", "#0b1f4b", "#e0115f"),
    ("forest", "ירוק יער", "#123524", "#157347"),
    ("sunset", "שקיעה", "#4a1c0d", "#c2410c"),
    ("violet", "סגול", "#2e1458", "#7c3aed"),
    ("sepia", "ספיה", "#f2e8d2", "#8a5a1c"),
    ("mono", "אפור", "#23272e", "#9aa2ae"),
]
look = (
    '<div class="look"><div class="modes" role="group" aria-label="מצב תצוגה">'
    + "".join(f'<button type="button" data-mode-set="{v}">{l}</button>' for v, l in [("", "אוטומטי"), ("light", "בהיר"), ("dark", "כהה")])
    + '</div><div class="pals" role="group" aria-label="ערכת צבעים">'
    + "".join(f'<button type="button" data-palette-set="{v}" title="{l}" aria-label="{l}" style="--a:{a};--b:{c}"></button>' for v, l, a, c in PALETTES)
    + "</div></div>"
)

out = (
    (src / "_head.html").read_text(encoding="utf-8")
    + '<button id="menu" aria-expanded="false" aria-controls="side">☰ פרקים</button>\n'
    + '<div class="layout">\n<aside id="side"><div class="sidetitle">מערכות הפעלה</div>'
    + '<nav class="toc" aria-label="פרקים">' + "".join(nav) + "</nav>"
    + look
    + '<div id="score" aria-live="polite"></div></aside>\n<main>\n'
    + home + "\n" + "\n".join(body)
    + "\n</main>\n</div>\n"
    + (src / "_tail.html").read_text(encoding="utf-8")
)
(root / "index.html").write_text(out, encoding="utf-8")
print(len(chapters), "chapters,", len(out.encode()), "bytes")
