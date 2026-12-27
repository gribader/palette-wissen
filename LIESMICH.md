# Palette Wissen (Entwurf)

Interne Abläufe als einfache Website. Zum Ansehen `docs/index.html` doppelklicken.

## Inhalt ändern

1. Datei in `inhalt/` bearbeiten.
2. In diesem Ordner `py bauen.py` ausführen.

`docs/` nie von Hand ändern, der Ordner wird überschrieben.

## Was nicht hineingehört

Codes, Passwörter, Schlüsselorte, Personennamen, private Kontaktdaten, Einkaufskonditionen, Hinweise zu Lieferanten, Kulanzregeln, Details zum Bargeld und Links auf interne Dokumente.
Der Bau bricht bei typischen Mustern ab, etwa bei Mailadressen, Telefonnummern oder Codes. Namen und Schlüsselorte erkennt er nicht: Änderungen immer gegenlesen.

## Gestaltung

- Farben, Smiley und Samenmuster folgen dem Auftritt der Palette. Die Farbe je Bereich steht in `bauen.py` unter `FARBE`.
- Schrift: Atkinson Hyperlegible Next (SIL Open Font License, Text liegt bei). Die Hausschrift L10 ist kommerziell und darf nicht ins Repository.
- Abschnitte mit dem Titel `## Nur am Dienstag` (oder einem anderen Wochentag) erscheinen am passenden Tag zuerst, die anderen Tage sind einen Klick entfernt.
