const $ = (s) => document.querySelector(s);

$("#menu").addEventListener("click", (e) => {
  e.currentTarget.setAttribute("aria-expanded", $("#nav").classList.toggle("offen"));
});

// Haken gelten nur auf diesem Geraet und nur am selben Tag.
const jetzt = new Date();
const tag = [jetzt.getFullYear(), jetzt.getMonth() + 1, jetzt.getDate()].join("-");
const schluessel = "palette:" + document.body.dataset.seite;
const felder = [...document.querySelectorAll(".check input")];
const text = (f) => f.nextElementSibling.textContent;
// Wochentagsaufgaben: nur die heutigen zeigen, der Rest ist einen Klick entfernt.
const gruppen = [...document.querySelectorAll("[data-wochentag]")];
const heute = gruppen.filter((g) => g.dataset.wochentag === String(jetzt.getDay()));
if (heute.length) {
  const andere = gruppen.filter((g) => !heute.includes(g));
  andere.forEach((g) => { g.hidden = true; });
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = "Andere Wochentage zeigen";
  b.addEventListener("click", () => { andere.forEach((g) => { g.hidden = false; }); b.remove(); zaehlen(); });
  gruppen.at(-1).after(b);
}
const zaehlen = () => {
  if (!$("#zahl")) return;
  const da = felder.filter((f) => !f.closest("[hidden]")), fertig = da.filter((f) => f.checked).length;
  $("#zahl").textContent = fertig === da.length ? "Alles erledigt" : `${fertig} von ${da.length} erledigt`;
  $("#balken").max = da.length;
  $("#balken").value = fertig;
};
let stand = {};
try { stand = JSON.parse(localStorage.getItem(schluessel)) || {}; } catch {}
if (stand.tag !== tag) stand = { tag, haken: [] };
const sichern = () => {
  stand.haken = felder.filter((f) => f.checked).map(text);
  try { localStorage.setItem(schluessel, JSON.stringify(stand)); } catch {}
  zaehlen();
};
felder.forEach((f) => { f.checked = stand.haken.includes(text(f)); f.addEventListener("change", sichern); });
zaehlen();
$("#reset")?.addEventListener("click", () => { felder.forEach((f) => { f.checked = false; }); sichern(); });

const norm = (s) => s.toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss");
const feld = $("#suche"), box = $("#treffer");
const eintraege = INDEX.map((e) => ({ ...e, kopf: norm(e.t + " " + e.a), alles: norm(e.t + " " + e.a + " " + e.x) }));
feld.addEventListener("input", () => {
  const worte = norm(feld.value).split(/\s+/).filter(Boolean);
  box.replaceChildren();
  box.hidden = !worte.length;
  if (!worte.length) return;
  const treffer = eintraege.filter((e) => worte.every((w) => e.alles.includes(w)))
    .sort((a, b) => worte.filter((w) => b.kopf.includes(w)).length - worte.filter((w) => a.kopf.includes(w)).length).slice(0, 12);
  if (!treffer.length) {
    const p = document.createElement("p");
    p.textContent = "Nichts gefunden. Versuch ein anderes Wort oder frag auf Slack.";
    box.append(p);
  }
  for (const e of treffer) {
    const a = document.createElement("a"), s = document.createElement("small");
    a.href = e.u;
    a.textContent = e.a ? `${e.t}: ${e.a}` : e.t;
    const w = e.x.toLowerCase().indexOf(feld.value.trim().toLowerCase());
    const von = Math.max(0, w - 30);
    s.textContent = (von ? "… " : "") + e.x.slice(von, von + 110) + (e.x.length > von + 110 ? " …" : "");
    a.append(s);
    box.append(a);
  }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") box.hidden = true; });
document.addEventListener("click", (e) => { if (!e.target.closest(".suche") || e.target.closest("#treffer a")) box.hidden = true; });
