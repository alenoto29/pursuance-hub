# Costanti: skill processa solo TIPO_OFFERTA fissa + variabile

**Data**: 2026-05-19
**Status**: accepted
**Contesto**: `work/costanti/skills/costanti-updater/`

Skill `costanti-updater` processa esclusivamente offerte ARERA con `TIPO_OFFERTA` `01` (fissa) e `02` (variabile). Le offerte `03` (FLAT) vengono **skippate** (log in `skipped.json` con motivo `flat_not_supported`). I file `PO_Offerte_D_MLIBERO_*.xml` (Dual luce+gas combinato) vengono **ignorati** dal parser.

## Perché

- FLAT ha struttura prezzo forfettario senza fascia tariffaria → schema costanti CSV (col K per fascia) non rappresentabile.
- Dual = offerta singola con 2 commodity. Splitting in 2 entry virtuali richiederebbe matching cross-file COD_OFFERTA + schema CSV nuovo. Volume basso (~5% snapshot) non giustifica complessità.
- Mantiene parser semplice e match logic deterministica.

## Alternative considerate

- FLAT mappato a `_F0_Forfait_` con prezzo unico → rifiutato (rompe convenzione naming + WP landing pages non lo referenziano).
- Dual splittato in entry E + entry G con stesso nome offerta → rifiutato (rischio doppione, naming collision, value/cost basso).
- Tutto e tre processati uniformemente → rifiutato (parser explode, gotchas moltiplicati).

## Conseguenze

- QA agent verifica skip rate FLAT in `qa_report.md` (atteso <2% snapshot).
- Se FLAT diventa rilevante (>5% volume), ri-aprire decisione.
- D_MLIBERO file presente in snapshot ma non parsato → documentato in Gotcha #7 di `work/costanti/CLAUDE.md` per evitare riscoperta accidentale.
