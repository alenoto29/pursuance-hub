# Decision report — A2A

**Data:** 2026-05-05
**Fornitore:** a2a
**Pagine consigliate:** 2 (di 8 candidate, soft cap 4)
**Soglia minima score:** 500

## TL;DR
- `/a2a/offerte/luce/` — score **13731** (vol 14890, KD avg 2.6, kw top: `a2a luce e gas`)
- `/a2a/offerte/gas/` — score **6224** (vol 5680, KD avg 2.1, kw top: `a2a gas`)

## Dati input
- Ahrefs main kw rows: 136
- Content gap rows: 181
- Facile rows: 71
- Segugio rows: 204
- GSC mother queries: 570
- GSC all queries: 165
- Keywords totali analizzate: 858
- Keywords commerciali (post stop-list): 651
- Top 2 competitors (fissi): `tariffe.segugio.it`, `www.facile.it`

## Scoring per candidate URL

| URL | Score | Vol tot | KD avg | GSC impr | KW | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `/a2a/offerte/luce/` | 13731 | 14890 | 2.6 | 4974 | 279 | TIENI |
| `/a2a/offerte/gas/` | 6224 | 5680 | 2.1 | 1937 | 111 | TIENI |
| `/a2a/offerte/gas/prezzo-fisso/` | 459 | 360 | 0.8 | 269 | 21 | SCARTA — parent vince |
| `/a2a/offerte/luce/prezzo-fisso/` | 295 | 240 | 3.2 | 151 | 18 | SCARTA — parent vince |
| `/a2a/offerte/prezzo-fisso/` | 193 | 190 | 1.0 | 11 | 7 | SCARTA — sotto soglia |
| `/a2a/offerte/gas/prezzo-variabile/` | 1 | 0 | 0.0 | 8 | 2 | SCARTA — parent vince |
| `/a2a/offerte/prezzo-variabile/` | 0 | 0 | 0.0 | 3 | 1 | SCARTA — sotto soglia |
| `/a2a/offerte/luce/prezzo-variabile/` | 0 | 0 | 0.0 | 1 | 1 | SCARTA — parent vince |

## Pagine scelte (con motivazione)

### 1. `/a2a/offerte/luce/`

- **Score finale:** 13731 (raw 12483 + intent bonus 10%)
- **Volume tot kw:** 14890
- **KD medio:** 2.6
- **GSC clicks/impr:** 7 / 4974
- **N° kw assegnate:** 279
- **Top kw target:**
  - `a2a luce e gas` — vol 7300, KD None, score 5127, papernest non in top 100, comp: seg 9 / fac 9
  - `a2a energia elettrica` — vol 800, KD 7, score 744, papernest non in top 100, comp: seg 8 / fac -
  - `a2a offerte luce e gas` — vol 500, KD 3, score 490, papernest non in top 100, comp: seg 6 / fac 8
  - `a2a offerta luce` — vol 350, KD 3, score 341, papernest non in top 100, comp: seg 6 / fac -
  - `a2a offerte luce` — vol 350, KD 5, score 338, papernest non in top 100, comp: seg 5 / fac -
  - `a2a full luce` — vol 400, KD None, score 328, papernest non in top 100, comp: seg 40 / fac -
  - `a2a click luce` — vol 400, KD None, score 307, papernest non in top 100, comp: seg 26 / fac -
  - `offerte luce e gas a2a` — vol 300, KD 3, score 296, papernest non in top 100, comp: seg 5 / fac -
- **Perché tieni:** Alto volume aggregato (14890 ricerche/mese). kd basso (2.6) — rankabile rapidamente. gsc mostra già 4974 impressions intercettate (intent confermato).

### 2. `/a2a/offerte/gas/`

- **Score finale:** 6224 (raw 5659 + intent bonus 10%)
- **Volume tot kw:** 5680
- **KD medio:** 2.1
- **GSC clicks/impr:** 7 / 1937
- **N° kw assegnate:** 111
- **Top kw target:**
  - `a2a gas` — vol 3200, KD 4, score 3073, papernest non in top 100, comp: seg 5 / fac 6
  - `a2a gas offerte` — vol 400, KD 4, score 391, papernest non in top 100, comp: seg 5 / fac 8
  - `offerte gas a2a` — vol 250, KD 1, score 249, papernest non in top 100, comp: seg 10 / fac 7
  - `a2a offerte gas` — vol 200, KD 3, score 196, papernest non in top 100, comp: seg 7 / fac 3
  - `prezzo gas a2a` — vol 150, KD 0, score 153, papernest non in top 100, comp: seg 5 / fac 6
  - `a2a energia gas` — vol 150, KD 0, score 150, papernest non in top 100, comp: seg - / fac 6
  - `offerta gas a2a` — vol 150, KD 3, score 147, papernest non in top 100, comp: seg 4 / fac 9
  - `a2a offerta gas` — vol 150, KD 4, score 146, papernest non in top 100, comp: seg 5 / fac 7
- **Perché tieni:** Alto volume aggregato (5680 ricerche/mese). kd basso (2.1) — rankabile rapidamente. gsc mostra già 1937 impressions intercettate (intent confermato).

## Pagine scartate

- `/a2a/offerte/gas/prezzo-fisso/` (score 459) — parent ha score > somma figli — solo parent vince
- `/a2a/offerte/luce/prezzo-fisso/` (score 295) — parent ha score > somma figli — solo parent vince
- `/a2a/offerte/prezzo-fisso/` (score 193) — score 193 sotto soglia 500
- `/a2a/offerte/gas/prezzo-variabile/` (score 1) — parent ha score > somma figli — solo parent vince
- `/a2a/offerte/prezzo-variabile/` (score 0) — score 0 sotto soglia 500
- `/a2a/offerte/luce/prezzo-variabile/` (score 0) — parent ha score > somma figli — solo parent vince

## Note logiche applicate

- Parent /a2a/offerte/luce/ (score 13731) > somma figli (295). Solo parent, scartati: /a2a/offerte/luce/prezzo-fisso/, /a2a/offerte/luce/prezzo-variabile/.
- Parent /a2a/offerte/gas/ (score 6224) > somma figli (460). Solo parent, scartati: /a2a/offerte/gas/prezzo-fisso/, /a2a/offerte/gas/prezzo-variabile/.

## Note Pipeline 2 (template)

- `/a2a/offerte/luce/` → tabella offerte luce A2A + comparatore + FAQ tariffe luce
- `/a2a/offerte/gas/` → tabella offerte gas + meccanismo PSV/Smc + costo standard medio
