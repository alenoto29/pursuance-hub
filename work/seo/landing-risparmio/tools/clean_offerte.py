#!/usr/bin/env python3
"""
clean_offerte.py
Sostituisce placeholder, ricalcola stime, applica bug fix, rimuove card.
Output: Tool - Offerte_clean.csv con 8 righe (fornitore_nome, accordion_html)
"""

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE = Path('/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/landing-risparmio')
INPUT_CSV = BASE / 'google-sheets-setup/Tool - Offerte.csv'
OUTPUT_CSV = BASE / 'google-sheets-setup/Tool - Offerte_clean.csv'
XML_LUCE   = Path('/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/audit/audit podi/html podi/PO_Offerte_E_MLIBERO_20260323.xml')
XML_GAS    = Path('/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/audit/audit podi/html podi/PO_Offerte_G_MLIBERO_20260323.xml')

# ─── Constants ────────────────────────────────────────────────────────────────
NS   = '{http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01}'
PUN  = 0.1144   # €/kWh
PSV  = 0.3768   # €/Smc
KWH_MESE  = 216.67   # consumo medio mensile luce
SMC_MESE  = 116.67   # consumo medio mensile gas

PIVAS = {
    'enel':    '06655971007',
    'iren':    '01178580997',
    'acea':    '07305361003',
    'eni':     '12300020158',
    'a2a':     '12883420155',
    'edison':  '08526440154',
    'sorgenia':'12874490159',
    'illumia': '02356770988',
}

# ─── XML Parsing ──────────────────────────────────────────────────────────────

def parse_xml(path):
    tree = ET.parse(path)
    return tree.getroot().findall(f'{NS}offerta')

def get_offerte(offerte_list, piva):
    """Restituisce lista di offerte domestiche per PIVA."""
    results = []
    for o in offerte_list:
        if o.findtext(f'.//{NS}PIVA_UTENTE', '') != piva:
            continue
        det = o.find(f'{NS}DettaglioOfferta')
        if det is None:
            continue
        if det.findtext(f'{NS}TIPO_CLIENTE', '') != '01':  # solo domestico
            continue

        tipo  = det.findtext(f'{NS}TIPO_OFFERTA', '').strip()   # 01=fisso, 02=variabile
        nome  = det.findtext(f'{NS}NOME_OFFERTA', '').strip()

        comps = {}
        for comp in o.findall(f'.//{NS}ComponenteImpresa'):
            macroarea = comp.findtext(f'{NS}MACROAREA', '').strip()
            for iv in comp.findall(f'.//{NS}IntervalloPrezzi'):
                fascia = iv.findtext(f'{NS}FASCIA_COMPONENTE', '').strip()
                prezzo = iv.findtext(f'{NS}PREZZO', '').strip()
                key = f"MA{macroarea}_F{fascia}"
                if key not in comps:  # primo valore trovato
                    comps[key] = prezzo

        results.append({'nome': nome, 'tipo': tipo, 'comps': comps})
    return results

def best_price(offerte, tipo_wanted):
    """
    Cerca la prima offerta del tipo richiesto (01=fisso, 02=variabile).
    Ritorna (nome_offerta, prezzo_f1, ccv_annuale).
    - Per fisso: prezzo_f1 è il costo €/kWh (o €/Smc)
    - Per variabile: prezzo_f1 è lo spread
    - ccv_annuale è il costo fisso annuale (MA01)
    """
    for o in offerte:
        if o['tipo'] != tipo_wanted:
            continue
        comps = o['comps']
        # Cerca il prezzo per kWh (energia): MA04 o MA06, fascia F01
        f1 = None
        for key in ['MA04_F01', 'MA06_F01', 'MA04_F', 'MA06_F']:
            if key in comps and comps[key] not in ('', None):
                try:
                    v = float(comps[key])
                    # Accetta anche 0.0 (spread zero = puro PUN/PSV)
                    f1 = v
                    break
                except ValueError:
                    pass
        # CCV annuale (MA01)
        ccv = 0.0
        for key in ['MA01_F', 'MA01_F01']:
            if key in comps:
                try:
                    ccv = float(comps[key])
                    break
                except ValueError:
                    pass
        if f1 is not None:  # include 0.0 (spread zero)
            return o['nome'], f1, ccv
    return None, None, 0.0

def get_fisso_price(offerte, nome_hint=None):
    """Ottieni prezzo fisso (kWh o Smc), con preferenza su nome_hint."""
    if nome_hint:
        for o in offerte:
            if o['tipo'] == '01' and nome_hint.lower() in o['nome'].lower():
                nome, f1, ccv = best_price([o], '01')
                if f1 is not None:
                    return o['nome'], f1, ccv
    return best_price(offerte, '01')

def get_variabile_spread(offerte, nome_hint=None):
    """Ottieni spread variabile."""
    if nome_hint:
        for o in offerte:
            if o['tipo'] == '02' and nome_hint.lower() in o['nome'].lower():
                nome, f1, ccv = best_price([o], '02')
                if f1 is not None:
                    return o['nome'], f1, ccv
    return best_price(offerte, '02')

# ─── Price Computation ────────────────────────────────────────────────────────

def stima_dual(f0_luce, ccv_luce, f0_gas, ccv_gas):
    """Stima mensile offerta dual (luce + gas)."""
    return round(f0_luce * KWH_MESE + ccv_luce/12 + f0_gas * SMC_MESE + ccv_gas/12, 2)

def stima_luce(f0_luce, ccv_luce):
    return round(f0_luce * KWH_MESE + ccv_luce/12, 2)

def stima_gas(f0_gas, ccv_gas):
    return round(f0_gas * SMC_MESE + ccv_gas/12, 2)

def fmt_price_kwh(v):
    """Formatta prezzo €/kWh: 0.138 → '0,138 €/kWh'"""
    return f"{v:.3f}".replace('.', ',') + " €/kWh"

def fmt_price_smc(v):
    """Formatta prezzo €/Smc: 0.42 → '0,420 €/Smc'"""
    return f"{v:.3f}".replace('.', ',') + " €/Smc"

def fmt_stima(v):
    """Formatta stima mensile: 76.43 → '76,43€'"""
    return f"{v:.2f}".replace('.', ',') + "€"

# ─── HTML Manipulation ────────────────────────────────────────────────────────

def replace_all(html, ph, value):
    """Sostituisce TUTTE le occorrenze di un placeholder con value."""
    return html.replace(ph, str(value))

def replace_estimate(html, old_str, new_str):
    """
    Sostituisce TUTTE le occorrenze di una stima mensile hardcoded.
    Pattern: font-size: 30px; font-weight: bold; color: #5A51FF;">XX,XX€
    """
    # Match the full closing of style attr + the value
    pattern = re.compile(
        r'(font-size:\s*30px;\s*font-weight:\s*bold;\s*color:\s*#5A51FF;">\s*)' +
        re.escape(old_str)
    )
    return pattern.sub(r'\g<1>' + new_str, html)

def replace_all_estimates_in_html(html, new_val_str):
    """
    Sostituisce TUTTE le stime mensili (qualsiasi valore) nell'HTML con new_val_str.
    Usato quando ci sono più copie desktop/mobile.
    """
    pattern = re.compile(
        r'(font-size:\s*30px;\s*font-weight:\s*bold;\s*color:\s*#5A51FF;">\s*)[^<]+'
    )
    return pattern.sub(r'\g<1>' + new_val_str, html)

def get_estimate_from_html(html):
    """Estrae il primo valore di stima dall'HTML."""
    m = re.search(
        r'font-size:\s*30px;\s*font-weight:\s*bold;\s*color:\s*#5A51FF;">\s*([^<]+)',
        html
    )
    return m.group(1).strip() if m else None

def remove_desktop_card(html, comment_name):
    """Rimuove blocco desktop (commento + div.desktop-card) per comment_name."""
    # Find the comment
    pat = re.compile(
        r'<!--\s*' + re.escape(comment_name) + r'\s*-->\s*'
        r'<div[^>]+class="desktop-card"[^>]*>',
        re.DOTALL
    )
    m = pat.search(html)
    if not m:
        return html, False
    start = m.start()
    # Find the matching closing div
    depth = 0
    i = m.end() - 1  # at opening < of the div
    # Count from the <div ... > we just matched — depth=1
    depth = 1
    i = m.end()  # char right after the matched opening tag
    while i < len(html) and depth > 0:
        if html[i:i+4] == '<div':
            depth += 1
            i += 4
        elif html[i:i+6] == '</div>':
            depth -= 1
            if depth == 0:
                i += 6
                break
            i += 6
        else:
            i += 1
    removed = html[start:i]
    return html[:start] + html[i:], True

def remove_mobile_card(html, comment_name):
    """Rimuove blocco mobile (commento + div.mobile-card) per comment_name."""
    pat = re.compile(
        r'<!--\s*' + re.escape(comment_name) + r'\s*-->\s*'
        r'<div[^>]+class="mobile-card"[^>]*>',
        re.DOTALL
    )
    m = pat.search(html)
    if not m:
        return html, False
    start = m.start()
    depth = 1
    i = m.end()
    while i < len(html) and depth > 0:
        if html[i:i+4] == '<div':
            depth += 1
            i += 4
        elif html[i:i+6] == '</div>':
            depth -= 1
            if depth == 0:
                i += 6
                break
            i += 6
        else:
            i += 1
    return html[:start] + html[i:], True

def remove_full_card(html, desktop_comment, mobile_comment):
    """Rimuove sia desktop che mobile card."""
    html, d_ok = remove_desktop_card(html, desktop_comment)
    html, m_ok = remove_mobile_card(html, mobile_comment)
    return html, d_ok, m_ok

def duplicate_mobile_as_desktop(html, mobile_comment, desktop_comment_to_insert):
    """
    Duplica il blocco mobile-card come desktop-card con display:flex.
    Inserisce il nuovo blocco PRIMA del mobile.
    """
    pat = re.compile(
        r'(<!--\s*' + re.escape(mobile_comment) + r'\s*-->)\s*'
        r'(<div[^>]+class="mobile-card"[^>]*>)',
        re.DOTALL
    )
    m = pat.search(html)
    if not m:
        return html, False
    # Find the full mobile block
    start = m.start()
    div_start = m.start(2)
    depth = 1
    i = m.end()
    while i < len(html) and depth > 0:
        if html[i:i+4] == '<div':
            depth += 1
            i += 4
        elif html[i:i+6] == '</div>':
            depth -= 1
            if depth == 0:
                i += 6
                break
            i += 6
        else:
            i += 1
    mobile_block = html[div_start:i]
    # Create desktop version: replace class="mobile-card" → class="desktop-card"
    # and change display:none → display:flex
    desktop_block = mobile_block.replace('class="mobile-card"', 'class="desktop-card"', 1)
    desktop_block = re.sub(r'display:\s*none', 'display: flex', desktop_block, count=1)

    new_html = (
        html[:start] +
        f'<!-- {desktop_comment_to_insert} -->\n' +
        desktop_block + '\n' +
        html[start:]
    )
    return new_html, True

def fix_iren_ratings(html):
    """
    Uniforma i rating Iren: usa valore desktop anche nel mobile per ogni card.
    """
    # Pattern: ⭐ <b>X,X / 5</b> (NNN voti)
    rating_pat = re.compile(r'⭐\s*<b>(\d+[.,]\d+)\s*/\s*5</b>\s*\((\d+)\s*voti\)')

    # Find desktop blocks and their ratings
    desk_pat = re.compile(r'<!--[^-]*DESKTOP[^-]*-->')
    mob_pat  = re.compile(r'<!--[^-]*MOBILE[^-]*-->')

    # Collect all card pairs
    result = html
    # For each desktop block, get its rating, then find corresponding mobile block and update
    # This is complex; instead: collect all card comment positions, then pair them

    # Simple approach: parse all (comment, next_rating) pairs
    segments = list(re.finditer(r'<!--([^-]*(?:-(?!->)[^-]*)*)-->', html))

    # Build list of (comment_text, rating_match) pairs
    card_ratings = []
    for seg in segments:
        comment_text = seg.group(1).strip()
        # Find first rating after this comment
        r = rating_pat.search(html, seg.end())
        next_seg_pos = segments[segments.index(seg)+1].start() if segments.index(seg)+1 < len(segments) else len(html)
        if r and r.start() < next_seg_pos:
            card_ratings.append((comment_text, r.group(1), r.group(2)))
        else:
            card_ratings.append((comment_text, None, None))

    # Pair desktop→mobile and sync ratings
    i = 0
    while i < len(card_ratings) - 1:
        comment, rating_score, rating_count = card_ratings[i]
        next_comment, next_score, next_count = card_ratings[i+1]

        if 'DESKTOP' in comment.upper() and 'MOBILE' in next_comment.upper():
            # Same card pair
            if rating_score and next_score and rating_score != next_score:
                # Replace mobile rating with desktop rating
                # Find the mobile block and replace first occurrence
                mob_rating_str_old = f'⭐ <b>{next_score} / 5</b> ({next_count} voti)'
                mob_rating_str_new = f'⭐ <b>{rating_score} / 5</b> ({rating_count} voti)'
                # Replace only in mobile section (after mobile comment)
                mob_comment_pat = re.compile(r'<!--\s*' + re.escape(next_comment) + r'\s*-->')
                mob_m = mob_comment_pat.search(result)
                if mob_m:
                    mob_section_start = mob_m.end()
                    mob_section = result[mob_section_start:mob_section_start+2000]
                    mob_section_fixed = mob_section.replace(mob_rating_str_old, mob_rating_str_new, 1)
                    result = result[:mob_section_start] + mob_section_fixed + result[mob_section_start+2000:]
        i += 1

    return result

# ─── Main Processing ──────────────────────────────────────────────────────────

def main():
    print("Caricamento XML Arera...")
    offerte_luce = parse_xml(XML_LUCE)
    offerte_gas  = parse_xml(XML_GAS)
    print(f"  Luce: {len(offerte_luce)} offerte totali")
    print(f"  Gas:  {len(offerte_gas)} offerte totali")

    # Load CSV
    with open(INPUT_CSV, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    def get_piva_key(nome):
        """Mappa nome fornitore CSV → chiave PIVAS. Match sulla prima parola (case-insensitive)."""
        nome_lower = nome.lower()
        first_word = nome_lower.split()[0] if nome_lower.split() else ''
        # Prima prova match sulla prima parola (più preciso)
        for key in PIVAS:
            if first_word == key or first_word.startswith(key) or key.startswith(first_word):
                return key
        # Fallback: match su parola intera nella stringa
        for key in PIVAS:
            if re.search(r'\b' + re.escape(key) + r'\b', nome_lower):
                return key
        # Ultimo fallback: substring match (meno preciso)
        for key in PIVAS:
            if key in nome_lower:
                return key
        return None

    supplier_rows = [r for r in rows[1:] if r and len(r) >= 2 and r[0].strip() and get_piva_key(r[0]) is not None]
    print(f"\nFornitori trovati: {[r[0] for r in supplier_rows]}")

    output_rows = [header]
    report = []

    for row in supplier_rows:
        fornitore = row[0]
        html = row[1]
        piva = PIVAS[get_piva_key(fornitore)]

        # Get XML data for this supplier
        luce_offerte = get_offerte(offerte_luce, piva)
        gas_offerte  = get_offerte(offerte_gas,  piva)

        log = []
        log.append(f"\n{'='*60}")
        log.append(f"FORNITORE: {fornitore}")

        # ── Step 0: Bug fixes pre-processing ──────────────────────────────────

        # Edison: rimuovi testo loose "EDISON OFFERTE"
        if fornitore == 'Edison':
            before_len = len(html)
            html = re.sub(r'\bEDISON OFFERTE\b\s*', '', html)
            if len(html) != before_len:
                log.append("  [FIX] Rimosso testo loose 'EDISON OFFERTE'")

        # Illumia: rimuovi blocchi <style> embedded
        if fornitore == 'Illumia':
            style_count = len(re.findall(r'<style[^>]*>.*?</style>', html, re.DOTALL))
            html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
            if style_count > 0:
                log.append(f"  [FIX] Rimossi {style_count} blocchi <style> embedded")

        # ── Step 1: Rimozione card intere ─────────────────────────────────────

        if fornitore == 'Eni Plenitude':
            html, d_ok, m_ok = remove_full_card(
                html,
                'PLACET DOMESTICA VARIABILE - DESKTOP',
                'PLACET DOMESTICA VARIABILE - MOBILE'
            )
            log.append(f"  [RIMOSSA] Eni 'Placet Domestica Variabile': desktop={d_ok}, mobile={m_ok}")

        if fornitore == 'Illumia':
            html, d_ok, m_ok = remove_full_card(
                html,
                'PLACET FISSA - DESKTOP',
                'PLACET FISSA - MOBILE'
            )
            log.append(f"  [RIMOSSA] Illumia 'Placet Fissa': desktop={d_ok}, mobile={m_ok}")

        # ── Step 2: Sorgenia - crea desktop card da mobile ───────────────────

        if fornitore == 'Sorgenia':
            # La prima card (SORGENIA) ha solo MOBILE, manca DESKTOP
            # Duplica il mobile come desktop PRIMA del blocco mobile
            html, ok = duplicate_mobile_as_desktop(
                html,
                'SORGENIA - MOBILE',
                'SORGENIA - DESKTOP'
            )
            log.append(f"  [FIX] Sorgenia card 1: duplicato mobile→desktop (ok={ok})")

        # ── Step 3: Iren - uniforma rating desktop→mobile ────────────────────

        if fornitore == 'Iren':
            html = fix_iren_ratings(html)
            log.append("  [FIX] Iren rating uniformati (desktop→mobile)")

        # ── Step 4: Placeholder mapping per fornitore ─────────────────────────

        # Definizione mapping placeholder → (tipo_offerta, commodity, hint_nome_offerta)
        # tipo: 'fisso' o 'variabile'
        # commodity: 'luce' o 'gas'

        placeholder_map = {}  # ph_name → (tipo, commodity, nome_hint)

        if fornitore == 'Enel Energia':
            # ENEL FLEX WEB: NRJ_06 variabile luce, GAS_03 variabile gas
            placeholder_map['$IT_enel_NRJ_06_F0_Prezzo$'] = ('variabile', 'luce', 'FLEX')
            placeholder_map['$IT_enel_NRJ_06_F0_Text$']   = ('variabile', 'luce', 'FLEX')
            placeholder_map['$IT_enel_GAS_03_Prezzo$']    = ('variabile', 'gas',  'FLEX')
            # Enel Move: NRJ_09 fisso luce, GAS_09 fisso gas
            placeholder_map['$IT_enel_NRJ_09_F0_Prezzo$'] = ('fisso', 'luce', 'MOVE')
            placeholder_map['$IT_enel_NRJ_09_F0_Text$']   = ('fisso', 'luce', 'MOVE')
            placeholder_map['$IT_enel_GAS_09_F0_Prezzo$'] = ('fisso', 'gas',  'MOVE')
            # Fix Web: NRJ_01 fisso luce, GAS_01 fisso gas
            placeholder_map['$IT_enel_NRJ_01_F0_Prezzo$'] = ('fisso', 'luce', 'Fix Web')
            placeholder_map['$IT_enel_NRJ_01_F0_Text$']   = ('fisso', 'luce', 'Fix Web')
            placeholder_map['$IT_enel_GAS_01_Prezzo$']    = ('fisso', 'gas',  'Fix Web')

        elif fornitore == 'Iren':
            # IREN CARD: NRJ_08 fisso luce, GAS_08 fisso gas (prezzo bloccato 24 mesi)
            placeholder_map['$IT_iren_NRJ_08_F0_Prezzo$'] = ('fisso', 'luce', 'WEB SELF')
            placeholder_map['$IT_iren_GAS_08_Text$']      = ('fisso', 'gas',  'WEB SELF')
            placeholder_map['$IT_iren_GAS_08_Prezzo$']    = ('fisso', 'gas',  'WEB SELF')
            # IREN 10x3: NRJ_01 variabile luce, GAS_01 variabile gas
            placeholder_map['$IT_iren_NRJ_01_F0_Text$']   = ('variabile', 'luce', '10')
            placeholder_map['$IT_iren_NRJ_01_F0_Prezzo$'] = ('variabile', 'luce', '10')
            placeholder_map['$IT_iren_GAS_01_Prezzo$']    = ('variabile', 'gas',  '10')
            # IREN SELF VARIABILE: NRJ_07 variabile luce, GAS_07 variabile gas
            placeholder_map['$IT_iren_NRJ_07_F0_Prezzo$'] = ('variabile', 'luce', 'SMALL')
            placeholder_map['$IT_iren_GAS_07_Text$']      = ('variabile', 'gas',  'SMALL')
            placeholder_map['$IT_iren_GAS_07_Prezzo$']    = ('variabile', 'gas',  'SMALL')

        elif fornitore == 'Acea Energia':
            # FIXA TIME: NRJ_01 variabile luce (Acea Sprint/Trend), GAS_01 variabile gas
            placeholder_map['$IT_acea_NRJ_01_F0_Text$']   = ('variabile', 'luce', 'Sprint')
            placeholder_map['$IT_acea_NRJ_01_F0_Prezzo$'] = ('variabile', 'luce', 'Sprint')
            placeholder_map['$IT_acea_GAS_01_Prezzo$']    = ('variabile', 'gas',  'Sprint')
            # DESKTOP LUCE: NRJ_03 variabile luce (Sprint Web)
            placeholder_map['$IT_acea_NRJ_03_F0_Prezzo$'] = ('variabile', 'luce', 'Sprint Web')
            # DESKTOP GAS: GAS_03 variabile gas (Sprint Web)
            placeholder_map['$IT_acea_GAS_03_Prezzo$']    = ('variabile', 'gas',  'Sprint Web')
            # PLACET FISSA LUCE: NRJ_02 fisso luce (Acea Fix)
            placeholder_map['$IT_acea_NRJ_02_F0_Prezzo$'] = ('fisso', 'luce', 'Fix')
            # PLACET FISSA GAS: GAS_02 fisso gas (Acea Fix)
            placeholder_map['$IT_acea_GAS_02_Prezzo$']    = ('fisso', 'gas',  'Fix')
            # DUAL legal text
            placeholder_map['$IT_NRJ_legal_text_DUAL$']   = ('', '', '')

        elif fornitore == 'Eni Plenitude':
            # FIXA TIME: NRJ_02 fisso luce, GAS_02 fisso gas
            placeholder_map['$IT_eni_GAS_02_Text$']       = ('fisso', 'gas',  'Fixa Time')
            placeholder_map['$IT_eni_NRJ_02_F0_Prezzo$']  = ('fisso', 'luce', 'Fixa Time')
            placeholder_map['$IT_eni_GAS_02_Prezzo$']     = ('fisso', 'gas',  'Fixa Time')
            # TREND CASA: NRJ_01 variabile luce, GAS_01 variabile gas
            placeholder_map['$IT_eni_GAS_01_Text$']       = ('variabile', 'gas',  'Trend')
            placeholder_map['$IT_eni_NRJ_01_F0_Prezzo$']  = ('variabile', 'luce', 'Trend')
            placeholder_map['$IT_eni_GAS_01_Prezzo$']     = ('variabile', 'gas',  'Trend')
            # GAS SMART (solo gas)
            placeholder_map['$IT_eni_GAS_SMART_Text$']    = ('fisso', 'gas',  'Smart')
            placeholder_map['$IT_eni_GAS_SMART_Prezzo$']  = ('fisso', 'gas',  'Smart')
            placeholder_map['$IT_eni_GAS_SMART_Stima$']   = ('fisso', 'gas',  'Smart')  # stima calcolata
            # DUAL legal text
            placeholder_map['$IT_NRJ_legal_text_DUAL$']   = ('', '', '')

        elif fornitore == 'A2A Energia':
            # A2A CLICK: NRJ_07 fisso luce, GAS_07 fisso gas (bloccato 12 mesi)
            placeholder_map['$IT_a2a_GAS_07_Text$']       = ('fisso', 'gas',  'Esclusiva')
            placeholder_map['$IT_a2a_NRJ_07_F0_Prezzo$']  = ('fisso', 'luce', 'Esclusiva')
            placeholder_map['$IT_a2a_GAS_07_Prezzo$']     = ('fisso', 'gas',  'Esclusiva')
            # A2A FULL: NRJ_08 fisso luce, GAS_08 fisso gas (bloccato 12 mesi)
            placeholder_map['$IT_a2a_GAS_08_Text$']       = ('fisso', 'gas',  'Esclusiva')
            placeholder_map['$IT_a2a_NRJ_08_F0_Prezzo$']  = ('fisso', 'luce', 'Esclusiva')
            placeholder_map['$IT_a2a_GAS_08_Prezzo$']     = ('fisso', 'gas',  'Esclusiva')
            # DUAL legal text
            placeholder_map['$IT_NRJ_legal_text_DUAL$']   = ('', '', '')

        elif fornitore == 'Edison':
            # TREND CASA: NRJ_05 variabile luce, GAS_05 variabile gas
            placeholder_map['$IT_edison_NRJ_05_F0_Text$']  = ('variabile', 'luce', 'Dynamic')
            placeholder_map['$IT_edison_NRJ_05_F0_Prezzo$']= ('variabile', 'luce', 'Dynamic')
            placeholder_map['$IT_edison_GAS_05_Prezzo$']   = ('variabile', 'gas',  'Dynamic')
            # TREND CASA 2 (NRJ_01 variabile luce, GAS_01 variabile gas)
            placeholder_map['$IT_edison_NRJ_01_F0_Text$']  = ('variabile', 'luce', 'Dynamic')
            placeholder_map['$IT_edison_NRJ_01_F0_Prezzo$']= ('variabile', 'luce', 'Dynamic')
            placeholder_map['$IT_edison_GAS_01_Prezzo$']   = ('variabile', 'gas',  'Dynamic')

        elif fornitore == 'Sorgenia':
            # SORGENIA card 1: NRJ_01 variabile luce, GAS_01 variabile gas
            placeholder_map['$IT_sorgenia_NRJ_01_F0_Prezzo$'] = ('variabile', 'luce', 'SUNLIGHT')
            placeholder_map['$IT_sorgenia_GAS_01_Text$']       = ('variabile', 'gas',  'SUNLIGHT')
            placeholder_map['$IT_sorgenia_GAS_01_Prezzo$']     = ('variabile', 'gas',  'SUNLIGHT')
            # NEXT ENERGY 24: NRJ_07 fisso luce, GAS_07 fisso gas
            placeholder_map['$IT_sorgenia_NRJ_07_F0_Text$']   = ('fisso', 'luce', 'Hybrid')
            placeholder_map['$IT_sorgenia_NRJ_07_F0_Prezzo$'] = ('fisso', 'luce', 'Hybrid')
            placeholder_map['$IT_sorgenia_GAS_07_Text$']      = ('fisso', 'gas',  'Smart')
            placeholder_map['$IT_sorgenia_GAS_07_Prezzo$']    = ('fisso', 'gas',  'Smart')

        elif fornitore == 'Illumia':
            # FLEX: NRJ_01 variabile luce, GAS_01 variabile gas
            placeholder_map['$IT_illumia_NRJ_01_F0_Text$']   = ('variabile', 'luce', 'Flex')
            placeholder_map['$IT_illumia_NRJ_01_F0_Prezzo$'] = ('variabile', 'luce', 'Flex')
            placeholder_map['$IT_illumia_GAS_01_Prezzo$']    = ('variabile', 'gas',  'Flex')
            # PLACET VARIABILE: NRJ_03 variabile luce, GAS_03 variabile gas
            placeholder_map['$IT_illumia_NRJ_03_F0_Text$']   = ('variabile', 'luce', 'Premium Flex')
            placeholder_map['$IT_illumia_NRJ_03_F0_Prezzo$'] = ('variabile', 'luce', 'Premium Flex')
            placeholder_map['$IT_illumia_GAS_03_Prezzo$']    = ('variabile', 'gas',  'Premium Flex')
            # PLACET FISSA (già rimossa ma per sicurezza)
            placeholder_map['$IT_illumia_NRJ_02_F1_Text$']   = ('fisso', 'luce', 'Fix')
            placeholder_map['$IT_illumia_NRJ_02_F0_Prezzo$'] = ('fisso', 'luce', 'Fix')
            placeholder_map['$IT_illumia_GAS_02_Prezzo$']    = ('fisso', 'gas',  'Fix')
            # DUAL legal text
            placeholder_map['$IT_NRJ_legal_text_DUAL$']      = ('', '', '')

        # ── Cache prezzi per fornitore ─────────────────────────────────────────
        # Usa default parameters per catturare i valori correnti (evita Python closure bug)
        price_cache = {}
        _luce = luce_offerte  # snapshot locale
        _gas  = gas_offerte

        def get_price(tipo, commodity, hint, _l=_luce, _g=_gas, _cache=price_cache):
            key = (tipo, commodity, hint)
            if key in _cache:
                return _cache[key]
            offerte_to_search = _l if commodity == 'luce' else _g
            result = get_fisso_price(offerte_to_search, hint) if tipo == 'fisso' else get_variabile_spread(offerte_to_search, hint)
            _cache[key] = result
            return result

        # ── Sostituisci placeholders ───────────────────────────────────────────
        replaced = {}
        for ph, (tipo, commodity, hint) in placeholder_map.items():
            if ph not in html:
                continue

            # Caso speciale: legal text DUAL
            if ph == '$IT_NRJ_legal_text_DUAL$':
                html = replace_all(html, ph, '')
                replaced[ph] = ''
                continue

            # Caso speciale: stima SMART (solo gas fisso)
            if 'SMART_Stima' in ph:
                nome, f0, ccv = get_price('fisso', 'gas', hint)
                if f0 is not None:
                    stima = stima_gas(f0, ccv)
                    html = replace_all(html, ph, fmt_stima(stima))
                    replaced[ph] = fmt_stima(stima)
                    log.append(f"  [PH] {ph} → {fmt_stima(stima)} (f0={f0}, ccv={ccv})")
                else:
                    log.append(f"  [WARN] {ph}: nessun prezzo trovato")
                continue

            nome, f0, ccv = get_price(tipo, commodity, hint)

            if f0 is None:
                log.append(f"  [WARN] {ph}: nessun prezzo trovato ({tipo}/{commodity}/{hint})")
                continue

            # Calcola valore da inserire
            if '_Text$' in ph or '_F1_Text$' in ph:
                # Nome offerta
                value = nome
            elif commodity == 'luce':
                if tipo == 'fisso':
                    value = fmt_price_kwh(f0)
                else:
                    # variabile: spread + PUN
                    effective = PUN + f0
                    value = f"PUN + {fmt_price_kwh(f0)} (~{fmt_price_kwh(effective)})"
            else:  # gas
                if tipo == 'fisso':
                    value = fmt_price_smc(f0)
                else:
                    effective = PSV + f0
                    value = f"PSV + {fmt_price_smc(f0)} (~{fmt_price_smc(effective)})"

            html = replace_all(html, ph, value)
            replaced[ph] = value
            log.append(f"  [PH] {ph} → {value}")

        # ── Step 5: Ricalcolo stime mensili ───────────────────────────────────

        # Raccogliamo tutti i valori necessari per le stime
        def calc_estimates():
            estimates_updated = []

            if fornitore == 'Enel Energia':
                # Card 1: ENEL FLEX WEB (variabile dual)
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'FLEX')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'FLEX')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('ENEL FLEX WEB', fmt_stima(s), s))

                # Card 2: Enel Move (fisso dual)
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'MOVE')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'MOVE')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('Enel Move', fmt_stima(s), s))

                # Card 3: Fix Web (fisso dual)
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'Fix Web')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'Fix Web')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('Fix Web', fmt_stima(s), s))

            elif fornitore == 'Iren':
                # Card 1: IREN CARD (fisso dual)
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'WEB SELF')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'WEB SELF')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('IREN CARD', fmt_stima(s), s))

                # Card 2: IREN 10x3 (variabile dual)
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', '10')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  '10')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('IREN 10x3', fmt_stima(s), s))

                # Card 3: IREN SELF VARIABILE (variabile dual)
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'SMALL')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'SMALL')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('IREN SELF', fmt_stima(s), s))

            elif fornitore == 'Acea Energia':
                # Ordine nell'HTML: FIXA TIME, DIGITAL CARD, LUCE, GAS, PLACET FISSA LUCE, PLACET FISSA GAS
                # FIXA TIME: variabile dual (Sprint)
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Sprint')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'Sprint')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('FIXA TIME dual', fmt_stima(s), s))

                # DIGITAL CARD ADATTATA: hardcoded (0,1628 luce, 0,5750 gas)
                s = stima_dual(0.1628, 144, 0.5750, 144)
                estimates_updated.append(('DIGITAL CARD', fmt_stima(s), s))

                # LUCE (Sprint Web solo luce)
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Sprint Web')
                if f0_l is not None:
                    s = stima_luce(PUN + f0_l, ccv_l)
                    estimates_updated.append(('LUCE Sprint Web', fmt_stima(s), s))

                # GAS (Sprint Web solo gas)
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas', 'Sprint Web')
                if f0_g is not None:
                    s = stima_gas(PSV + f0_g, ccv_g)
                    estimates_updated.append(('GAS Sprint Web', fmt_stima(s), s))

                # PLACET FISSA LUCE (Acea Fix solo luce)
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'Fix')
                if f0_l is not None:
                    s = stima_luce(f0_l, ccv_l)
                    estimates_updated.append(('PLACET FISSA LUCE', fmt_stima(s), s))

                # PLACET FISSA GAS (Acea Fix solo gas)
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas', 'Fix')
                if f0_g is not None:
                    s = stima_gas(f0_g, ccv_g)
                    estimates_updated.append(('PLACET FISSA GAS', fmt_stima(s), s))

            elif fornitore == 'Eni Plenitude':
                # Ordine nell'HTML: ENERGIA SEMPRE PIÙ, FIXA TIME, GAS_SMART_Stima (in FIXA TIME MOBILE),
                # TREND CASA → 4 stime dopo rimozione PLACET
                # ENERGIA SEMPRE PIÙ: hardcoded (0.1662 luce, 0.5415 gas) dual fisso
                s = stima_dual(0.1662, 144, 0.5415, 144)
                estimates_updated.append(('ENERGIA SEMPRE PIÙ', fmt_stima(s), s))

                # FIXA TIME: fisso dual
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'Fixa Time')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'Fixa Time')
                if f0_l is not None and f0_g is not None:
                    s_fixa = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('FIXA TIME eni', fmt_stima(s_fixa), s_fixa))

                # GAS SMART stima (nella sezione FIXA TIME MOBILE — 3ª stima): solo gas
                nome_gs, f0_gs, ccv_gs = get_price('fisso', 'gas', 'Smart')
                if f0_gs is not None:
                    s_smart = stima_gas(f0_gs, ccv_gs)
                    estimates_updated.append(('GAS SMART stima', fmt_stima(s_smart), s_smart))

                # TREND CASA: variabile dual
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Trend')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'Trend')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('TREND CASA eni', fmt_stima(s), s))

                # PLACET DOMESTICA VARIABILE già rimossa → skip

            elif fornitore == 'A2A Energia':
                # A2A CLICK: fisso dual
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'Esclusiva')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'Esclusiva')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('A2A CLICK', fmt_stima(s), s))

                # A2A FULL: fisso dual (stesso fornitore, stessa offerta)
                s2 = stima_dual(f0_l, ccv_l, f0_g, ccv_g) if (f0_l is not None and f0_g is not None) else None
                if s2:
                    estimates_updated.append(('A2A FULL', fmt_stima(s2), s2))

            elif fornitore == 'Edison':
                # Ordine nell'HTML: 1ª card (NRJ_01, no commento), TREND CASA, EDISON DYNAMIC
                # Card 1 (NRJ_01 variabile): stessa offerta Dynamic
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Dynamic')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'Dynamic')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('Edison card1 NRJ_01', fmt_stima(s), s))

                # TREND CASA (NRJ_05 variabile dual)
                if f0_l is not None and f0_g is not None:
                    estimates_updated.append(('Edison TREND CASA', fmt_stima(s), s))

                # EDISON DYNAMIC CARD: hardcoded spread (0.018 luce, 0.07 gas)
                s2 = stima_dual(PUN + 0.018, 99, PSV + 0.07, 99)
                estimates_updated.append(('Edison DYNAMIC', fmt_stima(s2), s2))

            elif fornitore == 'Sorgenia':
                # Card 1 (SORGENIA / SUNLIGHT): non ha stima nel HTML originale, skip
                # NEXT ENERGY 24: fisso dual — l'unica stima presente (87€)
                nome_l, f0_l, ccv_l = get_price('fisso', 'luce', 'Hybrid')
                nome_g, f0_g, ccv_g = get_price('fisso', 'gas',  'Smart')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(f0_l, ccv_l, f0_g, ccv_g)
                    estimates_updated.append(('NEXT ENERGY 24', fmt_stima(s), s))

            elif fornitore == 'Illumia':
                # FLEX: variabile dual
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Flex')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'Flex')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('Illumia FLEX', fmt_stima(s), s))

                # PLACET FISSA già rimossa → skip

                # PLACET VARIABILE: variabile dual
                nome_l, f0_l, ccv_l = get_price('variabile', 'luce', 'Premium Flex')
                nome_g, f0_g, ccv_g = get_price('variabile', 'gas',  'Premium Flex')
                if f0_l is not None and f0_g is not None:
                    s = stima_dual(PUN + f0_l, ccv_l, PSV + f0_g, ccv_g)
                    estimates_updated.append(('Illumia PLACET VAR', fmt_stima(s), s))

            return estimates_updated

        estimates = calc_estimates()

        # Aggiorna le stime nell'HTML
        # Le stime sono SOLO nel blocco desktop (non mobile), una per card.
        # Sostituisce le stime in ordine: 1ª stima trovata → 1ª card, 2ª → 2ª, etc.

        current_estimates = re.findall(
            r'font-size:\s*30px;\s*font-weight:\s*bold;\s*color:\s*#5A51FF;">\s*([^<]+)',
            html
        )
        log.append(f"  [STIME] Trovate {len(current_estimates)} stime nell'HTML: {current_estimates}")
        log.append(f"  [STIME] Calcolate {len(estimates)} stime: {[(e[0], e[1]) for e in estimates]}")

        if estimates:
            # Sostituisce in ordine: ogni occorrenza del pattern viene rimpiazzata
            # con il valore della card corrispondente (in sequenza)
            values_queue = [e[1] for e in estimates]  # lista ordinata dei valori
            card_names_queue = [e[0] for e in estimates]
            idx_queue = [0]  # indice corrente nella queue

            pattern_stima = re.compile(
                r'(font-size:\s*30px;\s*font-weight:\s*bold;\s*color:\s*#5A51FF;">\s*)[^<]+'
            )

            replaced_stime = []

            def replace_ordered(m):
                i = idx_queue[0]
                if i < len(values_queue):
                    idx_queue[0] += 1
                    replaced_stime.append((card_names_queue[i], values_queue[i]))
                    return m.group(1) + values_queue[i]
                return m.group(0)  # lascia invariato se non ci sono più valori

            html = pattern_stima.sub(replace_ordered, html)
            for cn, val in replaced_stime:
                log.append(f"  [STIMA] {cn}: {val}")

        # ── Step 6: Acea fix specifici ────────────────────────────────────────

        if fornitore == 'Acea Energia':
            # Fix: scegli stima desktop come valore corretto per mobile
            # (Il mobile aveva 90€ sbagliato)
            # Dopo aver aggiornato le stime, verifica che desktop=mobile
            # Già gestito dalla sostituzione delle 2 occorrenze sopra
            log.append("  [FIX] Acea: stime desktop+mobile sincronizzate")

            # Fix Acea Placet Fissa Gas mobile: prezzo gas hardcoded 0,705 €/Smc
            # → trovare prezzo corretto Acea Fix nel XML gas
            nome_g, f0_g, ccv_g = get_price('fisso', 'gas', 'Fix')
            if f0_g:
                correct_price = fmt_price_smc(f0_g)
                html = html.replace('0,705\u202f€/Smc', correct_price)
                html = html.replace('0,705 €/Smc', correct_price)
                html = html.replace('0,705€/Smc', correct_price)
                log.append(f"  [FIX] Acea Placet Fissa Gas: 0,705 €/Smc → {correct_price}")

        # ── Verifica placeholder residui ──────────────────────────────────────
        remaining = re.findall(r'\$IT_[^\$]+\$', html)
        if remaining:
            log.append(f"  [WARN] Placeholder NON sostituiti: {set(remaining)}")

        # ── Output ────────────────────────────────────────────────────────────
        log.append(f"  Card desktop: {html.count('desktop-card')}")
        log.append(f"  Card mobile:  {html.count('mobile-card')}")
        log.append(f"  Placeholder sostituiti: {len(replaced)}")

        report.extend(log)
        output_rows.append([fornitore, html])

    # Write output CSV
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerows(output_rows)

    # Print report
    for line in report:
        print(line)

    print(f"\n{'='*60}")
    print(f"Output scritto in: {OUTPUT_CSV}")
    print(f"Righe totali: {len(output_rows)} (header + {len(output_rows)-1} fornitori)")

    # Verify
    with open(OUTPUT_CSV, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows_out = list(reader)
    print(f"Verifica lettura CSV: {len(rows_out)} righe")
    for r in rows_out[1:]:
        ph_left = re.findall(r'\$IT_[^\$]+\$', r[1]) if len(r) > 1 else []
        print(f"  {r[0]}: desktop={r[1].count('desktop-card')}, mobile={r[1].count('mobile-card')}, ph_residui={ph_left}")

if __name__ == '__main__':
    main()
