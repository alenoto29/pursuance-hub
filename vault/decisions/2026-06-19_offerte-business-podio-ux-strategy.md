# Offerte-business — strategia podio + lever UX

- **Data**: 2026-06-19
- **Tipo**: decisione design/UX hard-to-reverse (pagina vertical SEO `offerte-business`)
- **Contesto**: high-revamp pagina `work/revamp/business_intro.html` + `business_testo.html`. Advisory UX di `ppn-design-system` (grafo 172 nodi) + Stage-0 `/grill-me`.
- **Perché funziona**: allinea intento query reale → riduzione opzioni → anchor sul convertibile → contatto.

## Goal della pagina (locked)

Conversione = **contatto papernest** (call `tel:0294756803` + WCB). NON attivazione offerta. **Solo i partner sono callable** → sono gli unici che convertono sul KPI.

## Dati che hanno guidato la decisione

- **GSC 16 mesi**: top query luce-dominanti, **"prezzo fisso" in 4/9 query**, "miglior*" in 2/9. Ultimi 28gg: 0 click (problema anche di visibilità). 2 prospect business, 0 convertiti.
- **ICP**: misto, prevale freddo (comparazione).
- **Catalogo reale (CSV Ops `Italy O&R`)**: noi vendiamo B2B **solo Iren, Engie, Magis**. **Illumia = nessuna offerta B2B**. Acea/A2A/Eni NON sono nostri → solo confronto, non callable.

## Decisioni

1. **Podio luce-focused** (l'intento query è luce-fisso) con **toggle Fisso (default) ↔ Indicizzato** (scent match all'intento dominante).
2. **3 card per tab** (Hick/Choice Overload — il resto in tabella).
3. **Card design identico**, differenziazione via **badge "Partner di papernest" / "Non partner di papernest"** + un 2° segnale leggero sul partner ("📞 attivabile al telefono") per non violare Von Restorff (mai solo-colore).
4. **≥1 partner in pos 1-2**, ordine per **stima crescente** (onestà coi freddi). Se un non-partner è più economico resta #1, ma un partner è garantito in top-2.
5. **CTA asimmetrica**: partner → telefono `02 94 75 68 03`; non-partner → link offerta sul sito fornitore (esterno, `nofollow noopener`).
6. **1 non-partner mostrato** nel podio per trasparenza (anti cherry-picking verso i freddi).

## Lever UX (da advisory grafo)

Tecnica a più alta leva = **Information Scent match + Serial-Position partner anchor in podio Hick-ridotto**:
default Fisso (combacia query) → 3 card → partner in pos 1-2 (serial position) → CTA call dominante (god node Single-Primary-CTA). Simulatore = entry secondaria per indecisi (Goal-Gradient + Zeigarnik + labor illusion).

God node rilevanti: Hick's Law, Single-Primary-CTA-Hero, Chunking, Miller's, Fitts's, Aesthetic-Usability.

## Compliance

MAI "offerta migliore". Framing = "selezione per profilo" + metodologia accordion ("non è un preventivo", profilo tipo, fonti). Badge partner = trasparenza accordo commerciale (non influenza prezzo).

## Stima (profilo microimpresa)

luce 6.000 kWh/anno (500/mese); PUN 0,1195, PSV 0,5018 (giu 2026). Formula: (prezzo×consumo)+quota fissa. Solo energia+quota, no oneri/IVA.
