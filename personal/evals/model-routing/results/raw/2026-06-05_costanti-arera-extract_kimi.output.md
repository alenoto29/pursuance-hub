 The user wants me to produce CSV rows for WordPress price constants (Costanti) from a specific ARERA snapshot slice.

 Let me carefully parse the input:

 ARERA rows (3 rows):
 1. A2A ENERGIA SPA - A2A PLACET FISSA Luce Domestico
    - tipo_offerta: prezzo fisso
    - p_fix_f: 144.000000 (irrelevant for content, just fixed fee?)
    - p_vol_bf1: 0.191000 (F1)
    - p_vol_bf23: 0.188000 (F2/F3)
    - p_vol_mono: 0.189000 (mono, but since it's a PLACET fissa with bf columns, use bf1 and bf23. Wait, let's read the mapping rules carefully.)
    
    Field-mapping rules: "For each LUCE FISSA offer, emit one CSV row per active fascia (F1/F2/F3 from `p_vol_bf1`/`p_vol_bf23`/`p_vol_mono` when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)."

    So for FISSA:
    - If p_vol_f1, p_vol_f2, p_vol_f3 are empty (which they are in the A2A FISSA row: all empty between p_fix_f and p_vol_bf1), use p_vol_bf1, p_vol_bf23, p_vol_mono? Wait, the text says "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". So:
      - F1 uses p_vol_bf1
      - F2/F3 uses p_vol_bf23? Or F2 uses p_vol_bf23 and F3 uses p_vol_mono? The contract says "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". This is slightly ambiguous, but given PLACET fisse typically have F1, F2, F3 where F2 and F3 are the same price (hence bf23 combined column), or maybe mono for F2/F3? Let's re-read: "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". I think this means:
      - F1: p_vol_bf1
      - F2: p_vol_bf23 (same as F3?) Wait, the contract says "emit one CSV row per active fascia". For PLACET, fascias are F1, F2, F3.
      - But p_vol_bf23 is likely a combined column for F2 and F3? Or is it that we should use bf1 for F1, bf23 for F2, and mono for F3? The phrasing "when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns" suggests that p_vol_bf1 is F1, p_vol_bf23 is F2/F3 (both F2 and F3 get that value?), or maybe F2 gets bf23 and F3 gets mono? Let's look at the data:
        A2A FISSA: p_vol_bf1=0.191000, p_vol_bf23=0.188000, p_vol_mono=0.189000.
        If bf23 stands for "bianchi F2/F3" then maybe F2 and F3 both are 0.188000? But then what is p_vol_mono=0.189000 for? Maybe mono is used when there is a monooraria column? Wait, the instruction says "from p_vol_bf1/p_vol_bf23/p_vol_mono". This lists three sources for three fascias. So likely:
        - F1: p_vol_bf1
        - F2: p_vol_bf23
        - F3: p_vol_mono
        
        Let's verify with the skip rule context. The A.F. ENERGIA row: p_vol_bf1=0.780590, p_vol_bf23=0.750590, p_vol_mono=0.760590. Max is 0.780590 > 0.7. So skip. This suggests we need to evaluate all three fascias. Since it's PLACET fissa, it likely has 3 fascias using those three columns.

 2. A2A ENERGIA SPA - A2A PLACET VARIABILE Luce Domestico
    - tipo_offerta: prezzo variabile
    - p_vol_mono: 0.036360 (the only volume column filled? Let's see: p_fix_v=144.000000 (fixed fee variant?), p_vol_f1 empty, p_vol_f2 empty, p_vol_f3 empty, p_vol_bf1 empty, p_vol_bf23 empty, p_vol_mono=0.036360, alpha=0.036360? Wait, p_vol_mono is 0.036360? Row 2: `,,,,,,0.036360,,,`. Let's parse row 2 exactly:
       denominazione: A2A ENERGIA SPA
       p_fix_f: empty
       p_fix_v: 144.000000
       p_vol_f1: empty
       p_vol_f2: empty
       p_vol_f3: empty
       p_vol_bf1: empty
       p_vol_bf23: empty
       p_vol_mono: 0.036360
       alpha: empty? Wait the row shows `,,,` after p_vol_mono? Let's count:
       Row 2: `A2A ENERGIA SPA,12883420155,12883420155,https://www.a2a.it/,800199955,A2A PLACET VARIABILE Luce Domestico,000294ESVFP01XXPlacetVDX20260510,https://casa.a2aenergia.eu/placetvariabile,Offerta attivabile solo da web,Domiciliazione bancaria,06/05/2026,04/06/2026,domestico,prezzo variabile,,144.000000,,,,,,,0.036360,,,`
       Let's split by comma:
       [0] A2A ENERGIA SPA
       [1] 12883420155
       [2] 12883420155
       [3] https://www.a2a.it/
       [4] 800199955
       [5] A2A PLACET VARIABILE Luce Domestico
       [6] 000294ESVFP01XXPlacetVDX20260510
       [7] https://casa.a2aenergia.eu/placetvariabile
       [8] Offerta attivabile solo da web
       [9] Domiciliazione bancaria
       [10] 06/05/2026
       [11] 04/06/2026
       [12] domestico
       [13] prezzo variabile
       [14] empty (p_fix_f)
       [15] 144.000000 (p_fix_v)
       [16] empty (p_vol_f1)
       [17] empty (p_vol_f2)
       [18] empty (p_vol_f3)
       [19] empty (p_vol_bf1)
       [20] empty (p_vol_bf23)
       [21] 0.036360 (p_vol_mono)
       [22] empty? Wait after p_vol_mono there are `,,,`. But there should be alpha, regione, provincia, comune. So:
       [22] empty (alpha)
       [23] empty (regione)
       [24] empty (provincia)
       [25] empty (comune)
       Actually the columns listed are: denominazione,codice_fiscale,p_iva,url_sito_venditore,telefono,nome_offerta,cod_offerta,url_offerta,modalita_attivazione,modalita_pagamento,data_inizio,data_fine,tipo_cliente,tipo_offerta,p_fix_f,p_fix_v,p_vol_f1,p_vol_f2,p_vol_f3,p_vol_bf1,p_vol_bf23,p_vol_mono,alpha,regione,provincia,comune
       That's 26 columns (0-25).
       Row 2 ends with `,,,` after 0.036360, meaning alpha=empty, regione=empty, provincia=empty, comune=empty. Correct.

    Field-mapping for VARIABILE: "emit one row using the single mono price (p_vol_mono) prefixed with the index PUN +."
    So Content = "PUN + 0,036360 €/kWh".
    Constant naming: IT_a2aenergia_NRJ_01_mono_Prezzo? Wait, what fascia for variable? The contract says "emit one row using the single mono price (p_vol_mono)". Is the constant name using "mono" as fascia? Let's infer from the naming pattern: `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`. For variable offers, it's a single mono price. The example doesn't explicitly show a variable constant name, but typically mono price implies the fascia is "mono". So `<fascia>` = `mono`.

    Wait, but what about NN (2-digit offer index per fornitore starting 01)?
    The rules say "NN = 2-digit offer index per fornitore starting 01".
    So for A2A:
    - First offer encountered: A2A PLACET FISSA Luce Domestico -> NN=01
    - Second offer encountered: A2A PLACET VARIABILE Luce Domestico -> NN=02

    But wait, "offer index per fornitore". Does indexing reset per fornitore or is it global? It says per fornitore.
    A2A has 2 offers. AF Energia has 1 offer (but it's skipped).
    So A2A FISSA gets NN=01. A2A VARIABILE gets NN=02.

    For the FISSA offer, we emit rows per active fascia. The fascias are F1, F2, F3.
    So constants for A2A FISSA:
    - IT_a2aenergia_NRJ_01_F1_Prezzo
    - IT_a2aenergia_NRJ_01_F2_Prezzo
    - IT_a2aenergia_NRJ_01_F3_Prezzo
    Fascia names in the constant should be uppercase as per pattern? The pattern shows `<fascia>` with examples F1, F2, F3. The variable row uses "mono". Should it be lowercase? The pattern doesn't specify case, but in the example `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`, and typical usage might be lowercase for mono and uppercase for F1/F2/F3? Actually, the variable row's single mono price: the constant name likely uses `mono` (lowercase?) or `MONO`? The contract shows `<fascia>` as a placeholder. For FISSA, it derives from F1/F2/F3. For VARIABILE, it says "single mono price". I'll assume the fascia token is `mono` (lowercase) to match the word used. But in the pattern, it's probably lowercase. Let's check standard conventions. Usually, these constants use uppercase for F1, F2, F3 and lowercase for mono? Or maybe uppercase MONO? The prompt doesn't specify. But looking at the naming pattern `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`, and the fact that for FISSA the fascias are F1, F2, F3 (which are usually uppercase), and for VARIABILE it's described as "mono", I think we should use `mono` (lowercase) to be safe, as that's the exact term used in the mapping description. However, some systems use uppercase throughout. But I don't have prior examples. Wait, "mono" is just the descriptor for the single price. I'll use `mono` as the token.

    Content formatting:
    - FISSA: values need Italian decimal comma and 6 decimals exactly as present.
      A2A:
      - F1: 0.191000 -> "0,191000 €/kWh"
      - F2: p_vol_bf23 = 0.188000 -> "0,188000 €/kWh"? Wait, if bf23 is for both F2 and F3, then F2 gets bf23 and F3 gets mono? Let's re-read carefully.
      "For each LUCE FISSA offer, emit one CSV row per active fascia (F1/F2/F3 from `p_vol_bf1`/`p_vol_bf23`/`p_vol_mono` when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns)."
      The parenthetical says F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono. This strongly implies:
      - F1 comes from p_vol_bf1
      - F2 comes from p_vol_bf23
      - F3 comes from p_vol_mono
      Even though the column p_vol_mono has "mono" in its name, for PLACET fisse they use it as F3.
      But then what about p_vol_bf23 covering both F2 and F3? The text says "p_vol_bf1/p_vol_bf23/p_vol_mono" as three distinct sources for F1, F2, F3. It's a bit weird that p_vol_bf23's name implies F2+F3, but the instructions map it specifically to F2? Or maybe F2 and F3 both get the value from bf23, and mono is not used? But the text explicitly says "from p_vol_bf1/p_vol_bf23/p_vol_mono" listing three columns for three fascias.
      Let's look at the AF row: p_vol_bf1=0.780590, p_vol_bf23=0.750590, p_vol_mono=0.760590. If we need max fascia price, and we use bf1, bf23, mono as three separate fascias, max is 0.780590. If we use bf1 for F1, bf23 for F2 and F3 (ignoring mono), max is still 0.750590, but then we wouldn't need mono. But the instruction says when F1/F2/F3 empty, use these three. This implies rows are generated for F1, F2, F3 with those three values. The "bf23" column usually means "bianchi fasce 2 e 3" meaning both F2 and F3 are equal? But then why mention p_vol_mono? Maybe for some PLACET fisse, F3 is in p_vol_mono.
      Wait, could it be that the three active fascias are:
      - F1: p_vol_bf1
      - F2: p_vol_bf23
      - F3: p_vol_bf23 (since bf23 means both F2 and F3)
      And p_vol_mono is just not used for FISSA PLACET when bf23 is present? But the text explicitly says "from p_vol_bf1/p_vol_bf23/p_vol_mono". This could mean: first try p_vol_f1/f2/f3; if empty, try p_vol_bf1 for F1, p_vol_bf23 for F2+F3, but what is p_vol_mono then? The text says "p_vol_bf1/p_vol_bf23/p_vol_mono" (slashes separating three items). Could it be a mistake and they intended p_vol_bf1 for F1, p_vol_bf23 for F2, and p_vol_mono for F3? The AF row has three different prices. If F2 and F3 were both bf23, why would they have different prices in bf23 and mono?
      In the AF row: bf23=0.750590, mono=0.760590. They are different. So maybe there are two possible PLACET fixed layouts: one where F2/F3 share bf23 (and mono is empty), and one where they use bf23 for F2 and mono for F3. The rule "when the F1/F2/F3 columns are empty — PLACET fisse use the bf columns" might mean that for PLACET, p_vol_bf23 is F2/F3 but p_vol_mono can also be F3? Actually, standard ARERA PLACET fixed has: p_vol_f1, p_vol_f2, p_vol_f3 for specified prices; but many offers use p_vol_bf1 (mondays?), p_vol_bf23 (other days?), etc. Wait, in the bioraria/tioraria context, there are F1, F2, F3. There are also "bianchi fasce" columns which may represent the price for fasce within a certain period. But for PLACET, the columns might be mapped as:
      - p_vol_bf1: prezzo Bianca Fascia 1?
      - p_vol_bf23: prezzo Bianca Fascia 2 e 3?
      No, PLACET stands for "Prezzo Libero a Condizioni Equiparate per Terzi". It's a specific tariff structure maybe with F1, F2=F3?
      Let's look at the actual prices. A2A FISSA: bf1=0.191000, bf23=0.188000, mono=0.189000. If F2=F3=0.188000, then mono is unused. But then why is it 0.189000? Could be a coincidence.
      But the rule explicitly says: "F1/F2/F3 from p_vol_bf1/p_vol_bf23/p_vol_mono". This seems clear: three columns map to three fascias. So I will map:
      - F1 = p_vol_bf1
      - F2 = p_vol_bf23
      - F3 = p_vol_mono

      This uses all three values and matches "one row per active fascia" for 3 fascias. It also aligns with the skip rule checking max of all three values for the AF row. If F2 and F3 were both bf23, the max would be max(0.780590, 0.750590) and 0.760590 wouldn't matter. But the skip rule mentions the AF row being a civetta because max > 0.7. 0.780590 > 0.7 is true anyway.

      However, we need to be careful. What if bf23 maps to F2 and F3 both? Then we would have F1, F2, F3 but F2 and F3 have the same value from bf23. But the