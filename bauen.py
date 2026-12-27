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
FARBE = {"Tagesablauf": "koralle", "Schichten": "flieder", "Kasse": "blau", "Waren": "mint",
         "Hygiene": "nacht", "Geräte und Systeme": "russ", "Team": "beere"}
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


TAGE = ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"]


def umwandeln(text):
    """Abschnitte «Nur am <Wochentag>» werden ausgezeichnet, damit das Skript den heutigen zeigen kann."""
    teile = re.split(r"(?m)^(?=## )", text)
    aus = []
    for t in teile:
        m = re.match(r"## Nur am (\w+)", t)
        h = abschnitt(t)
        aus.append(f'<section data-wochentag="{TAGE.index(m[1])}">{h}</section>' if m else h)
    return "\n".join(aus)


def abschnitt(text):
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
        offen = " open" if aktiv in seiten or not aktiv else ""
        teile.append(f'<details class="{FARBE[bereich]}"{offen}><summary>{bereich}</summary><ul>{punkte}</ul></details>')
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
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="smiley.svg">
<link rel="stylesheet" href="stil.css">
</head>
<body data-seite="{aktiv or 'index'}">
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<header>
<a class="name" href="index.html"><span class="smiley" aria-hidden="true"></span>{NAME}</a>
<div class="suche"><input id="suche" type="search" placeholder="Suchen" aria-label="Suchen" autocomplete="off"><div id="treffer" aria-live="polite" hidden></div></div>
<button id="menu" aria-expanded="false" aria-controls="nav">Menü</button>
</header>
<div class="{'layout' if aktiv else 'start'}">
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
    bereich = next(b for b, l in BEREICHE if s in l)
    fort = '<div class="stand"><span id="zahl" aria-live="polite"></span><progress id="balken" value="0" max="1" aria-label="Fortschritt"></progress><button id="reset" type="button">Zurücksetzen</button></div>' if "- [ ]" in d["text"] else ""
    h = f'<div class="kopf {FARBE[bereich]}"><p>{bereich}</p><h1>{html.escape(d["titel"])}</h1><p class="kurz">{html.escape(d["kurz"])}</p></div>{fort}{umwandeln(d["text"])}'
    (ZIEL / f"{s}.html").write_text(rahmen(d["titel"], h, s), encoding="utf-8")
    for teil in re.split(r"(?m)^## ", "\n" + d["text"]):
        erste, _, rest = teil.partition("\n")
        roh = re.sub(r"\]\([^)]+\)", "", rest)
        roh = re.sub(r"!!! \w+|- \[ \]|[|*\[]|-{3,}", " ", roh)
        roh = " ".join(roh.split())
        if roh:
            index.append({"u": f"{s}.html" + (f"#{slug(erste)}" if erste else ""),
                          "t": d["titel"], "a": erste, "x": roh})

def kachel(s, farbe):
    return f'<a class="kachel {farbe}" href="{s}.html"><strong>{html.escape(SEITEN[s]["titel"])}</strong><span>{html.escape(SEITEN[s]["kurz"])}</span></a>'


start = '<h1 class="leise">Palette Wissen</h1><div class="gross">'
start += kachel("oeffnen", "koralle") + kachel("betrieb", "koralle") + kachel("schliessen", "koralle") + "</div>"
start += '''<section class="hilfe"><h2>Sofort Hilfe</h2><ul>
<li><a href="geraete.html#wasser-laeuft-aus-oder-das-geraet-piepst-dauernd">Wasser läuft aus</a></li>
<li><a href="hygiene.html#schaedlinge-entdeckt">Schädlinge entdeckt</a></li>
<li><a href="kasse.html#wenn-etwas-nicht-klappt">Kasse klappt nicht</a></li></ul></section>'''
start += '<div class="themen">' + "".join(
    f'<section class="{FARBE[b]}"><h2>{b}</h2><ul>' + "".join(
        f'<li><a href="{s}.html">{html.escape(SEITEN[s]["titel"])}</a></li>' for s in l) + "</ul></section>"
    for b, l in BEREICHE[1:]) + "</div>"
(ZIEL / "index.html").write_text(rahmen(NAME, start), encoding="utf-8")
(ZIEL / "suchindex.js").write_text("const INDEX = " + json.dumps(index, ensure_ascii=False) + ";\n", encoding="utf-8")
for f in ("stil.css", "skript.js", "smiley.svg", "samen.svg", "atkinson-next.woff2", "atkinson-next-OFL.txt"):
    (ZIEL / f).write_bytes((ROOT / "vorlage" / f).read_bytes())
print(f"{len(SEITEN) + 1} Seiten gebaut: {ZIEL / 'index.html'}")
