## Verdetto gate 1
[Pilot end-to-end condizionatori-spagna — analisi approvata, proceed to structure]

---

## Chart spec

**Chart 1 (signature) — "Classe G o A+++? La differenza in bolletta"**
- Tipo: grouped bar chart (coppie per abitazione)
- Asse X: 3 abitazioni (Monolocale 45 m², Appartamento 90 m², Villa 140 m²)
- Asse Y: costo stagionale €
- Barre (coppia per abitazione):
  - Barra A+++: {mono_appp_season_eur} / {apt_appp_season_eur} / {villa_appp_season_eur}
  - Barra G: {mono_g_season_eur} / {apt_g_season_eur} / {villa_g_season_eur}
- Titolo grafico: "Classe G o A+++? Per una villa, la differenza è {villa_savings_eur_season} € a estate"
- Annotazione: label "{villa_g_vs_appp_ratio}×" sulla coppia villa
- Note stile: palette papernest (brand.py), barre A+++ in colore primario, G in grigio; fonte PVPC ES 2026

**Chart 2 (secondario) — "Il paradosso: la casa grande efficiente batte la piccola inefficiente"**
- Tipo: horizontal bar chart (ranking unico per costo stagionale)
- Elementi (6 combo ordinate per costo decrescente):
  - Villa G: {villa_g_season_eur} €
  - Appartamento G: {apt_g_season_eur} €
  - Villa A+++: {villa_appp_season_eur} €
  - Appartamento A+++: {apt_appp_season_eur} €
  - Monolocale G: {mono_g_season_eur} €
  - Monolocale A+++: {mono_appp_season_eur} €
- Titolo grafico: "L'appartamento G da 90 m² supera in costo la villa A+++ da 140 m²"
- Annotazione: freccia/callout sui due incroci paradossali
- Note stile: colore per classe (non per dimensione); fonte PVPC ES 2026
