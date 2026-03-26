"""
xml_extractor.py — Estrae prezzi medi per fornitore dagli XML Arera (Portale Offerte).

Uso:
    python3 xml_extractor.py

Input (path relativi dalla cartella tools/):
    ../../audit/audit podi/html podi/PO_Offerte_E_MLIBERO_20260323.xml  (luce)
    ../../audit/audit podi/html podi/PO_Offerte_G_MLIBERO_20260323.xml  (gas)

Output (nella stessa cartella tools/):
    output_luce.csv
    output_gas.csv

Logica prezzi:
    - Offerte FISSE: prende il PREZZO del componente "materia energia" (SPREAD o nome simile)
      - Monoraria (TIPOLOGIA_FASCE=01): FASCIA_COMPONENTE=01 o nessuna fascia
      - Bioraria/Multioraria (02/03): FASCIA_COMPONENTE=01 (F1, valore picco = più conservativo)
    - Offerte VARIABILI (IDX_PREZZO_ENERGIA=12 PUN o 14 PSV): prende lo SPREAD (FASCIA=01 o unico)
    - CCV (quota fissa annua): UNITA_MISURA=01 (€/anno), primo IntervalloPrezzi trovato
    - Aggrega per PIVA_UTENTE, calcola medie separate fisso/variabile

Come usare l'output:
    1. Apri output_luce.csv e output_gas.csv
    2. Cerca i tuoi 8 fornitori tramite "nomi_offerte" (campione nomi offerta)
    3. Copia avg_f0_fisso / avg_spread_variabile / avg_CCV nel Google Sheet tab "Fornitori"
    4. Per offerte variabili: il prezzo finale = avg_spread + PUN_corrente (da Config tab)
"""

import csv
import os
import xml.etree.ElementTree as ET
from collections import defaultdict

# ── Namespace Arera XML ──────────────────────────────────────────────────────
NS = {'au': 'http://www.acquirenteunico.it/schemas/SII_AU/OffertaRetail/01'}

BASE = os.path.dirname(__file__)
XML_LUCE = os.path.join(BASE, '..', '..', 'audit', 'audit podi', 'html podi',
                        'PO_Offerte_E_MLIBERO_20260323.xml')
XML_GAS  = os.path.join(BASE, '..', '..', 'audit', 'audit podi', 'html podi',
                        'PO_Offerte_G_MLIBERO_20260323.xml')

# IDX_PREZZO_ENERGIA values that mean "indexed/variable"
IDX_VARIABILE = {'12', '14', '15', '16', '17', '18'}  # PUN, PSV, and other indices

# TIPOLOGIA_FASCE values
MONO   = '01'
BIORA  = '02'
MULTI  = '03'

# UNITA_MISURA values
UM_ANNO    = '01'   # €/anno (quota fissa)
UM_KWH     = '03'   # €/kWh
UM_SMC     = '04'   # €/Smc

# MACROAREA per CCV (quota commerciale): 01 = quota fissa
MA_QUOTA   = '01'


def txt(el, path):
    """Legge testo di un tag XML (con namespace), None se non trovato."""
    found = el.find(path, NS)
    return found.text.strip() if found is not None and found.text else None


def get_ccv(offerta):
    """
    Restituisce la quota fissa annua (CCV) dall'offerta.
    Cerca ComponenteImpresa con MACROAREA=01 e UNITA_MISURA=01.
    """
    for comp in offerta.findall('au:ComponenteImpresa', NS):
        macroarea = txt(comp, 'au:MACROAREA')
        if macroarea != MA_QUOTA:
            continue
        for iv in comp.findall('au:IntervalloPrezzi', NS):
            um = txt(iv, 'au:UNITA_MISURA')
            prezzo_str = txt(iv, 'au:PREZZO')
            if um == UM_ANNO and prezzo_str:
                try:
                    return float(prezzo_str)
                except ValueError:
                    pass
    return None


def get_f0(offerta, tipo_fasce, is_variabile):
    """
    Restituisce il prezzo f0 rilevante per l'offerta.

    Per offerte FISSE:
    - Monoraria: PREZZO con FASCIA_COMPONENTE=01 (o unico)
    - Bioraria/Multioraria: PREZZO con FASCIA_COMPONENTE=01 (F1, picco)

    Per offerte VARIABILI:
    - Spread FASCIA_COMPONENTE=01 o unico (PUN/PSV sommato in runtime)

    Cerca nelle ComponenteImpresa con MACROAREA != 01 (non quota fissa).
    """
    candidati = []

    for comp in offerta.findall('au:ComponenteImpresa', NS):
        macroarea = txt(comp, 'au:MACROAREA')
        if macroarea == MA_QUOTA:
            continue  # skip quota fissa

        nome_comp = (txt(comp, 'au:NOME') or '').upper()

        # Per variabili cerchiamo esplicitamente SPREAD
        if is_variabile and 'SPREAD' not in nome_comp:
            continue

        for iv in comp.findall('au:IntervalloPrezzi', NS):
            fascia = txt(iv, 'au:FASCIA_COMPONENTE')
            prezzo_str = txt(iv, 'au:PREZZO')
            um = txt(iv, 'au:UNITA_MISURA')

            if not prezzo_str:
                continue
            try:
                prezzo = float(prezzo_str)
            except ValueError:
                continue

            # Solo prezzi energetici (€/kWh o €/Smc) o senza unità esplicita
            if um and um not in (UM_KWH, UM_SMC, None, ''):
                continue

            candidati.append((fascia, prezzo))

    if not candidati:
        return None

    # Preferenza: FASCIA=01 (F1 per multioraria/bioraria, unico per monoraria)
    for fascia, prezzo in candidati:
        if fascia == '01' or fascia is None:
            return prezzo

    # Fallback: primo trovato
    return candidati[0][1]


def parse_xml(xml_path):
    """
    Legge l'XML Arera e restituisce dict:
        {piva: {
            'n_offerte': int,
            'fisso': [f0, ...],
            'variabile': [spread, ...],
            'ccv': [ccv, ...],
            'nomi': [nome_offerta, ...] (max 5)
        }}
    """
    if not os.path.exists(xml_path):
        print(f'  [WARN] File non trovato: {xml_path}')
        return {}

    tree = ET.parse(xml_path)
    root = tree.getroot()

    dati = defaultdict(lambda: {
        'n_offerte': 0,
        'fisso': [],
        'variabile': [],
        'ccv': [],
        'nomi': []
    })

    offerte = root.findall('au:offerta', NS)
    print(f'  Trovate {len(offerte)} offerte in {os.path.basename(xml_path)}')

    for offerta in offerte:
        piva = txt(offerta, 'au:IdentificativiOfferta/au:PIVA_UTENTE')
        if not piva:
            continue

        nome_off = txt(offerta, 'au:DettaglioOfferta/au:NOME_OFFERTA') or ''
        tipo_fasce = txt(offerta, 'au:TipoPrezzo/au:TIPOLOGIA_FASCE') or MONO
        idx_prezzo = txt(offerta, 'au:RiferimentiPrezzoEnergia/au:IDX_PREZZO_ENERGIA')
        is_variabile = idx_prezzo in IDX_VARIABILE

        f0 = get_f0(offerta, tipo_fasce, is_variabile)
        ccv = get_ccv(offerta)

        rec = dati[piva]
        rec['n_offerte'] += 1

        if f0 is not None:
            if is_variabile:
                rec['variabile'].append(f0)
            else:
                rec['fisso'].append(f0)

        if ccv is not None:
            rec['ccv'].append(ccv)

        if len(rec['nomi']) < 5:
            rec['nomi'].append(nome_off[:60])

    return dict(dati)


def avg(lst):
    return round(sum(lst) / len(lst), 6) if lst else None


def write_csv(output_path, dati):
    fieldnames = [
        'piva',
        'n_offerte',
        'count_fisso',
        'avg_f0_fisso',
        'count_variabile',
        'avg_spread_variabile',
        'avg_CCV',
        'nomi_offerte'
    ]

    rows = []
    for piva, rec in sorted(dati.items(), key=lambda x: -x[1]['n_offerte']):
        rows.append({
            'piva': piva,
            'n_offerte': rec['n_offerte'],
            'count_fisso': len(rec['fisso']),
            'avg_f0_fisso': avg(rec['fisso']),
            'count_variabile': len(rec['variabile']),
            'avg_spread_variabile': avg(rec['variabile']),
            'avg_CCV': avg(rec['ccv']),
            'nomi_offerte': ' | '.join(rec['nomi'])
        })

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f'  Scritto: {output_path} ({len(rows)} fornitori)')


def main():
    print('=== xml_extractor.py ===\n')

    print('[1/2] Parsing luce (elettricità)...')
    dati_luce = parse_xml(XML_LUCE)
    out_luce = os.path.join(BASE, 'output_luce.csv')
    write_csv(out_luce, dati_luce)

    print('\n[2/2] Parsing gas...')
    dati_gas = parse_xml(XML_GAS)
    out_gas = os.path.join(BASE, 'output_gas.csv')
    write_csv(out_gas, dati_gas)

    print('\nDone. Apri i CSV, cerca i tuoi fornitori tramite "nomi_offerte",')
    print('poi mappa PIVA → nome nel Google Sheet tab "Fornitori".')


if __name__ == '__main__':
    main()
