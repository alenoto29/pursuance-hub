#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_page.py - assembler pagine numero-verde (skill creazione_articoli_da_brief).

Scopo: l'LLM NON emette il boilerplate ripetitivo (CSS, heatmap, wrapper tabelle, CTA).
Produce solo uno spec JSON compatto (prosa + dati + griglia heatmap); questo script
lo espande nei due file HTML finali, identici al formato gold (Plenitude/A2A/Toscana).

USO:
    py -3 scripts/build_page.py <spec.json> [--out <cartella_output>]

Lo spec scrive codice_intro.html + codice_testo.html nella cartella indicata
(default: output/<slug>-numero-verde/). Stampa anche H1/SEO title da mettere nel WP.

SCHEMA spec.json
----------------
{
  "fornitore": "Geko SpA",
  "slug": "geko",                      # usato per token legale $IT_<slug>_legal_Text$ e cartella
  "url_madre": "https://www.papernest.it/.../geko/",
  "h1": "Numero verde e contatti Geko SpA: il servizio clienti",   # NON va in HTML, solo nota
  "seo_title": "Numero verde Geko: i contatti per assistenza luce e gas",
  "intro_html": "Il <strong>numero verde 800 969 821</strong> ...",
  "blocks": [ <block>, ... ]
}

Tipi di <block> (l'LLM compone l'ordine; lo script rende il boilerplate):
  {"t":"h2","text":"..."}
  {"t":"h3","text":"..."}
  {"t":"p","html":"... <a href>..</a> ..."}             # HTML inline ammesso
  {"t":"notabene","html":"..."}                          # paragrafo 💡 italic
  {"t":"table","header":["Canale","Dettaglio"],
      "rows":[["Numero verde","800 969 821<br><small><i>(gratis)</i></small>"], ...]}
  {"t":"heatmap","prefix":"geko",
      "fasce":["09:00 - 11:00", ...],
      "giorni":["Lun","Mar","Mer","Gio","Ven","Sab","Dom"],
      "grid":[["bad","mid","good","good","mid","na","na"], ...]}   # codici: good|bad|mid|na
  {"t":"help","html":"Per tutelarti, <strong>non dare dati</strong>..."}   # script escapa < > &
  {"t":"cta"}                                            # coppia CTA (usa slug per legal token)
  {"t":"correlati","title":"I numeri verde di altri fornitori",
      "cards":[{"anchor":"Edison numero verde","href":"https://...","logo":""}]}
  {"t":"raw","value":"$IT_NRJ0_simulatore_bolletta_fullwidth$"}   # token/HTML letterale

Lo script aggiunge da solo: $IT_NRJ0_no_foto_menu_mobile$ (prima riga corpo)
e $IT_AI_disclaimer$ (ultima riga). Non duplicarli nei blocchi.
"""
import sys, os, json, html

# ---- mappa stati heatmap (traffic-light gold) ----
HM = {
    "good": ("#CCFFCC", None,    "Ottimale", "lvl-good"),
    "bad":  ("#FFCCCC", None,    "Moderata", "lvl-bad"),
    "mid":  ("#FFFFCC", None,    "Dubbia",   "lvl-mid"),
    "na":   ("#C5C2C5", "#888",  "Chiuso",   "lvl-na"),
}


def cta_pair(slug):
    legal = "$IT_%s_legal_Text$" % slug
    base = ('--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; '
            '--cta-bg-color: #00C5AF;')
    opened = ('<ppn-cta-block-double class="show-call-opened" style="%s" type="default" '
              'picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva '
              'la migliore offerta luce e gas per te per risparmiare in bolletta!" '
              'compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="%s" '
              'info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" '
              'first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" '
              'first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" '
              'second-cta-text="Fatti Richiamare" second-cta-color="primary" '
              'second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" '
              'second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" '
              'active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>') % (base, legal)
    closed = ('<ppn-cta-block-double class="show-call-closed" style="%s" type="default" '
              'picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce e gas '
              'per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" '
              'info-text="%s" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" '
              'first-cta-color="custom" first-cta-custom-color="#00C5AF" '
              'first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" '
              'second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" '
              'second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" '
              'info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>') % (base, legal)
    return opened + "\n\n" + closed


def render_table(b):
    th = ('<th style="text-align: center; background-color: #6C75F4; color: white; '
          'padding: 10px; border: 1px solid #ddd;">%s</th>')
    head = "".join(th % html.escape(h) for h in b["header"])
    rows = []
    for r in b["rows"]:
        tds = "".join('<td style="padding: 10px; border: 1px solid #ddd;">%s</td>' % c for c in r)
        rows.append("        <tr>%s</tr>" % tds)
    return ('<div class="table-container" style="overflow-x: auto; margin: 20px 0;">\n'
            '  <div class="table-container_wrapper">\n'
            '    <table style="width: 100%%; border-collapse: collapse;">\n'
            '      <tbody>\n'
            '        <tr>%s</tr>\n%s\n'
            '      </tbody>\n    </table>\n  </div>\n</div>') % (head, "\n".join(rows))


def render_notabene(b):
    return ('<p style="font-size: 13px; color: #666; font-style: italic; margin-top: 15px; '
            'margin-bottom: 20px; padding: 0 10px;">\n    <strong>💡 Nota bene:</strong> %s\n</p>'
            % b["html"])


def render_help(b):
    info = html.escape(b["html"])  # < > & -> entita', come nelle gold
    return ('<ppn-help\n    info-text=\'%s\'\n    color-background="main"\n'
            '    color-text="font-c-global"\n    disable-padding="">\n</ppn-help>' % info)


def render_correlati(b):
    title = b.get("title", "I numeri verde di altri fornitori")
    cards = []
    for c in b["cards"]:
        cards.append(
            '    <div class="custom-card-wrapper" style="flex: 1 0 240px; max-width: 300px; '
            'display: flex; flex-direction: column;">\n'
            '      <ppn-deal rate="0" price="" img-src="%s" title-main="" subtitle="" '
            'cta-left-color="secondary-reverse" cta-left-text="%s" cta-left-href="%s" '
            'cta-right-color="secondary-reverse" cta-right-text="Scopri di più" '
            'style="width: 100%%; height: 100%%; flex-grow: 1;"></ppn-deal>\n    </div>'
            % (c.get("logo", ""), html.escape(c["anchor"]), c["href"]))
    return ('<h2 id="articoli-correlati" style="margin-top: 30px; margin-bottom: 15px;">%s</h2>\n'
            '<style>\n  @media (max-width: 768px) {\n'
            '    .custom-container { flex-direction: column !important; align-items: center; }\n'
            '    .custom-card-wrapper { width: 100%% !important; flex: 1 0 auto !important; }\n  }\n</style>\n'
            '<div style="width: 100%%; overflow: hidden; position: relative; padding: 20px 0;">\n'
            '  <div class="custom-container" style="display: flex; flex-direction: row; '
            'flex-wrap: wrap; gap: 20px; padding: 12px 20px 20px 20px; box-sizing: border-box; '
            'justify-content: center;">\n%s\n  </div>\n</div>') % (title, "\n".join(cards))


def render_heatmap(b):
    f = b["prefix"]
    giorni = b["giorni"]
    fasce = b["fasce"]
    grid = b["grid"]
    # desktop
    ths = "".join('<th style="padding: 14px; color:#ffffff; border-radius: 5px;">%s</th>' % g for g in giorni)
    drows = []
    for i, fascia in enumerate(fasce):
        cells = ['<td style="padding: 12px; background: #fff; border-radius: 5px; '
                 'box-shadow: 0 2px 4px rgba(0,0,0,0.03); color: #5A52FF;">%s</td>' % fascia]
        for code in grid[i]:
            bg, color, label, _ = HM[code]
            extra = " color: %s;" % color if color else ""
            cells.append('<td style="background-color: %s; padding: 12px; border-radius: 5px;%s">%s</td>'
                         % (bg, extra, label))
        drows.append("        <tr>%s</tr>" % "".join(cells))
    desktop = ('  <div class="%s-desktop-table" style="overflow-x: auto;">\n'
               '    <table border="0" style="width: 100%%; border-collapse: separate; '
               'border-spacing: 8px; text-align: center; margin-bottom: 0;">\n'
               '      <thead>\n        <tr style="font-size: 17px; color:#ffffff; background-color: #5A52FF;">\n'
               '          <th style="padding: 14px; color:#ffffff; border-radius: 5px; font-weight: 800; '
               'text-transform: uppercase;">Fascia</th>%s\n        </tr>\n      </thead>\n'
               '      <tbody style="font-size: 14px; font-weight: 600; color: #444;">\n%s\n'
               '      </tbody>\n    </table>\n  </div>') % (f, ths, "\n".join(drows))
    # mobile
    inputs = "\n".join('    <input class="%s-tabs-inputs" id="%s-tab-%d" type="radio"%s name="%s-tabs" />'
                       % (f, f, j, (' checked' if j == 0 else ''), f) for j in range(len(giorni)))
    labels = "\n".join('      <label class="%s-day-tab" for="%s-tab-%d">%s.</label>' % (f, f, j, giorni[j])
                       for j in range(len(giorni)))
    panels = []
    for j, g in enumerate(giorni):
        col = [grid[i][j] for i in range(len(fasce))]
        if all(c == "na" for c in col):
            rows_html = ('      <div class="%s-slot-row lvl-na"><span class="%s-slot-time">'
                         'Tutto il giorno</span><span class="%s-slot-label">Chiuso</span></div>' % (f, f, f))
        else:
            rr = []
            for i, fascia in enumerate(col):
                _, _, label, cls = HM[col[i]]
                rr.append('      <div class="%s-slot-row %s"><span class="%s-slot-time">%s</span>'
                          '<span class="%s-slot-label">%s</span></div>' % (f, cls, f, fasce[i], f, label))
            rows_html = "\n".join(rr)
        panels.append('    <div class="%s-day-panel %s-panel-%d">\n%s\n    </div>' % (f, f, j, rows_html))
    legend = ('    <div class="%s-mobile-legend">\n'
              '      <span class="%s-m-chip lvl-good">Ottimale</span>\n'
              '      <span class="%s-m-chip lvl-bad">Moderata</span>\n'
              '      <span class="%s-m-chip lvl-mid">Dubbia</span>\n'
              '      <span class="%s-m-chip lvl-na">Chiuso</span>\n    </div>') % (f, f, f, f, f)
    mobile = ('  <div class="%s-mobile-card">\n%s\n    <div class="%s-day-tabs">\n%s\n    </div>\n%s\n%s\n  </div>'
              % (f, inputs, f, labels, "\n".join(panels), legend))
    # style
    sel_tabs = ",\n".join('#%s-tab-%d:checked ~ .%s-day-tabs label[for="%s-tab-%d"]' % (f, j, f, f, j)
                          for j in range(len(giorni)))
    sel_pan = ",\n".join('#%s-tab-%d:checked ~ .%s-panel-%d' % (f, j, f, j) for j in range(len(giorni)))
    style = ('<style>\n'
             '.%s-mobile-card { display: none; }\n'
             '@media (max-width: 767px) {\n  .%s-desktop-table { display: none; }\n'
             '  .%s-mobile-card { display: block; }\n}\n'
             '.%s-tabs-inputs { display: none; }\n'
             '.%s-day-tabs { display: flex; justify-content: space-between; background: #eee; '
             'padding: 5px; border-radius: 8px; margin-bottom: 15px; }\n'
             '.%s-day-tab { flex: 1; text-align: center; padding: 8px 0; font-size: 12px; '
             'font-weight: bold; cursor: pointer; border-radius: 6px; color: #555; }\n'
             '%s { background: #5A52FF; color: white; }\n'
             '.%s-day-panel { display: none; padding: 10px 0; }\n'
             '%s { display: block; }\n'
             '.%s-slot-row { display: flex; justify-content: space-between; padding: 12px; '
             'margin-bottom: 8px; border-radius: 6px; font-weight: bold; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }\n'
             '.%s-slot-time { color: #333; }\n'
             '.lvl-good { background-color: #CCFFCC; color: #006600; }\n'
             '.lvl-bad  { background-color: #FFCCCC; color: #660000; }\n'
             '.lvl-mid  { background-color: #FFFFCC; color: #666600; }\n'
             '.lvl-na   { background-color: #C5C2C5; color: #555; }\n'
             '.%s-mobile-legend { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; '
             'margin-top: 15px; padding-top: 15px; border-top: 1px solid #eee; }\n'
             '.%s-m-chip { padding: 4px 10px; border-radius: 20px; font-size: 11px; font-weight: bold; '
             'text-transform: uppercase; }\n</style>') % (
                 f, f, f, f, f, f, sel_tabs, f, sel_pan, f, f, f, f)
    wrapper = ('<div class="wrapper-tabella-%s" style="clear: both; margin: 20px 0; padding: 20px; '
               'background-color: #FCFCFC; border: 1px solid #eee; border-radius: 12px; display: block; '
               'font-family: \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif;">\n\n%s\n\n%s\n</div>'
               % (f, desktop, mobile))
    return wrapper + "\n\n" + style


def render_block(b):
    t = b["t"]
    if t == "h2":
        return "<h2>%s</h2>" % b["text"]
    if t == "h3":
        return "<h3>%s</h3>" % b["text"]
    if t == "p":
        return "<p>%s</p>" % b["html"]
    if t == "notabene":
        return render_notabene(b)
    if t == "table":
        return render_table(b)
    if t == "heatmap":
        return render_heatmap(b)
    if t == "help":
        return render_help(b)
    if t == "correlati":
        return render_correlati(b)
    if t == "raw":
        return b["value"]
    if t == "cta":
        return None  # gestito a parte (serve lo slug)
    raise ValueError("Tipo blocco sconosciuto: %r" % t)


REQUIRED = ["fornitore", "slug", "url_madre", "h1", "intro_html", "blocks"]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    spec_path = sys.argv[1]
    out_dir = None
    if "--out" in sys.argv:
        out_dir = sys.argv[sys.argv.index("--out") + 1]
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)

    missing = [k for k in REQUIRED if not spec.get(k)]
    if missing:
        print("ERRORE: campi obbligatori mancanti nello spec: %s" % ", ".join(missing))
        sys.exit(2)

    slug = spec["slug"]
    if out_dir is None:
        # cartella output sotto la root della skill (parent di scripts/), non dello spec
        skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out_dir = os.path.join(skill_root, "output", "%s-numero-verde" % slug)
    os.makedirs(out_dir, exist_ok=True)

    # intro
    intro = "<ppn-intro>%s</ppn-intro>\n\n%s\n" % (spec["intro_html"], cta_pair(slug))

    # body
    parts = ["$IT_NRJ0_no_foto_menu_mobile$"]
    for b in spec["blocks"]:
        if b.get("t") == "cta":
            parts.append(cta_pair(slug))
        else:
            parts.append(render_block(b))
    parts.append("$IT_AI_disclaimer$")
    body = "\n\n".join(parts) + "\n"

    p_intro = os.path.join(out_dir, "codice_intro.html")
    p_body = os.path.join(out_dir, "codice_testo.html")
    with open(p_intro, "w", encoding="utf-8") as fh:
        fh.write(intro)
    with open(p_body, "w", encoding="utf-8") as fh:
        fh.write(body)

    print("OK -> %s" % out_dir)
    print("  codice_intro.html, codice_testo.html")
    print("\n>>> DA METTERE NEL WP (non in HTML):")
    print("  H1 / titolo:  %s" % spec["h1"])
    if spec.get("seo_title"):
        print("  SEO title:    %s" % spec["seo_title"])


if __name__ == "__main__":
    main()
