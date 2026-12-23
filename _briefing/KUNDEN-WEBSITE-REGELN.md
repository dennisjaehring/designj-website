# Kunden-Websites – allgemeine Regeln (DESIGNJ)

Gilt für **jede Website, Landingpage oder Online-Karte**, die DESIGNJ für Kunden baut.
Projektregeln (CLAUDE.md im jeweiligen Kunden-Repo) dürfen ergänzen, aber nicht weglassen.

## Footer (Pflicht)

Dreiteilig, eine Zeile auf Desktop:

| Links | Mitte | Rechts |
|---|---|---|
| DESIGNJ-D-Icon + „Design & Umsetzung: **DESIGNJ**“ | **KUNDENNAME** · Straße · PLZ Ort | Impressum • Datenschutz |

- **Credit:** Icon = `designj_icon.svg` aus diesem Repo, inline als SVG mit `fill="currentColor"`,
  ca. 16 px hoch. Text klein (ca. 13 px), „DESIGNJ“ fett. Link auf `https://www.designj.de`
  (`target="_blank" rel="noopener"`).
- **Farbe:** **Icon und „DESIGNJ“** in der Hauptfarbe des Kunden; „Design & Umsetzung:“ in der normalen (grauen) Footer-Textfarbe.
- **Mitte:** Kundenname in Versalien, fett; Adresse normal.
- **Rechts:** Impressum • Datenschutz. Fehlen die Texte noch → sichtbarer Platzhalter.
- **Mobil:** gestapelt und zentriert in der Reihenfolge Adresse → Impressum/Datenschutz → Credit.
- Referenz-Umsetzung: `dennisjaehring/herzstueck-website`, `site/index.html` (`<footer>` / `.fuss`).

## Weitere Grundregeln

- Entwürfe laufen unter `entwurf-<kunde>.designj.de`, mit `noindex` und Entwurfs-Banner.
  Kundendomain erst nach Dennis' Freigabe.
- Keine erfundenen Namen, Zahlen, Preise oder Adressen – fehlt etwas → sichtbarer Platzhalter.
- Schriften selbst hosten (keine Google-Fonts-Verbindung).
- Prüfen bei 390 und 1440 px: kein Seitwärtsscrollen.
