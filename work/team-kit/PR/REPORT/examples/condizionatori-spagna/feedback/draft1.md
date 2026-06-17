# feedback/draft1.md — gate stage 3 → stage 4 (verbatim)

Topic: condizionatori-spagna (aire acondicionado España)
Data: 2026-06-03
Fonte: risposta di Alessandro in chat (trascritta verbatim).

## Risposte verbatim

> Let's move on to phase two for creating the report about ac in spain, using the report-visual-draft skill.
> In addition to this, there are a few changes I'd like to make to the report.
> In the section "Seis escenarios para medir el coste real del frío", I'd like you to remove this table and replace it with one similar to the one in the heating report – so a table on the left for inefficient systems and one on the right for efficient ones. In each table, the first column must show the AC temperature, and for each scenario, enter values in tab #1, 'Costs per degree', column J, and simply display only that value for all six scenarios.
> Then, in the paragraph 'La clase energética recorta el consumo un 71,8% para el mismo frío', I don't want you to include any graphics; just revise the text to a full journalistic style.
> Then, in "La paradoja: una vivienda grande eficiente puede pagar menos que una pequeña ineficiente", place the histogram in the dashboard tab of the XLSX file where the price difference based on the class can be seen.

## Interpretazione operativa (stage 4)

1. **Seis escenarios** → rimuovere la tabella unica (`add_temperature_table`); sostituire con
   immagine a due tabelle affiancate (stile heating report `Informe Calefacción 2026.docx`):
   - sinistra = sistemi inefficienti (classe G), destra = sistemi efficienti (A+++)
   - prima colonna = temperatura AC (26→20 °C)
   - celle = €/temporada (tab `#1 Coste por grado`, colonna J) per ognuna delle 6 combinazioni.
2. **La clase energética 71,8%** → nessun grafico; riscrivere i paragrafi in stile giornalistico
   pieno. Tabella efficienza mantenuta (è dato, non un grafico).
3. **La paradoja** → aggiungere istogramma "Coste por temporada: equipo G vs A+++" (Dashboard
   XLSX, dati `A53:C56` = season_eur a 26 °C) che mostra la differenza di prezzo per classe.

Vincolo iron rule: tutti i numeri da `numbers.json` / tab #1 col J. Nessun numero nuovo.
