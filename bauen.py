"""Baut aus inhalt/*.md die Website in docs/. Benoetigt nur Python, keine Zusatzpakete."""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUELLE, ZIEL = ROOT / "inhalt", ROOT / "docs"
NAME = "Palette Wissen"
BEREICHE = [
    ("Tagesablauf", ["oeffnen", "betrieb", "schliessen"]),
    ("Schichten", ["schichten", "a-plus"]),
    ("Kasse", ["kasse", "rabatte", "kassierfehler"]),
    ("Waren", ["warenannahme", "bestellungen", "abholungen"]),
    ("Hygiene", ["hygiene", "putzplan", "haltbarkeit"]),
    ("Geräte und Systeme", ["geraete", "systeme"]),
    ("Team", ["neu"]),
]
HINWEIS = {"info": "Hinweis", "warnung": "Achtung", "pruefen": "Vom Team zu prüfen"}
# Der Bau bricht ab, wenn etwas davon im Inhalt steht.
VERBOTEN = {
    "E-Mail-Adresse": r"[\w.+-]+@[\w-]+\.\w+",
    "Telefonnummer": r"(?:\+41|\b0\d{2})[\s\d]{9,}",
    "Passwort": r"(?i)\b(?:pw|passwort|password)\s*:",
    "Zugangscode": r"(?i)\bcode\b[^.\n|]{0,40}\d{2}",
    "interner Link": r"(?i)(?:docs|drive)\.google\.com|airtable\.com|loyverse\.com",
}


def slug(t):
    t = re.sub(r"<[^>]+>", "", t).lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)


def zellen(z):
    return [c.strip() for c in z.strip().strip("|").split("|")]


def umwandeln(text):
    aus, z, i = [], text.split("\n"), 0
    while i < len(z):
        s = z[i].strip()
        if not s:
            i += 1
        elif s.startswith("## "):
            aus.append(f'<h2 id="{slug(s[3:])}">{inline(s[3:])}</h2>')
            i += 1
        elif s.startswith("!!! "):
            art, inhalt = s[4:].split(" ", 1)
            aus.append(f'<aside class="{art}"><strong>{HINWEIS[art]}</strong><p>{inline(inhalt)}</p></aside>')
            i += 1
        elif s.startswith("|"):
            block = []
            while i < len(z) and z[i].strip().startswith("|"):
                block.append(zellen(z[i]))
                i += 1
            kopf = "".join(f'<th scope="col">{inline(c)}</th>' for c in block[0])
            if any(len(r) != len(block[0]) for r in block):
                sys.exit(f"Tabelle mit ungleicher Spaltenzahl: {block[0]}")
            rumpf = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in block[2:])
            aus.append(f'<div class="tabelle" tabindex="0"><table><thead><tr>{kopf}</tr></thead><tbody>{rumpf}</tbody></table></div>')
        elif s.startswith("- [ ] "):
            p = []
            while i < len(z) and z[i].strip().startswith("- [ ] "):
                p.append(f'<li><label><input type="checkbox"><span>{inline(z[i].strip()[6:])}</span></label></li>')
                i += 1
            aus.append('<ul class="check">' + "".join(p) + "</ul>")
        elif re.match(r"(- |\d+\. )", s):
            muster, tag = (r"- ", "ul") if s.startswith("- ") else (r"\d+\. ", "ol")
            p = []
            while i < len(z) and re.match(muster, z[i].strip()):
                p.append(f"<li>{inline(re.sub('^' + muster, '', z[i].strip()))}</li>")
                i += 1
            aus.append(f"<{tag}>" + "".join(p) + f"</{tag}>")
        else:
            aus.append(f"<p>{inline(s)}</p>")
            i += 1
    return "\n".join(aus)


def navigation(aktiv):
    teile = []
    for bereich, seiten in BEREICHE:
        punkte = "".join(
            f'<li><a href="{s}.html"{" aria-current=page" if s == aktiv else ""}>{html.escape(SEITEN[s]["titel"])}</a></li>'
            for s in seiten)
        teile.append(f"<h2>{bereich}</h2><ul>{punkte}</ul>")
    return "".join(teile)


def rahmen(titel, inhalt, aktiv=""):
    kopf = NAME if titel == NAME else f"{titel} – {NAME}"
    return f"""<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(kopf)}</title>
<link rel="stylesheet" href="stil.css">
</head>
<body data-seite="{aktiv or 'index'}">
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<header>
<a class="name" href="index.html">{NAME}</a>
<div class="suche"><input id="suche" type="search" placeholder="Suchen" aria-label="Suchen" autocomplete="off"><div id="treffer" aria-live="polite" hidden></div></div>
<button id="menu" aria-expanded="false" aria-controls="nav">Menü</button>
</header>
<div class="layout">
<nav id="nav" aria-label="Themen">{navigation(aktiv)}</nav>
<main id="inhalt">{inhalt}</main>
</div>
<script src="suchindex.js"></script>
<script src="skript.js"></script>
</body>
</html>
"""


SEITEN, fehler = {}, []
for datei in sorted(QUELLE.glob("*.md")):
    roh = datei.read_text(encoding="utf-8")
    for art, muster in VERBOTEN.items():
        for nr, zeile in enumerate(roh.split("\n"), 1):
            if re.search(muster, zeile):
                fehler.append(f"{datei.name}, Zeile {nr}: {art}")
    kopf, text = roh.split("\n\n", 1)
    SEITEN[datei.stem] = {**dict(k.split(": ", 1) for k in kopf.split("\n")), "text": text}

gelistet = [s for _, l in BEREICHE for s in l]
if set(gelistet) != set(SEITEN):
    fehler.append(f"Navigation und Dateien stimmen nicht überein: {set(gelistet) ^ set(SEITEN)}")
for s, d in SEITEN.items():
    for ziel in re.findall(r"\]\(([^)]+)\)", d["text"]):
        if not ziel.startswith("https://") and ziel.removesuffix(".html") not in SEITEN:
            fehler.append(f"{s}.md: Link ins Leere: {ziel}")
if fehler:
    sys.exit("Nicht gebaut:\n" + "\n".join(fehler))

ZIEL.mkdir(exist_ok=True)
index = []
for s, d in SEITEN.items():
    reset = '<button id="reset" type="button">Alle Haken entfernen</button>' if "- [ ]" in d["text"] else ""
    h = f'<h1>{html.escape(d["titel"])}</h1><p class="kurz">{html.escape(d["kurz"])}</p>{reset}{umwandeln(d["text"])}'
    (ZIEL / f"{s}.html").write_text(rahmen(d["titel"], h, s), encoding="utf-8")
    for teil in re.split(r"(?m)^## ", "\n" + d["text"]):
        erste, _, rest = teil.partition("\n")
        roh = re.sub(r"\]\([^)]+\)", "", rest)
        roh = re.sub(r"!!! \w+|- \[ \]|[|*\[]|-{3,}", " ", roh)
        roh = " ".join(roh.split())
        if roh:
            index.append({"u": f"{s}.html" + (f"#{slug(erste)}" if erste else ""),
                          "t": d["titel"], "a": erste, "x": roh})

start = f'<h1>{NAME}</h1><p class="kurz">So läuft der Laden: Checklisten und Anleitungen für das Team der Palette.</p>'
start += '<p class="direkt"><a href="oeffnen.html">Laden öffnen</a><a href="schliessen.html">Laden schliessen</a><a href="hygiene.html#schaedlinge-entdeckt">Schädlinge entdeckt</a><a href="geraete.html#wasser-laeuft-aus-oder-das-geraet-piepst-dauernd">Wasser läuft aus</a></p>'
for bereich, seiten in BEREICHE:
    start += f"<h2>{bereich}</h2><dl>" + "".join(
        f'<dt><a href="{s}.html">{html.escape(SEITEN[s]["titel"])}</a></dt><dd>{html.escape(SEITEN[s]["kurz"])}</dd>' for s in seiten) + "</dl>"
(ZIEL / "index.html").write_text(rahmen(NAME, start), encoding="utf-8")
(ZIEL / "suchindex.js").write_text("const INDEX = " + json.dumps(index, ensure_ascii=False) + ";\n", encoding="utf-8")
for f in ("stil.css", "skript.js"):
    (ZIEL / f).write_text((ROOT / "vorlage" / f).read_text(encoding="utf-8"), encoding="utf-8")
print(f"{len(SEITEN) + 1} Seiten gebaut: {ZIEL / 'index.html'}")
