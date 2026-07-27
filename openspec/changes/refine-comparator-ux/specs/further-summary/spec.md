# Spec: further-summary (delta su base add-verivox-comparator + update-comparator-v2)

## MODIFIED Requirements

### Requirement: Doppia CTA di conversione
Nella variante lead, il riepilogo SHALL chiudersi con la coppia `ppn-cta-block-double` fornita da Alessandro (2026-07-16) **as-is**: variante `show-call-opened` (telefono `tel:0294756803` + "Fatti Richiamare" wcb) e variante `show-call-closed` (wcb primario), placeholder WP `$IT_NRJ_BOX_Orari_Apertura$`, `$IT_CTA_Stars$`, `$IT_CTA_Info_Hover_Text$`, `$IT_CTA_Testo$` intatti. Le due varianti MUST essere markup statico dentro la sezione further, dopo la card riepilogo JS-rendered — mai generate o toccate da JS (vincolo `$`). Il telefono custom (`cmp-btn-tel`), il toggle "Oppure fatti richiamare" e il form lead inline SHALL essere rimossi dalla variante lead, incluso il JS e il CSS che li gestivano. La variante switch (form conversion-harness da "Prosegui con questa offerta", v2 3.2) NON cambia.

Nota vincolata al gate `simulator-page-embed`: se il campo intro della pagina non sostituisce le costanti `$...$`, la CTA passa ai valori risolti a testo pieno mantenendo lo stesso layout ppn (fallback documentato in design).

#### Scenario: CTA su pagina WP
- **WHEN** la pagina è pubblicata e l'utente arriva al riepilogo (variante lead)
- **THEN** vede la CTA papernest con placeholder sostituiti e la variante coerente con gli orari del call center

#### Scenario: Nessun form inline nella variante lead
- **WHEN** l'utente esplora il riepilogo della variante lead
- **THEN** non esiste più form anagrafica inline; il callback passa solo dal wcb della CTA

#### Scenario: Variante switch intatta
- **WHEN** l'utente arriva al riepilogo della variante switch
- **THEN** "Prosegui con questa offerta" apre il form conversion-harness come da v2

#### Scenario: JS pulito
- **WHEN** si ispezionano i blocchi `<script>` del bundle
- **THEN** nessuna stringa JS contiene `$` né riferimenti agli id del form lead rimosso
