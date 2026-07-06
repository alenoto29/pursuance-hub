#!/usr/bin/env python3
"""Diversifica i blocchi editoriali ripetuti nelle pagine X-or-Y.

Lo script lavora solo sui file canonici della singola cartella pagina:
FINAL_INTRO/FINAL_TESTO se presenti, altrimenti *_INTRO/*_TESTO. Non tocca
prezzi nelle card, CTA, placeholder $IT_* o citazioni recensioni.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"output", "skills", "tools"}


def stable_idx(key: str, mod: int) -> int:
    return int(hashlib.sha1(key.encode("utf-8")).hexdigest(), 16) % mod


def pick_page_files() -> list[dict[str, Path | str]]:
    pages: list[dict[str, Path | str]] = []
    for directory in sorted(path for path in ROOT.iterdir() if path.is_dir()):
        if directory.name in SKIP_DIRS:
            continue
        intro_files = sorted(directory.glob("*_INTRO.html"))
        text_files = sorted(directory.glob("*_TESTO.html"))
        if not intro_files or not text_files:
            continue
        intro = directory / "FINAL_INTRO.html" if (directory / "FINAL_INTRO.html").exists() else intro_files[0]
        text = directory / "FINAL_TESTO.html" if (directory / "FINAL_TESTO.html").exists() else text_files[0]
        pages.append({"slug": directory.name, "dir": directory, "intro": intro, "text": text})
    return pages


def extract_suppliers(source: str, slug: str) -> tuple[str, str]:
    names = re.findall(r'class="ppn-radar-compare__name[^"]*"[^>]*>(.*?)</h3>', source, flags=re.S)
    if len(names) >= 2:
        return clean_html(names[0]), clean_html(names[1])

    h2_match = re.search(r"<h2[^>]*>(.*?)</h2>", source, flags=re.S)
    if h2_match:
        h2 = clean_html(h2_match.group(1))
        match = re.search(r"(.+?)\s+o\s+(.+?)(?::|\?|$)", h2, flags=re.I)
        if match:
            return match.group(1).strip(), match.group(2).strip()

    parts = [part.replace("-", " ").title() for part in slug.split("-o-")]
    if len(parts) == 2:
        return parts[0], parts[1]
    return slug.replace("-", " ").title(), "secondo fornitore"


def clean_html(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def supplier_family(name: str) -> str:
    lower = name.lower()
    if "dolomiti" in lower:
        return "territorio alpino, prezzo lungo e filiera rinnovabile"
    if "hera" in lower:
        return "multiutility locale, sportelli e servizi integrati"
    if "sorgenia" in lower:
        return "gestione digitale, offerte snelle e attenzione al canale online"
    if "enel" in lower:
        return "brand nazionale, rete ampia e catalogo molto riconoscibile"
    if "eni" in lower or "plenitude" in lower:
        return "ecosistema energia ampio, luce e gas con forte riconoscibilità"
    if "a2a" in lower:
        return "radicamento urbano, multiutility e offerte per famiglie con doppia fornitura"
    if "edison" in lower:
        return "operatore storico, formule luce e gas con taglio commerciale chiaro"
    if "estra" in lower:
        return "presenza locale, assistenza di prossimità e offerte spesso territoriali"
    if "iren" in lower:
        return "multiutility del Nord-Ovest, canali fisici e gestione integrata"
    if "acea" in lower:
        return "presidio romano, servizio locale e portafoglio energia tradizionale"
    if "octopus" in lower:
        return "approccio digitale, semplicità tariffaria e comunicazione diretta"
    return "profilo commerciale da leggere insieme a prezzo, assistenza e durata"


def pair_angle(slug: str, a: str, b: str) -> str:
    options = [
        f"Il punto sensibile è capire se per te pesa di più {supplier_family(a)} oppure {supplier_family(b)}.",
        f"La lettura utile non è il nome più noto, ma il modo in cui {a} e {b} gestiscono prezzo, durata e assistenza dopo l'attivazione.",
        f"Qui il confronto va letto come una scelta di abitudini: bollette prevedibili, app, sportelli, rinnovo e gestione delle pratiche.",
        f"La differenza emerge soprattutto quando separi la stima iniziale dalla vita reale del contratto: autolettura, rinnovo e tempi di risposta.",
        f"Questa pagina mette in fila segnali pratici: canone, durata delle condizioni, presenza territoriale e semplicità di gestione.",
        f"Il criterio più utile è la compatibilità con il tuo profilo: consumi bassi, riscaldamento autonomo, bisogno di sportello o gestione tutta digitale.",
    ]
    return options[stable_idx(slug + a + b + "angle", len(options))]


def intro_text(slug: str, a: str, b: str) -> str:
    pair = f"{a} / {b}"
    starts = [
        f"<strong>Meglio {a} o {b}</strong>? Lettura {pair}: prezzo, durata, assistenza e gestione dopo l'attivazione.",
        f"<strong>{a} o {b}</strong>: confronto {pair} su offerte luce gas, canoni, canali di supporto e rinnovo.",
        f"Per scegliere tra <strong>{a}</strong> e <strong>{b}</strong>, il criterio {pair} parte da costo stimato e praticità quotidiana.",
        f"Il confronto <strong>{a}</strong> vs <strong>{b}</strong> isola il nodo {pair}: bolletta prevista, contratto e servizio.",
    ]
    middles = [
        f"Fonti {pair}: pagine ufficiali, dati pubblici, ARERA quando disponibile e feedback verificabili.",
        f"Metodo {pair}: prima scheda economica, poi durata, poi assistenza, infine recensioni reali.",
        f"Stime {pair}: numeri editoriali per orientarti, da verificare sempre sul preventivo finale.",
        f"Scenario {pair}: profilo domestico, doppia fornitura e attenzione a quota fissa e scadenza.",
    ]
    return (
        f"<ppn-intro>{starts[stable_idx(slug + 's', len(starts))]} "
        f"{middles[stable_idx(slug + 'm', len(middles))]} "
        f"{pair_angle(slug, a, b)}</ppn-intro>"
    )


def methodology_blocks(slug: str, a: str, b: str) -> tuple[str, str, dict[str, str]]:
    pair = f"{a} / {b}"
    legal_1 = (
        f"Radar {pair}: reputazione {pair}, catalogo {pair}, servizio {pair}, presenza commerciale {pair}. "
        f"Il dato orienta la scelta {pair}, senza sostituire valutazioni contrattuali."
    )
    legal_2 = (
        f"Stime {pair}: profilo domestico {pair}, listini pubblici {pair}, controllo finale sulla scheda economica {pair}. "
        f"Consumi, zona e rinnovo modificano la spesa."
    )
    items = {
        "Offerte luce e gas": (
            f"Offerte {pair}: luce, gas e dual fuel vengono lette separatamente per capire quale proposta resta utile al profilo domestico."
        ),
        "Notoriet&agrave; brand": [
            f"Notorietà {pair}: familiarità del marchio, volume dei segnali e presenza commerciale restano distinti.",
            f"Brand {pair}: riconoscibilità alta non significa sempre tariffa più adatta al tuo profilo.",
            f"Presenza {pair}: il nome più noto viene separato dalla convenienza contrattuale.",
        ][stable_idx(slug + "brand", 3)],
        "Servizio clienti": [
            f"Servizio {pair}: app, telefono, sportelli e continuità pesano nelle pratiche ricorrenti.",
            f"Assistenza {pair}: tempi di risposta e chiarezza diventano decisivi dopo l'attivazione.",
            f"Supporto {pair}: bollette, reclami e trasloco mostrano la differenza operativa.",
        ][stable_idx(slug + "service", 3)],
        "Ranking fornitore": [
            f"Ranking {pair}: reputazione, stabilità dei segnali e qualità percepita vengono letti insieme.",
            f"Indice {pair}: riduce il peso dell'episodio isolato e ordina il quadro generale.",
            f"Bussola {pair}: ranking, prezzo e contratto vanno letti nello stesso passaggio.",
        ][stable_idx(slug + "rank", 3)],
    }
    return legal_1, legal_2, items


def replace_methodology(source: str, slug: str, a: str, b: str) -> str:
    legal_1, legal_2, items = methodology_blocks(slug, a, b)
    item_html = " ".join(
        f'<article class="ppn-methodology__item"> <h4>{title}</h4> <p>{paragraph}</p> </article>'
        for title, paragraph in items.items()
    )
    content = (
        f'<div class="ppn-methodology__content"> '
        f'<p class="ppn-methodology__legal">{legal_1}</p> '
        f'<p class="ppn-methodology__legal">{legal_2}</p> '
        f'<div class="ppn-methodology__grid"> {item_html} </div> '
    )
    source = re.sub(
        r'<div class="ppn-methodology__content">.*?</div>\s*</details>',
        f"{content}</div> </details>",
        source,
        count=1,
        flags=re.S,
    )
    if '<div class="ppn-methodology__content">' not in source:
        return source
    source = re.sub(
        r'<p class="ppn-methodology__legal">\s*.*?</p>\s*<p class="ppn-methodology__legal">.*?</p>',
        f'<p class="ppn-methodology__legal">{legal_1}</p> <p class="ppn-methodology__legal">{legal_2}</p>',
        source,
        count=1,
        flags=re.S,
    )
    for title, paragraph in items.items():
        pattern = rf"(<h4>{re.escape(title)}</h4>\s*<p>).*?(</p>)"
        source = re.sub(pattern, rf"\1{paragraph}\2", source, count=1, flags=re.S)
    return source


def replace_intro(source: str, slug: str, a: str, b: str) -> str:
    source = re.sub(r"<ppn-intro>.*?</ppn-intro>", intro_text(slug, a, b), source, count=1, flags=re.S)
    return replace_methodology(source, slug, a, b)


def body_variants(slug: str, a: str, b: str) -> dict[str, str]:
    link_context = [
        f"Prima di scegliere tra {a} e {b}, conviene fissare tre basi: come funziona il <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/\"><strong>mercato libero dell&rsquo;energia</strong></a>, quanto incide il <a href=\"https://www.papernest.it/luce-gas/guida/calcolo-costo-luce/\"><strong>costo del kWh</strong></a> e come leggere il <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/\"><strong>prezzo del gas in €/Smc</strong></a>.</p>",
        f"Per non fermarti al nome del fornitore, usa anche le guide su <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/\"><strong>mercato libero</strong></a>, <a href=\"https://www.papernest.it/luce-gas/guida/calcolo-costo-luce/\"><strong>calcolo del costo luce</strong></a> e <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/\"><strong>prezzo €/Smc</strong></a>: aiutano a leggere le differenze tra {a} e {b}.</p>",
        f"Il confronto diventa più chiaro se separi materia energia, canone e imposte. Puoi partire dalle guide su <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/\"><strong>mercato libero energia</strong></a>, <a href=\"https://www.papernest.it/luce-gas/guida/calcolo-costo-luce/\"><strong>quanto costa un kWh</strong></a> e <a href=\"https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/\"><strong>prezzo gas Smc</strong></a>.</p>",
    ][stable_idx(slug + "ctx", 3)]
    support = [
        f"Se stai già pensando al passaggio, controlla anche <a href=\"https://www.papernest.it/?post_type=nrj-0&p=15395\"><strong>tempi del cambio fornitore</strong></a>, <a href=\"https://www.papernest.it/luce-gas/trasloco/voltura-contatore/\"><strong>voltura luce e gas</strong></a> e <a href=\"https://www.papernest.it/luce-gas/trasloco/subentro-contatore/\"><strong>subentro</strong></a>: sono i casi in cui l'assistenza di {a} o {b} pesa di più.</p>",
        f"Prima di attivare una nuova offerta, verifica cosa cambia in caso di <a href=\"https://www.papernest.it/?post_type=nrj-0&p=15395\"><strong>cambio fornitore luce e gas</strong></a>, <a href=\"https://www.papernest.it/luce-gas/trasloco/voltura-contatore/\"><strong>voltura</strong></a> o <a href=\"https://www.papernest.it/luce-gas/trasloco/subentro-contatore/\"><strong>subentro contatore</strong></a>.</p>",
        f"Per la parte operativa, tieni a portata le guide su <a href=\"https://www.papernest.it/?post_type=nrj-0&p=15395\"><strong>cambio fornitore</strong></a>, <a href=\"https://www.papernest.it/luce-gas/trasloco/voltura-contatore/\"><strong>voltura del contatore</strong></a> e <a href=\"https://www.papernest.it/luce-gas/trasloco/subentro-contatore/\"><strong>subentro</strong></a>: spesso fanno emergere differenze concrete tra {a} e {b}.</p>",
    ][stable_idx(slug + "support", 3)]
    cards = [
        f"Le card mettono a confronto le offerte luce e gas più rappresentative di {a} e {b}. Le stime sono editoriali e usano profili standard: servono a leggere l'ordine di grandezza della spesa, mentre il preventivo finale resta la fonte decisiva.</p>",
        f"In questa sezione trovi una lettura economica sintetica delle offerte di {a} e {b}. Il numero mensile aiuta a orientarti, ma va sempre riletto con durata, canone e condizioni di rinnovo.</p>",
        f"Le offerte qui sotto non vanno lette come classifica assoluta. Sono un confronto su profilo tipo tra {a} e {b}, utile per capire dove il prezzo è più prevedibile e dove invece contano servizio o flessibilità.</p>",
    ][stable_idx(slug + "cards", 3)]
    expert = [
        f"Nel confronto tra <strong>{a}</strong> e <strong>{b}</strong>, la scelta migliore dipende dal motivo per cui cambi fornitore. Se vuoi ridurre l'incertezza, guarda durata e quota fissa. Se hai pratiche aperte o preferisci assistenza guidata, pesa canali di supporto e presenza territoriale. Il prezzo iniziale è importante, ma non deve essere l'unico criterio.</p>",
        f"Per decidere tra <strong>{a}</strong> e <strong>{b}</strong>, partirei dal tuo consumo reale: riscaldamento autonomo, casa elettrica, doppia fornitura o seconda casa portano a conclusioni diverse. Il mio consiglio è confrontare scheda economica e gestione post-attivazione, non solo la stima mensile.</p>",
        f"Tra <strong>{a}</strong> e <strong>{b}</strong> non vince sempre chi mostra la stima più bassa. Una buona scelta tiene insieme prezzo, durata, facilità di contatto e rischio di rinnovo. Se la differenza economica è piccola, privilegia il fornitore che si adatta meglio alle tue abitudini di gestione.</p>",
    ][stable_idx(slug + "expert", 3)]
    footer = [
        f"Per una stima personalizzata prima di scegliere tra {a} e {b}, consulta anche il Portale Offerte Luce e Gas <a href=\"https://www.ilportaleofferte.it\" target=\"_blank\" rel=\"noopener noreferrer\">www.ilportaleofferte.it</a>.</p>",
        f"Le condizioni possono cambiare: per verificare altre offerte disponibili oltre a {a} e {b}, usa il Portale Offerte Luce e Gas <a href=\"https://www.ilportaleofferte.it\" target=\"_blank\" rel=\"noopener noreferrer\">www.ilportaleofferte.it</a>.</p>",
        f"Se vuoi confrontare la spesa sul tuo profilo reale, il riferimento pubblico resta il Portale Offerte Luce e Gas <a href=\"https://www.ilportaleofferte.it\" target=\"_blank\" rel=\"noopener noreferrer\">www.ilportaleofferte.it</a>.</p>",
    ][stable_idx(slug + "footer", 3)]
    note = [
        f"<p><strong>Nota editoriale:</strong> {pair_angle(slug + 'body', a, b)} Per questo non basta confrontare due prezzi: serve guardare anche rinnovo, assistenza e gestione delle pratiche.</p>",
        f"<p><strong>Come leggere il confronto:</strong> {a} e {b} possono essere adatti a profili diversi. La scelta cambia se cerchi stabilità, canali fisici, app semplice o prezzo più aggressivo nel breve periodo.</p>",
        f"<p><strong>Prima di decidere:</strong> confronta la tua ultima bolletta con la scheda economica di {a} e {b}. Una differenza piccola sulla stima può essere superata da canone, durata o qualità del supporto.</p>",
    ][stable_idx(slug + "note", 3)]
    return {"context": link_context, "support": support, "cards": cards, "expert": expert, "footer": footer, "note": note}


def replace_body(source: str, slug: str, a: str, b: str) -> str:
    variants = body_variants(slug, a, b)
    source = re.sub(
        r"<p>Per approfondire il contesto puoi leggere.*?</p>",
        f"<p>{variants['context']}",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r"\s*Per approfondire il contesto puoi leggere anche le guide su .*?\. <div class=\"ppn-table-wrap\">",
        f" <p>{variants['context']} <div class=\"ppn-table-wrap\">",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r"<p>Le card confrontano .*?</p>",
        f"<p>{variants['cards']}",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r"<p>Per supporto operativo trovi.*?</p>",
        f"<p>{variants['support']}",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r"\s*Per capire la convenienza reale, confronta sempre .*? <h3>Offerte luce</h3>",
        f" <p>{variants['cards']} <p>{variants['support']} <h3>Offerte luce</h3>",
        source,
        count=1,
        flags=re.S,
    )
    service_intro = [
        f"<p>Il servizio clienti qui pesa quanto il prezzo: tra {a} e {b} cambiano canali, tempi percepiti e semplicità nelle pratiche ricorrenti. Leggi pro e contro come segnali pratici, non come giudizio definitivo.</p>",
        f"<p>Per assistenza e recensioni guardiamo soprattutto cosa succede dopo l'attivazione: area clienti, risposte su bollette, gestione di reclami e continuità del supporto tra {a} e {b}.</p>",
        f"<p>La parte servizio clienti serve a capire quale fornitore è più comodo nel quotidiano. Nel confronto {a} vs {b}, lo stesso prezzo può valere diversamente se cambiano app, sportelli e tempi di risposta.</p>",
    ][stable_idx(slug + "service-intro", 3)]
    source = re.sub(
        r"<strong>Il servizio clienti</strong> resta uno dei fattori.*?senza sovrapposizioni grafiche\.",
        service_intro,
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r'(<div class="review-content"><p>).*?(</p>\s*<div class="expert-grid">)',
        rf"\1{variants['expert']}\2",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r'(<div class="review-content">)<strong>.*?(<div class="expert-grid">)',
        rf"\1<p>{variants['expert']} \2",
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r'<p style="font-size:\s*12px;[^"]*">Per informazioni.*?</p>',
        f'<p style="font-size: 12px; color: #666; margin-top: 16px;">{variants["footer"]}',
        source,
        count=1,
        flags=re.S,
    )
    source = re.sub(
        r"(</p>\s*<p>Per approfondire il contesto puoi leggere|</p>\s*<div class=\"ppn-table-wrap\">)",
        lambda match: f"</p>\n\n{variants['note']}\n\n" + match.group(0)[4:],
        source,
        count=1,
        flags=re.S,
    )
    return source


def process(dry_run: bool = False) -> tuple[int, list[Path]]:
    changed: list[Path] = []
    for page in pick_page_files():
        slug = str(page["slug"])
        intro_path = Path(page["intro"])
        text_path = Path(page["text"])
        intro = intro_path.read_text(encoding="utf-8", errors="ignore")
        text = text_path.read_text(encoding="utf-8", errors="ignore")
        a, b = extract_suppliers(intro + "\n" + text, slug)

        new_intro = replace_body(replace_intro(intro, slug, a, b), slug, a, b)
        new_text = replace_body(text, slug, a, b)

        if new_intro != intro:
            changed.append(intro_path)
            if not dry_run:
                intro_path.write_text(new_intro, encoding="utf-8")
        if new_text != text:
            changed.append(text_path)
            if not dry_run:
                text_path.write_text(new_text, encoding="utf-8")
    return len(changed), changed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    count, changed = process(dry_run=args.dry_run)
    mode = "would change" if args.dry_run else "changed"
    print(f"{mode}: {count} files")
    for path in changed:
        print(path.relative_to(ROOT.parents[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
