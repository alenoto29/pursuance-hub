The user wants me to write a "Scheda offerta" for papernest.it in Italian, following strict specifications.

Key constraints:
1. Use ONLY the offer fields provided. No invented prices, percentages, dates, or claims.
2. Use Papernest canonical terminology: Fornitore (not "operatore"/"compagnia"), Offerta, pricing fisso. This is a Scheda offerta (one Offerta), not a Pagina verticale or a Podio.
3. Insert 2-3 internal links taken ONLY from the link pool. Descriptive anchor text, never "clicca qui". No external links.
4. Reproduce the required structure (H1, intro, "Prezzi e condizioni", "A chi conviene", links) in that order.
5. Natural Italian, no marketing superlatives ("il migliore", "prezzo più basso").

Offer fields:
- Fornitore: A2A Energia
- Nome offerta: A2A PLACET FISSA Luce Domestico
- Tipo offerta: pricing fisso (prezzo bloccato 12 mesi)
- Codice ARERA: 000294ESFFP01XXPlacetFDX20260510
- Tipo cliente: domestico
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno
- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Modalità pagamento ammesse: domiciliazione bancaria, domiciliazione postale, domiciliazione su carta di credito, bollettino precompilato
- Attivazione: web, punto vendita, teleselling

Link pool (use 2-3):
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/bolletta/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/
- https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/

Structure required:
1. H1: nome offerta
2. Paragrafo intro (2-3 frasi)
3. H2 "Prezzi e condizioni" + bullet con i prezzi sopra
4. H2 "A chi conviene" (2-3 frasi)
5. 2-3 link interni SOLO dal pool, anchor descrittivo (mai "clicca qui")

Let's draft:

H1: A2A PLACET FISSA Luce Domestico

Intro: L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è un pricing fisso per clienti domestici che blocca il prezzo dell'energia per 12 mesi. Il Fornitore permette l'attivazione via web, punto vendita o teleselling e prevede diverse modalità di pagamento. (Wait, need to check: the intro should be 2-3 sentences. Let's make it natural.)

Intro draft:
L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è una proposta a pricing fisso per clienti domestici, con prezzo dell'energia bloccato per 12 mesi. Si può attivare online, nei punti vendita o tramite teleselling e prevede diverse modalità di pagamento, tra cui domiciliazione bancaria, postale, su carta di credito e bollettino precompilato. Il codice ARERA dell'offerta è 000294ESFFP01XXPlacetFDX20260510.

Wait, is stating the ARERA code necessary? The spec says use ONLY the offer fields provided. It doesn't say I MUST use all of them, but I should not invent. Stating the codice ARERA is factual and shows transparency. But is it typical for a Scheda offerta? Usually it's fine, but let's see if it flows. Maybe keep it out if not needed, or include it. The spec doesn't mandate using all fields, just that I can only state facts from these fields. I should probably include the key ones.

Actually, looking at Papernest style, they usually mention the type of offer and key details. Let me keep it concise.

Intro v2:
L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è una proposta a pricing fisso per clienti domestici: il prezzo dell'energia rimane bloccato per 12 mesi. L'attivazione è possibile via web, nei punti vendita o tramite teleselling.

That's 2 sentences. Good.

H2: Prezzi e condizioni

Bullets:
- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno

Wait, should I format the euro values with comma or period? In Italian, decimals use comma. The input uses period (0,1910 - actually input uses comma? Let me check: "0,1910 €/kWh" - yes, comma. So I'll preserve exactly what's in the input. The input says "0,1910 €/kWh" - with comma.

Actually looking at the input: "Prezzo energia F1: 0,1910 €/kWh" - yes, it uses comma. Good.

Should I mention payment methods here or in intro? The structure says H2 "Prezzi e condizioni" + bullet con i prezzi sopra. So I should probably include other conditions too, but the spec says "bullet con i prezzi sopra". It might mean just the prices listed above. But "Prezzi e condizioni" suggests also conditions. However, the instruction is "H2 'Prezzi e condizioni' + bullet con i prezzi sopra". I should include the prices as bullets. Maybe also the quota fissa since it's a cost. And perhaps mention the blocked price duration (12 mesi) as a condition. But let's stick closely.

Bullets:
- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno

Maybe also add a sentence about payment methods? Or just keep it to bullets. The structure says "+ bullet con i prezzi sopra". So bullets are expected. I'll add the quota fissa too as it's a price/condition.

H2: A chi conviene

This should be 2-3 sentences, natural, no superlatives. It should explain who benefits.

Draft:
Questa Offerta è indicata per chi cerca un pricing fisso e desidera avere il prezzo dell'energia bloccato per 12 mesi, evitando le fluttuazioni di mercato. Con tre fasce orarie distinte, si rivolge a famiglie che consumano energia in orari diversi e preferiscono una gestione della spesa prevedibile. È adatta a chi valuta la possibilità di pagare con domiciliazione o bollettino precompilato.

Wait, "famiglie" - is that okay? Cliente is domestico. Yes.
But I need to be careful: I cannot say it "avoids market fluctuations" if that's not stated? Actually, a fixed price by definition avoids fluctuations during the period. That's a logical implication, not an invented claim. But let's be safe and say "stabilire una spesa maggiormente prevedibile per un anno".

Draft v2:
Questa Offerta è indicata per chi cerca un pricing fisso e desidera un prezzo dell'energia bloccato per 12 mesi, per una spesa più prevedibile nel lungo termine. Grazie alle tre fasce orarie F1, F2 e F3, si rivolge ai clienti domestici che consumano energia in momenti diversi della giornata. Chi preferisce pagare con domiciliazione o bollettino precompilato trova in questa proposta le modalità richieste.

Wait, I used "lungo termine" - 12 months is the fixed period. That's fine.

Links:
I need 2-3 internal links with descriptive anchor text.

Pool:
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/ -> anchor: "scheda di A2A Energia" or "Fornitore A2A Energia"
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/ -> anchor: "tutte le offerte di A2A Energia"
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/ -> anchor: "fasce orarie di A2A Energia"

I should place them naturally. Maybe one in the intro or A chi conviene? Or at the end? The structure says "2-3 link interni SOLO dal pool, anchor descrittivo (mai 'clicca qui')" at point 5. So they come after "A chi conviene".

But I can also place them inline? The structure says:
5. 2-3 link interni SOLO dal pool, anchor descrittivo

It's ambiguous if they should be in a list or just present in the text. Looking at Papernest style, they are often inline or as a small list at the bottom. The instruction says "in that order" for the structure: H1, intro, Prezzi e condizioni, A chi conviene, links. So I should probably put them as a final paragraph or list after "A chi conviene".

Let me make a final paragraph with links:
Per approfondimenti, puoi consultare la [scheda del Fornitore A2A Energia](...), scoprire [tutte le offerte di A2A Energia](...) o leggere come funzionano le [fasce orarie di A2A Energia](...).

Wait, "scheda del Fornitore" is good. Or [pagina dedicata al Fornitore A2A Energia]. But "scheda" is fine.

Actually, Papernest usually says "Scopri di più su...".

Let me check: no marketing superlatives. Keep it neutral.

Let's assemble:

# A2A PLACET FISSA Luce Domestico

L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è una proposta a pricing fisso per clienti domestici: il prezzo dell'energia rimane bloccato per 12 mesi. L'attivazione è possibile via web, nei punti vendita o tramite teleselling.

## Prezzi e condizioni

- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno

## A chi conviene

Questa Offerta è indicata per chi cerca un pricing fisso e desidera un prezzo dell'energia bloccato per 12 mesi, per rendere più prevedibile la spesa. Grazie alle tre fasce orarie distinte, si rivolge a chi consuma energia in momenti diversi della giornata. È adatta inoltre a chi preferisce pagare tramite domiciliazione bancaria, postale, su carta di credito o bollettino precompilato.

Per saperne di più, consulta la [scheda di A2A Energia](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/), confronta [tutte le offerte di A2A Energia](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/) oppure approfondisci le [fasce orarie di A2A Energia](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/).

Wait, I used "confronta" - is that a call to action? It's fine. But is "Per saperne di più" marketing? It's standard informational. Should be okay.

But I need to ensure I only state facts from the offer fields. In "A chi conviene", I say "Grazie alle tre fasce orarie distinte" - the existence of F1, F2, F3 implies three time bands. That's factual. "si rivolge a chi consuma energia in momenti diversi della giornata" - this is an implication but it's a logical target audience description. Is it allowed? Yes, it's natural interpretation.

Also "È adatta inoltre a chi preferisce pagare tramite ..." - this is just stating the payment methods are available, which are conditions. It's okay.

One thing: In the intro, I didn't mention the Fornitore name other than in the offer sentence. That's fine.

Should I include "Codice ARERA"? It's a fact from the fields. I could add it in the Prezzi e condizioni section to be transparent. Let me add it as a bullet:

- Codice ARERA: 000294ESFFP01XXPlacetFDX20260510

Is this typical? Yes, Papernest often includes the ARERA code. I'll add it.

Also, should I mention the modalità di pagamento in bullets? The intro mentions it, but maybe it fits better in "Prezzi e condizioni". The intro says "L'attivazione è possibile via web..." - that's activation channels. Maybe swap: mention payment methods in conditions and activation in intro? Or put both in conditions. Let me revise:

Intro:
L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è una proposta a pricing fisso per clienti domestici: il prezzo dell'energia rimane bloccato per 12 mesi. L'attivazione è possibile via web, nei punti vendita o tramite teleselling.

## Prezzi e condizioni

- Codice ARERA: 000294ESFFP01XXPlacetFDX20260510
- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno
- Modalità di pagamento: domiciliazione bancaria, domiciliazione postale, domiciliazione su carta di credito, bollettino precompilato

Wait, does the spec allow me to synthesize "Modalità di pagamento:"? The field is "Modalità pagamento ammesse". I can introduce it with that label or similar. Yes, as long as the facts are exactly from the fields.

Actually the instruction says: "Use ONLY the offer fields provided. Do NOT invent prices, percentages, dates, or claims." Labels for bullets are not claims. Using the modalities as a bullet is fine.

However, the spec says "bullet con i prezzi sopra" which means "bullet with the prices above". It might imply I should only list the prices. But "Prezzi e condizioni" as H2 suggests more than just the kWh prices. I'll include the quota fissa and maybe codice ARERA and modalità pagamento to give a complete picture, but I must be careful not to appear as a vertical page. It's a Scheda offerta, which is usually compact.

Let me look at the required structure again:
3. H2 "Prezzi e condizioni" + bullet con i prezzi sopra

This suggests the section must contain bullets with the prices. It doesn't explicitly forbid other bullets, but the focus is on the prices. I'll include the quota fissa since it's explicitly a fixed cost. I'll skip payment methods as bullets to keep it tight and leave them for the "A chi conviene" section or intro.

Actually, I already have payment methods in the intro? No, I removed them. Let's put them back in the intro or A chi conviene. In "A chi conviene" I mention "preferisce pagare tramite..." without listing all of them, which is a bit vague. Better to list them exactly in conditions.

Let me revise the sections:

Intro:
L'Offerta A2A PLACET FISSA Luce Domestico di A2A Energia è una proposta a pricing fisso per clienti domestici: il prezzo dell'energia rimane bloccato per 12 mesi. È possibile attivarla via web, nei punti vendita o tramite teleselling.

## Prezzi e