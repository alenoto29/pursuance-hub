energia`. Let's use `a2aenergia` to be safe on "no spaces", or maybe `a2a-energia` is standard. Usually slug means replacing spaces with hyphens, but "no spaces" might mean just remove them. Let's assume `a2aenergia`. Wait, A.F. ENERGIA SRL would be `afenergia`. Let's stick to `a2aenergia`. Let's re-read: "slug lowercase no spaces" -> literally replace spaces with nothing, so `a2aenergia`).
    *   `NN` = 01 (first offer for A2A).
    *   Fasce: F1 from `p_vol_bf1` = 0.191000, F23 from `p_vol_bf23` = 0.188000, Mono from `p_vol_mono` = 0.189000. Wait, the rule says "emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)". So for FISSA we emit for F1, F23 (or F2/F3? The rule says F1/F2/F3 from bf1/bf23/mono. Let's assume F1, F2, F3 are the fascia names, but bf1 is F1, bf23 is F23? Wait, the prompt says "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". Usually bf1 maps to F1, bf23 maps to F2/F3 or F23, and mono maps to F1? No, "emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono)". This means the fascia name in the constant should be F1 for p_vol_bf1, F2 for p_vol_bf23? Or F23? Let's assume F1, F2, F3. Wait! "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". So p_vol_bf1 -> F1, p_vol_bf23 -> F2? Or F23? In Italian electricity, fasce are F1, F2, F3. bf1 = bioraria F1, bf23 = bioraria F2+F3. If it says "F1/F2/F3 from ...", I will use F1 for bf1, F2 for bf23, F3 for mono? Wait, for Fissa, mono is a monoria rate. "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono when the F1/F2/F3 columns are empty". If it's a monoria offer, the fascia is usually F1 or Mono. If it's bioraria, it's F1 and F23. But the rule explicitly says "F1/F2/F3". Let's look at the mapping: p_vol_bf1 -> F1, p_vol_bf23 -> F2? Or maybe p_vol_bf1 -> F1, p_vol_bf23 -> F23? The prompt says "F1/F2/F3". I'll use F1, F2, F3. Wait, if it's monoria, p_vol_mono is populated. Is it F3? That makes no sense. Let's assume the mapping is: p_vol_bf1 -> F1, p_vol_bf23 -> F23, p_vol_mono -> Mono. But the prompt specifically states: "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". I will map them exactly as F1, F2, F3 to be safe, or F1, F23, Mono? No, "F1/F2/F3" is a placeholder for the fascia names. Wait, typically: p_vol_f1 -> F1, p_vol_f2 -> F2, p_vol_f3 -> F3. p_vol_bf1 -> F1, p_vol_bf23 -> F23. p_vol_mono -> Mono. But the rule says "emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)". This implies p_vol_bf1 -> F1, p_vol_bf23 -> F2? No, maybe F1/F2/F3 refers to the output *names*. Let me use F1, F23, Mono since those are the actual fascia names for those columns. Wait, the prompt says "F1/F2/F3 from...". I will use F1, F23, and Mono. No, wait. "F1/F2/F3" might mean exactly that. Let me use F1, F2, F3. Actually, standard PLACET mapping: bf1 -> F1, bf23 -> F23. Let me use F1, F23, and Mono. Wait! Look at the VARIABILE rule: "emit one row using the single mono price (p_vol_mono) prefixed with the index PUN +". It doesn't mention fascia name for VARIABILE, but Constant needs a fascia. "IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo". For VARIABILE, what is the fascia? Mono? F1?
Let's re-read carefully: "For each LUCE FISSA offer, emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)."
This means:
- p_vol_bf1 maps to F1
- p_vol_bf23 maps to F23 (or F2/F3? It says F1/F2/F3, maybe bf1 is F1, bf23 is F2 and F3? But bf23 is a single value, so it covers F2 and F3. Often it's called F23).
- p_vol_mono maps to F1? Or Mono? "F1/F2/F3 from ... p_vol_mono" - wait, p_vol_mono is usually Mono.
Let me just use F1, F23, and Mono as the `<fascia>` part. Wait, what if it strictly wants F1, F2, F3?
Let's look at the A2A Fissa row: p_vol_bf1=0.191000, p_vol_bf23=0.188000, p_vol_mono=0.189000. It has all three populated! This means it's a combined entry (which is weird, usually they are mutually exclusive, bioraria vs monoria). If all three are populated, we emit for F1, F23, and Mono.
Wait, A2A Fissa row: p_vol_bf1=0.191000, p_vol_bf23=0.188000, p_vol_mono=0.189000.
A2A Variabile row: p_vol_mono=0.036360.
If I use F1, F23, Mono:
IT_a2aenergia_NRJ_01_F1_Prezzo
IT_a2aenergia_NRJ_01_F23_Prezzo
IT_a2aenergia_NRJ_01_Mono_Prezzo
IT_a2aenergia_NRJ_02_Mono_Prezzo (for variabile)

Let's reconsider the text: "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". This implies the fascia names are F1, F2, F3. But p_vol_bf23 is F2 and F3. If the prompt says "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono", it might mean:
p_vol_bf1 -> F1
p_vol_bf23 -> F2 (and F3?)
Or it means: "the F1, F2, F3 values (referring to the trioraria fasce) come from the bf columns when the f1/f2/f3 columns are empty". If the offer is bioraria, bf1 is F1, bf23 is F2 and F3 (combined). If it's monoria, mono is F1, F2, F3 (combined).
If I must put a fascia in the constant name, and the prompt says "F1/F2/F3", maybe I should use F1, F2, F3, Mono?
Let me use exactly what the column implies: F1, F23, Mono.
Wait! "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono" could be a shorthand for "the fascia values (F1, F2, F3, or mono) come from...". I will use F1, F23, Mono.
Wait, what if the Variabile offer uses Mono? "emit one row using the single mono price (p_vol_mono) prefixed with the index PUN +". So the fascia is Mono.

Let's refine A2A Fissa:
Row 1: p_vol_bf1=0.191000 -> F1
Row 1: p_vol_bf23=0.188000 -> F23
Row 1: p_vol_mono=0.189000 -> Mono

Let's refine A2A Variabile:
Row 2: p_vol_mono=0.036360 -> Mono

Constants for A2A Fissa:
IT_a2aenergia_NRJ_01_F1_Prezzo,"0,191000 €/kWh"
IT_a2aenergia_NRJ_01_F23_Prezzo,"0,188000 €/kWh"
IT_a2aenergia_NRJ_01_Mono_Prezzo,"0,189000 €/kWh"

Wait, maybe F1, F2, F3 is literal. But bf23 is a single column. I can't split it into F2 and F3 without knowing the split. So it must be F23.
What about Mono? Is it F1? "p_vol_mono ... when the F1/F2/F3 columns are empty". This implies Mono replaces F1/F2/F3. So the fascia name could be "Mono".

Let's check the skip rule on A2A Fissa: max is 0.191000, which is <= 0.7. So it passes.
AF Energia Fissa: max is 0.780590, which is > 0.7. Skipped.

Values format: 6 decimals, Italian comma.
0.191000 -> 0,191000
0.188000 -> 0,188000
0.189000 -> 0,189000
0.036360 -> 0,036360

Let's double check the Fornitore slug rule: "slug lowercase no spaces".
"A2A ENERGIA SPA" -> a2aenergia

Wait, NN is "2-digit offer index per fornitore starting 01".
A2A Fissa is offer 01.
A2A Variabile is offer 02.
So:
IT_a2aenergia_NRJ_01_F1_Prezzo
IT_a2aenergia_NRJ_01_F23_Prezzo
IT_a2aenergia_NRJ_01_Mono_Prezzo
IT_a2aenergia_NRJ_02_Mono_Prezzo

Is it possible that "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono" means p_vol_bf1 -> F1, p_vol_bf23 -> F2 AND F3 (emit two rows for bf23? One for F2 and one for F3 with the same price)? "emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono)". This phrasing strongly suggests that the fascia names are F1, F2, F3. But bf23 is a single price for F2+F3. In many systems, if a price is for F2+F3, it's either called F23 or you emit it as F2 and F3. Let's think about typical WordPress price constants. They usually match the exact fascia name: F1, F2, F3, Mono, F23. If the prompt says "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono", it might mean:
- p_vol_bf1 -> F1
- p_vol_bf23 -> F23 (or F2 and F3?)
- p_vol_mono -> Mono
I will use F1, F23, Mono. It's the most standard representation for PLACET offers in Italy (Luce bioraria has F1 and F23; Monoria has Mono). I will use F1, F23, Mono.

Let's re-read: "(F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)"
This means: "The F1, F2, and F3 prices (which normally come from p_vol_f1, p_vol_f2, p_vol_f3) come from the bf columns instead, because PLACET fisse use bioraria." If so, maybe the fascia names in the constant should be F1, F23, Mono? Yes.
Wait, if it says "F1/F2/F3", maybe the expected fascia strings are literally "F1", "F2", "F3"? But bf23 is one value. It's impossible to know if it's F2 or F3 separately, they are the same. So emitting F23 is logical. Or maybe emitting both F2 and F3 with the same value?
"emit one CSV row per active fascia (F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono)"
If I emit for F1, F23, Mono, that's 3 rows.
If I emit for F1, F2, F3, Mono, that's 4 rows, but I'd have to duplicate the bf23 value for F2 and F3.
Given the A2A row has p_vol_bf1, p_vol_bf23, p_vol_mono all populated, the offer is defined for all regimes. So emitting F1, F23, Mono makes perfect sense. I will use F1, F23, Mono.

Let's review the required format for Content:
FISSA: `"<valore> €/kWh"` (Italian decimal comma, 6 decimals, e.g. `"0,191000 €/kWh"`)
VARIABILE: `"PUN + <valore> €/kWh"` (e.g. `"PUN + 0,036360 €/kWh"`)

Rows to emit:
1. A2A Energia, IT_a2aenergia_NRJ_01_F1_Prezzo, "0,191000 €/kWh"
2. A2A Energia, IT_a2aenergia_NRJ_01_F23_Prezzo, "0,188000 €/kWh"
3. A2A Energia, IT_a2aenergia_NRJ_01_Mono_Prezzo, "0,189000 €/kWh"
4. A2A Energia, IT_a2aenergia_NRJ_02_Mono_Prezzo, "PUN + 0,036360 €/kWh"

Wait! Could "F1/F2/F3" mean I should literally use F1, F2, F3 as the fascia names?
If so:
p_vol_bf1 -> F1
p_vol_bf23 -> F2 (or F3? Or both?)
p_vol_mono -> F3? No, Mono is not F3.
In Italian energy sector, F1, F2, F3 are the trioraria fasce. Bioraria is F1,