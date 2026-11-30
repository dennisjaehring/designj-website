#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DESIGNJ SEO-Seiten-Generator v2 (stabil).

Vorlage: _build/seo-master.html  (Platzhalter {{TOKEN}}; liegt in _build/ = NICHT deployt,
also keine Drift mehr wie beim alten build_seo.py). Basis-Theme (schwarz-weiss).

So legst du eine neue SEO-Seite an:
  1. Unten einen cfg-Block ergaenzen (eigener, NICHT duplizierter Text – Seobility!).
  2. In die PAGES-Liste aufnehmen.
  3. python3 _build/build_seo2.py            -> baut nur FEHLENDE Seiten (Guard),
                                                traegt sie in sitemap.xml + Footer-Cluster ein.
     python3 _build/build_seo2.py --force    -> ueberschreibt auch bestehende.
  4. IMMER danach: git diff pruefen (nur die gewollte neue Seite + Sitemap/Cluster-Zeilen).
  5. Bilder/Meta final pruefen, lokal ansehen, dann committen/pushen.

cfg-Felder: slug,title,desc,og_desc,service_name,page_name,eyebrow,h1,hero_lead,hero_img,
hero_alt,intro_eyebrow,intro_h2,intro_body[],intro_img,intro_alt,leist_h2,leistungen[(h3,p,href,link)],
leist_note,region_h2,region_body[],region_img,region_alt,faq_h2,faq[(q,a)],form_options[],
sitemap_prio,cluster_label.
"""
import os, re, json, sys, datetime
FORCE = '--force' in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "_build", "seo-master.html")
TODAY = datetime.date.today().isoformat()
IMG = lambda name: f"images/referenzen/{name}"


def build_cards(leist):
    out = ""
    for i, (h3, p, href, link) in enumerate(leist):
        d = f' data-delay="{(i % 3) * 100}"' if (i % 3) else ''
        out += (f'      <div class="kmp-model reveal"{d}>\n'
                f'        <h3>{h3}</h3>\n'
                f'        <p>{p}</p>\n'
                f'        <a href="{href}" class="kmp-xlink" style="margin-top:1.3rem">{link} <span class="chev">&#187;</span></a>\n'
                f'      </div>\n')
    return out


def build_faq_items(faq):
    out = ""
    for q, a in faq:
        out += (f'      <details class="faq__item">\n'
                f'        <summary>{q}</summary>\n'
                f'        <p>{a}</p>\n'
                f'      </details>\n')
    return out


def build_faq_schema(faq):
    return ",\n      ".join(
        '{ "@type": "Question", "name": %s, "acceptedAnswer": { "@type": "Answer", "text": %s } }'
        % (json.dumps(q, ensure_ascii=False), json.dumps(a, ensure_ascii=False)) for q, a in faq)


def build_page(cfg):
    out = os.path.join(ROOT, cfg['slug'] + ".html")
    if os.path.exists(out) and not FORCE:
        print(f"  {cfg['slug']}.html — existiert bereits, UEBERSPRUNGEN (nur mit --force neu)")
        return False
    h = open(MASTER, encoding="utf-8").read()
    rep = {
        "TITLE": cfg['title'], "DESC": cfg['desc'], "OG_DESC": cfg['og_desc'],
        "SLUG": cfg['slug'], "SERVICE_NAME": cfg['service_name'], "PAGE_NAME": cfg['page_name'],
        "BREADCRUMB_NAME": cfg['breadcrumb_name'],
        "EYEBROW": cfg['eyebrow'], "H1": cfg['h1'], "HERO_LEAD": cfg['hero_lead'],
        "HERO_IMG": IMG(cfg['hero_img']), "HERO_ALT": cfg['hero_alt'],
        "INTRO_EYEBROW": cfg['intro_eyebrow'], "INTRO_H2": cfg['intro_h2'],
        "INTRO_BODY": "\n        ".join(f"<p>{p}</p>" for p in cfg['intro_body']),
        "INTRO_IMG": IMG(cfg['intro_img']), "INTRO_ALT": cfg['intro_alt'],
        "LEIST_H2": cfg['leist_h2'], "LEIST_CARDS": build_cards(cfg['leistungen']),
        "LEIST_NOTE": cfg['leist_note'], "REGION_H2": cfg['region_h2'],
        "REGION_BODY": "\n        ".join(f"<p>{p}</p>" for p in cfg['region_body']),
        "REGION_IMG": IMG(cfg['region_img']), "REGION_ALT": cfg['region_alt'],
        "FAQ_H2": cfg['faq_h2'], "FAQ_ITEMS": build_faq_items(cfg['faq']),
        "FAQ_SCHEMA": build_faq_schema(cfg['faq']),
        "FORM_OPTIONS": "".join(f"<option>{o}</option>" for o in cfg['form_options']),
    }
    for k, v in rep.items():
        h = h.replace("{{" + k + "}}", v)
    left = re.findall(r'\{\{[A-Z0-9_]+\}\}', h)
    if left:
        raise SystemExit(f"FEHLER {cfg['slug']}: unersetzte Platzhalter {set(left)}")
    open(out, "w", encoding="utf-8").write(h)
    print(f"  {cfg['slug']}.html — NEU gebaut")
    return True


def add_to_sitemap(cfg):
    sm = os.path.join(ROOT, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    if f"/{cfg['slug']}<" in s:
        return
    line = (f'  <url><loc>https://www.designj.de/{cfg["slug"]}</loc>'
            f'<lastmod>{TODAY}</lastmod><priority>{cfg.get("sitemap_prio","0.8")}</priority></url>\n')
    s = s.replace("</urlset>", line + "</urlset>")
    open(sm, "w", encoding="utf-8").write(s)
    print(f"    + sitemap.xml")


def add_to_cluster(cfg):
    anchor = '<a href="/print-produktion">Print &amp; Produktion</a></span>'
    newlink = f' &middot; <a href="/{cfg["slug"]}">{cfg["cluster_label"]}</a>'
    n = 0
    for f in sorted(x for x in os.listdir(ROOT) if x.endswith(".html")):
        p = os.path.join(ROOT, f)
        s = open(p, encoding="utf-8").read()
        if anchor in s and f'/{cfg["slug"]}"' not in s:
            s = s.replace(anchor, '<a href="/print-produktion">Print &amp; Produktion</a>' + newlink + '</span>')
            open(p, "w", encoding="utf-8").write(s)
            n += 1
    print(f"    + Footer-Cluster in {n} Seiten")


# =========================================================================
# ====  SEO-SEITEN  (je Seite ein cfg-Block – eigener, UNIKATER Text!)  ====
# =========================================================================

neustadt = dict(
    slug="werbeagentur-neustadt-waldnaab", sitemap_prio="0.8",
    title="Werbeagentur Neustadt a.d. Waldnaab | DESIGNJ",
    desc="Werbeagentur für Neustadt an der Waldnaab: Logo, Website, Social Media und Marketing aus einer Hand – persönlich, direkt aus dem Landkreis, mit über 20 Jahren Erfahrung.",
    og_desc="Logo, Website, Social Media und laufendes Marketing aus einer Hand – für Neustadt a.d. Waldnaab und den ganzen Landkreis.",
    service_name="Werbeagentur", page_name="Werbeagentur Neustadt",
    cluster_label="Werbeagentur Neustadt", breadcrumb_name="Werbeagentur Neustadt",
    eyebrow="Werbeagentur &middot; Neustadt a.d. Waldnaab",
    h1='Werbeagentur für <br class="br--desktop"><span class="accentword">Neustadt a.d. Waldnaab</span>.',
    hero_lead='Logo, Website, Social Media &amp; laufendes <br class="br--desktop">Marketing – alles mit einem Ansprechpartner. <br class="br--desktop">Direkt aus dem Landkreis Neustadt a.d. Waldnaab, <br class="br--desktop">persönlich statt anonym.',
    hero_img="designj_referenz_autoservice_johnson_01.webp",
    hero_alt="Markenauftritt von DESIGNJ für einen Betrieb im Landkreis Neustadt a.d. Waldnaab",
    intro_eyebrow="Warum DESIGNJ?", intro_h2='Aus dem Landkreis – <br class="br--desktop">für den Landkreis.',
    intro_body=[
        'Du suchst eine Werbeagentur in Neustadt an der Waldnaab, die dich wirklich kennt? DESIGNJ sitzt mitten im Landkreis, in Irchenrieth – keine anonyme Großstadt-Agentur, sondern ein fester Ansprechpartner um die Ecke.',
        'Von <a href="/logo-design">Logo</a> und <a href="/branding">Corporate Design</a> über <a href="/webdesign">Website</a> bis <a href="/social-media">Social Media</a> bekommst du alles aus einer Hand – abgestimmt, aus einem Guss, ohne dass du drei Dienstleister koordinieren musst.',
        'Du entscheidest, wie viel du abgibst: einzelnes Projekt oder kompletter Auftritt. Mehr über mich erfährst du unter <a href="/ueber-mich">Über mich</a>, Beispiele unter <a href="/projekte">Projekte</a>.'],
    intro_img="designj_referenz_rupprecht_kappl_01.webp",
    intro_alt="Markenauftritt &amp; Geschäftsausstattung von DESIGNJ – Rupprecht &amp; Kappl",
    leist_h2='Was ich für deinen <br class="br--desktop">Betrieb in Neustadt mache.',
    leistungen=[
        ("Logo-Design", "Eine klare Bildmarke, die auf Schild, Visitenkarte und Bildschirm funktioniert – mehrere Entwürfe, bis sie sitzt.", "/logo-design", "Logo erstellen lassen"),
        ("Corporate Design", "Ein durchgängiges Erscheinungsbild aus Farben, Schriften und Vorlagen, das deinen Betrieb überall wiedererkennbar macht.", "/branding", "Mehr zu Corporate Design"),
        ("Webdesign", "Eine moderne, schnelle Website, die bei Google gefunden wird und auf dem Handy genauso gut aussieht.", "/webdesign", "Website erstellen lassen"),
        ("Social-Media-Betreuung", "Ich plane, gestalte und poste deine Beiträge Monat für Monat – du musst nicht selbst am Handy hängen.", "/social-media", "Mehr zur Betreuung"),
        ("Print &amp; Drucksachen", "Flyer, Broschüre, Visitenkarte oder Speisekarte – sauber gestaltet und auf Wunsch gleich gedruckt.", "/print-produktion", "Mehr zur Print-Produktion"),
        ("Marketing-Betreuung", "Dein Marketing läuft nebenher weiter: ein fester Ansprechpartner kümmert sich ums Posten, Nachbestellen und Aktualisieren.", "/marketing-betreuung", "Mehr zur Marketing-Betreuung")],
    leist_note='Dazu Schilder, Fahrzeugbeschriftung und Großformat – der komplette Auftritt unter <a href="/leistungen">Leistungen</a>.',
    region_h2='Zuhause im Landkreis <br class="br--desktop">Neustadt a.d. Waldnaab.',
    region_body=[
        'DESIGNJ hat seinen Sitz in Irchenrieth – mitten im Landkreis Neustadt a.d. Waldnaab. Von hier aus betreue ich Betriebe, Vereine und Selbstständige in Neustadt, Luhe-Wildenau, Vohenstrauß, Pfreimd, Weiherhammer und bis Weiden.',
        'Weil ich selbst von hier bin, kenne ich die Region und ihre Betriebe. Das meiste läuft unkompliziert per Mail und Telefon, für ein persönliches Gespräch bin ich schnell bei dir vor Ort.',
        'Gerade im Landkreis zählt Nähe: Du erreichst mich direkt, ohne Hotline und ohne Ticketsystem. Ich kenne die Betriebe, Vereine und Veranstaltungen hier – das macht die Abstimmung schnell und unkompliziert, ob für den Handwerker in Vohenstrauß, die Praxis in Neustadt oder den Verein in Pfreimd.',
        'Ein paar Beispiele aus der Nähe findest du bei meinen <a href="/projekte">Referenzen</a> – vom frischen Logo bis zum kompletten Markenauftritt. Erzähl mir einfach, was du vorhast.'],
    region_img="designj_referenz_ravanna_wernberg_01.webp",
    region_alt="Speisekarten-Design von DESIGNJ für die Pizzeria Ravenna in Wernberg",
    faq_h2='Werbeagentur Neustadt – <br class="br--desktop">kurz &amp; ehrlich erklärt.',
    faq=[
        ("Was kostet eine Werbeagentur in Neustadt a.d. Waldnaab?", "Pauschal lässt sich das nicht sagen – ein Logo ist ein anderer Aufwand als eine Website mit monatlicher Betreuung. Ich schaue mir an, was du wirklich brauchst, und mache dir dann ein individuelles, ehrliches Angebot ohne versteckte Posten."),
        ("Sitzt du wirklich im Landkreis Neustadt?", "Ja – DESIGNJ ist in Irchenrieth, mitten im Landkreis Neustadt a.d. Waldnaab. Kein ausgelagertes Büro, sondern ein Ansprechpartner direkt aus der Region, den du auch persönlich triffst."),
        ("Arbeitest du allein oder als Agentur?", "Bei mir hast du durchgehend einen Ansprechpartner – mich. Kommt eine Spezialaufgabe wie Foto, Video oder großer Druck dazu, hole ich mein eingespieltes Netzwerk ins Boot, ohne dass du mit mehreren Leuten reden musst."),
        ("Muss ich mehrere Dienstleister koordinieren?", "Nein, genau das nimmt dir DESIGNJ ab. Logo, Website, Social Media, Druck und Schilder laufen über einen Tisch – dein Auftritt bleibt überall einheitlich, du hast eine Rechnung und einen Ansprechpartner."),
        ("Für welche Orte rund um Neustadt arbeitest du?", "Für den ganzen Landkreis und darüber hinaus – Neustadt a.d. Waldnaab, Luhe-Wildenau, Vohenstrauß, Pfreimd, Weiherhammer, Weiden und die nördliche Oberpfalz. Vieles digital, auf Wunsch vor Ort."),
        ("Wie schnell können wir starten?", "Meist sofort. Nach einem kurzen, unverbindlichen Kennenlernen geht's los – ohne wochenlange Vorlaufzeit und ohne langfristige Vertragsbindung.")],
    form_options=["Kompletter Auftritt (Logo, Website, Design)", "Website oder Landingpage", "Logo &amp; Corporate Design", "Social-Media-Betreuung", "Marketing-Betreuung", "Etwas anderes", "Nur ein unverbindliches Gespräch"],
)

PAGES = [neustadt]

if __name__ == "__main__":
    print("DESIGNJ SEO-Generator v2")
    for cfg in PAGES:
        if build_page(cfg):
            add_to_sitemap(cfg)
            add_to_cluster(cfg)
    print("fertig. → jetzt `git diff` pruefen!")
