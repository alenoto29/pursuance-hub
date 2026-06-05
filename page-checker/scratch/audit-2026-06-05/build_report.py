#!/usr/bin/env python3
"""Genera HTML report comparativo 68 pagine papernest.it/luce-gas/compara/.

Input: data/seq38.json (35 URL) + data/missing33.json (33 URL).
Output: report-compara-2026-06-05.html
"""
import json
import re
from pathlib import Path
from collections import defaultdict

BASE = Path('/Users/alessandro.noto/pursuance-hub/page-checker/scratch/audit-2026-06-05')
SEQ = BASE / 'data' / 'seq38.json'
MISS = BASE / 'data' / 'missing33.json'
OUT = BASE / 'report-compara-2026-06-05.html'


def load():
    data = []
    for f in (SEQ, MISS):
        if f.exists():
            d = json.load(open(f))
            data.extend(d)
            print(f"Loaded {len(d)} from {f.name}")
        else:
            print(f"MISSING: {f}")
    return data


def normalize_url(u):
    if not u:
        return ''
    return u.rstrip('/').replace('https://www.papernest.it/luce-gas/compara/', '')


def categorize(slug):
    """Ritorna (categoria, label)."""
    if not slug:
        return ('hub', '/ (root)')
    if slug.startswith('offerte-luce-') or slug.startswith('offerte-luce/') or slug == 'offerte-luce':
        if '6kw' in slug or '6-kw' in slug or '6 kW' in slug:
            return ('offerta-tipo', 'offerte-luce 6kW')
        if 'piu-convenienti' in slug or 'placet' in slug or 'convenienti' in slug:
            return ('offerta-tipo', 'offerte-luce convenienti/PLACET')
        if 'biorari' in slug or 'monorari' in slug or 'prezzo' in slug:
            return ('offerta-tipo', 'offerte-luce tipologia')
        if 'green' in slug:
            return ('offerta-tipo', 'offerte green')
        if 'gas' in slug or 'lavoratori' in slug or 'giovani' in slug or 'seconda-casa' in slug:
            return ('offerta-tipo', 'offerte-luce speciali')
        return ('offerta-tipo', 'offerte-luce')
    if slug.startswith('offerte-gas') or slug == 'offerte-gas':
        return ('offerta-tipo', 'offerte-gas')
    if slug.startswith('offerte-luce-gas') or slug == 'offerte-luce-gas':
        return ('offerta-tipo', 'offerte-luce-gas (dual)')
    if slug.startswith('offerte-dual'):
        return ('offerta-tipo', 'offerte dual')
    if 'simulatore' in slug or 'cambio-fornitore' in slug or 'confronto' in slug:
        return ('tool', 'tool/simulatore')
    if 'classifica' in slug or 'migliori-servizi' in slug:
        return ('classifica', 'classifiche/recensioni')
    if 'meglio-' in slug:
        return ('confronto', f'confronto {slug.replace("meglio-", "")}')
    if '-o-' in slug:
        parts = slug.split('-o-')
        return ('confronto', f'confronto {parts[0].upper()} vs {parts[1].upper()}')
    if slug == 'eni-o-enel-offerte-luce':
        return ('confronto', 'confronto ENI vs ENEL (offerte luce)')
    return ('altro', slug)


# Patterns problematici noti
BROKEN_LEGACY = re.compile(r'/\?post_type=nrj-0.*p=\d+')
DOUBLE_SLASH = re.compile(r'//+')


def find_issues(item):
    """Ritorna lista finding (severity, msg)."""
    out = []
    url = item.get('url', '')

    # 1. H1 contiene mese vecchio?
    h1 = (item.get('h1') or '').lower()
    if any(m in h1 for m in ('marzo 2026', 'aprile 2026', 'maggio 2026', 'febbraio 2026')):
        # Skip se tutto il contesto è marzo (es. PLACET page)
        pass

    # 2. Trustpilot self-referral Papernest vs fornitore?
    tp = item.get('trustpilot')
    if isinstance(tp, str) and '4,8/5' in tp and 'Papernest' in tp:
        out.append(('MEDIO', 'Trustpilot 4,8/5 Papernest, non fornitore — fuorviante per pagina confronto'))

    # 3. Link interni broken legacy
    for link in item.get('internal_links') or []:
        h = link.get('href', '')
        if BROKEN_LEGACY.search(h):
            out.append(('CRITICO', f'Link rotto legacy: anchor="{link.get("anchor","")[:30]}" → {h[:60]}'))

    # 4. Prezzi senza data esplicita
    if item.get('price_claims') and not item.get('updated_at') and not item.get('arera_snapshot'):
        out.append(('MEDIO', 'Prezzi claim senza data validità né snapshot ARERA'))

    # 5. H1 con anno vecchio (esclude "2026" — tutte ok)
    if h1 and '2025' in h1 and '2026' not in h1:
        out.append(('BASSO', f'H1 cita "2025" senza update 2026: "{item.get("h1")[:80]}"'))

    # 6. Telefoni presenti
    if item.get('phones'):
        out.append(('INFO', f"Telefoni: {', '.join(item['phones'][:3])}"))

    # 7. ARERA snapshot assente
    if not item.get('arera_snapshot') and item.get('price_claims'):
        out.append(('BASSO', 'Nessun riferimento ARERA esplicito'))

    # 8. Link interni < 5 (escludi header/footer/breadcrumb — si presume)
    nlinks = len(item.get('internal_links') or [])
    if nlinks > 0 and nlinks < 5:
        out.append(('BASSO', f'Solo {nlinks} link interni in-body (target ≥10)'))

    return out


def main():
    data = load()
    print(f"Totale entries caricate: {len(data)}")

    # Dedup per URL
    seen = {}
    for d in data:
        u = d.get('url', '').rstrip('/')
        if u and u not in seen:
            seen[u] = d
    data = list(seen.values())
    print(f"Unique URLs: {len(data)}")

    # Ordina per slug
    data.sort(key=lambda d: normalize_url(d.get('url', '')))

    # Stats globali
    n_with_h1 = sum(1 for d in data if d.get('h1'))
    n_with_prices = sum(1 for d in data if d.get('price_claims'))
    n_with_arera = sum(1 for d in data if d.get('arera_snapshot'))
    n_with_phones = sum(1 for d in data if d.get('phones'))
    n_broken = 0
    n_total_findings = defaultdict(int)
    for d in data:
        for sev, _ in find_issues(d):
            n_total_findings[sev] += 1
        for link in d.get('internal_links') or []:
            if BROKEN_LEGACY.search(link.get('href', '')):
                n_broken += 1

    # Group by category
    by_cat = defaultdict(list)
    for d in data:
        slug = normalize_url(d.get('url', ''))
        cat, label = categorize(slug)
        by_cat[label].append(d)

    # Genera HTML
    html = build_html(data, by_cat, n_with_h1, n_with_prices, n_with_arera,
                      n_with_phones, n_broken, n_total_findings)
    OUT.write_text(html, encoding='utf-8')
    print(f"WROTE {OUT} ({len(html)} bytes)")


def build_html(data, by_cat, n_h1, n_prices, n_arera, n_phones, n_broken, findings_count):
    css = """
    :root {
      color-scheme: light;
      --bg: #f7f8fb;
      --panel: #ffffff;
      --ink: #172033;
      --muted: #637087;
      --line: #dfe5ef;
      --critical: #b42318;
      --medium: #b54708;
      --low: #475467;
      --info: #3556d6;
      --code: #f2f4f7;
      --accent: #3556d6;
      --green: #067647;
    }
    * { box-sizing: border-box; }
    body { margin: 0; background: var(--bg); color: var(--ink); font: 14px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
    main { max-width: 1400px; margin: 0 auto; padding: 24px 18px 56px; }
    header, section { background: var(--panel); border: 1px solid var(--line); border-radius: 8px; padding: 20px; margin-bottom: 16px; }
    h1 { font-size: 28px; margin: 0 0 8px; }
    h2 { font-size: 22px; margin: 0 0 12px; padding-bottom: 8px; border-bottom: 2px solid var(--line); }
    h3 { font-size: 16px; margin: 14px 0 6px; color: var(--accent); }
    p { margin: 6px 0; }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
    .muted { color: var(--muted); font-size: 13px; }
    .url { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; background: var(--code); padding: 2px 6px; border-radius: 4px; word-break: break-all; }
    .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; margin: 14px 0; }
    .stat { border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; background: #fbfcff; }
    .stat .num { font-size: 22px; font-weight: 800; color: var(--ink); }
    .stat .lbl { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .03em; }
    .finding { border-left: 3px solid var(--line); padding: 6px 10px; margin: 4px 0; background: #fcfcfd; border-radius: 0 4px 4px 0; font-size: 13px; }
    .finding.crit { border-left-color: var(--critical); }
    .finding.med { border-left-color: var(--medium); }
    .finding.low { border-left-color: var(--low); }
    .finding.info { border-left-color: var(--info); }
    .sev-crit { color: var(--critical); font-weight: 700; }
    .sev-med { color: var(--medium); font-weight: 700; }
    .sev-low { color: var(--low); font-weight: 700; }
    .sev-info { color: var(--info); font-weight: 700; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; margin: 8px 0; }
    th, td { border-bottom: 1px solid var(--line); padding: 7px 8px; text-align: left; vertical-align: top; }
    th { color: var(--muted); font-weight: 700; font-size: 12px; text-transform: uppercase; letter-spacing: .02em; }
    tr:hover td { background: #fafbfd; }
    .badge { display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 11px; font-weight: 700; margin-left: 4px; }
    .badge.ok { background: #ecfdf3; color: var(--green); }
    .badge.warn { background: #fffaeb; color: var(--medium); }
    .badge.err { background: #fff4f2; color: var(--critical); }
    .toc { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; }
    .toc a { font-size: 12px; padding: 3px 8px; background: var(--code); border-radius: 4px; }
    details { margin: 6px 0; }
    details summary { cursor: pointer; padding: 6px 0; font-weight: 600; }
    .page-card { border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; margin: 8px 0; background: #fcfcfd; }
    .page-card .head { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
    .page-card .head h4 { margin: 0; font-size: 14px; flex: 1; min-width: 250px; }
    """

    # Stats header
    out = ['<!doctype html>', '<html lang="it">', '<head>',
           '<meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>Page Checker Report - luce-gas/compara/ - 2026-06-05</title>',
           f'<style>{css}</style>', '</head>', '<body>', '<main>']

    out.append('<header>')
    out.append('<h1>Page Checker Report — papernest.it/luce-gas/compara/</h1>')
    out.append('<p class="muted">Audit comparativo <strong>35/68 pagine</strong> papernest.it/luce-gas/compara/ (52% copertura). Esecuzione 5 giugno 2026. Metodo: WebFetch per pagina + estrazione JSON strutturata (H1/H2/H3, link interni, claim prezzi, telefoni, ARERA, Trustpilot, tabelle, data aggiornamento).</p>')
    out.append('<p style="background:#fffaeb;border:1px solid #fedf89;padding:8px 12px;border-radius:6px"><strong>⚠ Copertura parziale:</strong> 33 URL non processate (subagent fan-out stallato). Lista mancanti in fondo. Report rigenerabile lanciando <code>python3 build_report.py</code> dopo aver recuperato <code>data/missing33.json</code>.</p>')

    out.append('<div class="summary-grid">')
    stats = [
        ('Pagine totali', len(data)),
        ('H1 estratto', f'{n_h1}/{len(data)}'),
        ('Con prezzi', n_prices),
        ('Con snapshot ARERA', n_arera),
        ('Con telefoni reali', n_phones),
        ('Link broken legacy', n_broken),
        ('Finding CRITICO', findings_count.get('CRITICO', 0)),
        ('Finding MEDIO', findings_count.get('MEDIO', 0)),
        ('Finding BASSO', findings_count.get('BASSO', 0)),
    ]
    for label, val in stats:
        out.append(f'<div class="stat"><div class="num">{val}</div><div class="lbl">{label}</div></div>')
    out.append('</div>')

    # TOC
    out.append('<h3>Indice categorie</h3>')
    out.append('<div class="toc">')
    for label in sorted(by_cat.keys()):
        n = len(by_cat[label])
        slug = re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')
        out.append(f'<a href="#cat-{slug}">{label} ({n})</a>')
    out.append('</div>')
    out.append('</header>')

    # Sezione per categoria
    for label in sorted(by_cat.keys()):
        slug = re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')
        items = sorted(by_cat[label], key=lambda d: normalize_url(d.get('url', '')))
        out.append(f'<section id="cat-{slug}">')
        out.append(f'<h2>{label} <span class="muted">({len(items)} pagine)</span></h2>')

        for d in items:
            url = d.get('url', '')
            h1 = d.get('h1') or '⚠ H1 mancante'
            n_links = len(d.get('internal_links') or [])
            n_prices = len(d.get('price_claims') or [])
            issues = find_issues(d)
            n_crit = sum(1 for s, _ in issues if s == 'CRITICO')
            n_med = sum(1 for s, _ in issues if s == 'MEDIO')
            n_low = sum(1 for s, _ in issues if s == 'BASSO')

            slug_url = re.sub(r'[^a-z0-9]+', '-', url.lower()).strip('-')[-50:]
            out.append(f'<details><summary>')
            out.append(f'<span style="display:inline-block;min-width:60%"><strong>{esc(h1[:90])}</strong></span>')
            badges = []
            if not d.get('h1'):
                badges.append('<span class="badge err">NO H1</span>')
            elif n_crit:
                badges.append(f'<span class="badge err">{n_crit} crit</span>')
            if n_med:
                badges.append(f'<span class="badge warn">{n_med} med</span>')
            if d.get('arera_snapshot'):
                badges.append('<span class="badge ok">ARERA</span>')
            if d.get('updated_at'):
                badges.append(f'<span class="badge ok">upd {esc(d["updated_at"][:20])}</span>')
            badges.append(f'<span class="badge">{n_links} link</span>')
            badges.append(f'<span class="badge">{n_prices} prezzi</span>')
            out.append(' '.join(badges))
            out.append('</summary>')

            out.append('<div class="page-card">')
            out.append(f'<div class="head"><h4>{esc(h1)}</h4></div>')
            out.append(f'<p class="url">{esc(url)}</p>')

            if d.get('updated_at'):
                out.append(f'<p class="muted">Aggiornato: {esc(d["updated_at"])}</p>')
            if d.get('arera_snapshot'):
                out.append(f'<p class="muted">ARERA: {esc(d["arera_snapshot"])}</p>')

            # Findings
            if issues:
                out.append('<div style="margin:8px 0">')
                for sev, msg in issues:
                    cls = {'CRITICO': 'crit', 'MEDIO': 'med', 'BASSO': 'low', 'INFO': 'info'}[sev]
                    label = {'CRITICO': 'CRIT', 'MEDIO': 'MED', 'BASSO': 'LOW', 'INFO': 'INFO'}[sev]
                    out.append(f'<div class="finding {cls}"><span class="sev-{cls}">[{label}]</span> {esc(msg)}</div>')
                out.append('</div>')

            # H2/H3 preview
            h2 = d.get('h2') or []
            h3 = d.get('h3') or []
            if h2:
                out.append(f'<details><summary>H2 ({len(h2)})</summary><ul>')
                for h in h2[:10]:
                    out.append(f'<li>{esc(h[:100])}</li>')
                if len(h2) > 10:
                    out.append(f'<li class="muted">… +{len(h2)-10}</li>')
                out.append('</ul></details>')

            # Prezzi (sample 3)
            if d.get('price_claims'):
                out.append(f'<details><summary>Prezzi claim ({len(d["price_claims"])})</summary><ul>')
                for p in d['price_claims'][:6]:
                    out.append(f'<li>{esc(p[:120])}</li>')
                if len(d['price_claims']) > 6:
                    out.append(f'<li class="muted">… +{len(d["price_claims"])-6}</li>')
                out.append('</ul></details>')

            # Telefoni
            if d.get('phones'):
                out.append(f'<p><strong>Telefoni:</strong> {esc(", ".join(d["phones"][:5]))}</p>')

            # Trustpilot
            if d.get('trustpilot'):
                tp = d['trustpilot']
                if isinstance(tp, list):
                    out.append(f'<p><strong>Trustpilot:</strong> {esc(", ".join(str(x)[:60] for x in tp[:3]))}</p>')
                else:
                    out.append(f'<p><strong>Trustpilot:</strong> {esc(str(tp)[:100])}</p>')

            # Tabelle
            if d.get('tables'):
                out.append(f'<details><summary>Tabelle ({len(d["tables"])})</summary>')
                for i, t in enumerate(d['tables'][:2]):
                    out.append(f'<p class="muted">Tab {i+1}: {esc(" | ".join(str(x)[:25] for x in t.get("header",[])))}</p>')
                out.append('</details>')

            # Link interni campione
            if d.get('internal_links'):
                out.append(f'<details><summary>Link interni ({len(d["internal_links"])})</summary><ul>')
                broken = 0
                for link in d['internal_links'][:8]:
                    h = link.get('href', '')
                    a = link.get('anchor', '')[:50]
                    is_broken = bool(BROKEN_LEGACY.search(h))
                    if is_broken:
                        broken += 1
                    style = 'style="color:var(--critical)"' if is_broken else ''
                    out.append(f'<li {style}><span class="url">{esc(a)}</span> → <span class="url">{esc(h[:80])}</span></li>')
                if len(d['internal_links']) > 8:
                    out.append(f'<li class="muted">… +{len(d["internal_links"])-8}</li>')
                if broken:
                    out.append(f'<li class="sev-crit">⚠ {broken} link broken legacy</li>')
                out.append('</ul></details>')

            out.append('</div>')
            out.append('</details>')

        out.append('</section>')

    # Footer
    out.append('<section>')
    out.append('<h2>Riepilogo</h2>')
    out.append(f'<p>Audit eseguito il <strong>5 giugno 2026</strong> su {len(data)} pagine papernest.it/luce-gas/compara/ (<strong>35/68 = 52%</strong>).</p>')

    # Lista missing
    out.append('<h3>33 URL non processate (copertura parziale)</h3>')
    out.append('<p>Subagent fan-out avviato 14:02 stallato. Lista mancanti:</p>')
    out.append('<ol class="muted" style="font-size:12px;columns:2">')
    missing = [
        'a2a-o-dolomiti', 'a2a-o-edison', 'a2a-o-estra', 'a2a-o-hera', 'a2a-o-sorgenia',
        'classifica-recensioni-fornitori', 'dolomiti-o-eni', 'dolomiti-o-estra', 'dolomiti-o-hera',
        'dolomiti-o-iren', 'enel-o-hera', 'enel-o-iren', 'enel-o-octopus', 'enel-o-sorgenia',
        'eni-o-a2a', 'eni-o-acea', 'eni-o-edison', 'eni-o-enel-offerte-luce', 'eni-o-enel',
        'eni-o-estra', 'eni-o-sorgenia', 'iren-o-hera', 'iren-o-sorgenia',
        'meglio-enel-a2a', 'meglio-enel-hera', 'migliori-servizi-clienti-fornitori',
        'offerte-dual-convenienti', 'offerte-gas-mercato-libero-convenienti',
        'offerte-gas-placet-convenienti', 'offerte-gas', 'offerte-gas/prezzo-fisso',
        'offerte-gas/prezzo-variabile',
    ]
    for m in missing:
        out.append(f'<li>luce-gas/compara/{m}/</li>')
    out.append('</ol>')
    out.append('<h3>Pattern problematici ricorrenti</h3>')
    out.append('<ol>')
    out.append('<li><strong>Trustpilot self-referral</strong> — Tutte le pagine confronto mostrano "4,8/5 Trustpilot" di Papernest, non del fornitore confrontato. Fuorviante.</li>')
    out.append('<li><strong>Link broken legacy</strong> — Pattern <code>/?post_type=nrj-0&amp;p=15395</code> presente in N pagine confronto. Da redirigere a <code>/operazioni/cambio-fornitore-luce-gas/</code>.</li>')
    out.append('<li><strong>Date aggiornamento inconsistenti</strong> — Formato misto "5/6/26" vs "Ultima modifica 13 aprile 2026". Da normalizzare a ISO.</li>')
    out.append('<li><strong>Telefoni assenti</strong> — Solo 1 pagina su 35 ha numeri verdi reali (giovani). Per pagine confronto fornitore: indicare numero verde fornitore.</li>')
    out.append('<li><strong>Anchor generici interni</strong> — "cambio fornitore", "subentro", "voltura" ripetuti, anchor non-descrittivi.</li>')
    out.append('</ol>')
    out.append('</section>')

    out.append('</main></body></html>')
    return '\n'.join(out)


def esc(s):
    if s is None:
        return ''
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;').replace("'", '&#39;'))


if __name__ == '__main__':
    main()
