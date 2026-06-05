I don't see any ARERA snapshot data attached to your message. The prompt references rows and a contract that should be in the INPUT, but no input has been provided in this conversation.

To produce the CSV, I need:

1. **The ARERA snapshot rows** (fornitore, tipologia luce/gas, fascia, prezzo, eventuale spread PUN, ecc.)
2. **The fornitore_slug** to use in the `Constant` names
3. **The numbering scheme** for `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo` (which `NN` corresponds to which row/fascia)
4. **The output contract details** (CSV delimiter if not comma, exact header, encoding)

Please paste the INPUT content and I will emit strictly the CSV per the rules (skipping the A.F. ENERGIA civetta row when its FISSA luce max fascia > 0,7 €/kWh, applying the FISSA/VARIABILE templates, Italian decimal comma with 6-decimal precision).