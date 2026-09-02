# IMAGE BRIEF — `EDL - Meta Creatives.pptx`

> **Target: B2B** — agences immobilières et administrateurs de biens. Deciso 12/08/2026,
> supera il target *bailleur privé* del primo giro. Deck e prompt sono allineati: il .pptx
> generato da `build_meta_creatives_deck.py` porta già il copy B2B qui sotto.

Undici buchi immagine nel deck, tutti riquadri **rosa tratteggiati** con un ID `IMG-NN`.
Finché resta un riquadro rosa, il deck non è spedibile.

| ID | Classe | Come si riempie |
|---|---|---|
| `IMG-01` … `IMG-06` | Inspiration board, slide 4 | catture manuali dalla Meta Ad Library + Ads Manager |
| `IMG-07` … `IMG-11` | Un'esecuzione per concept | **GPT Image**, prompt in Sezione 2, con reference allegata |

Una sola esecuzione per concept: la metà divergente è stata tolta dal deck il 12/08. I cinque brief divergenti stanno in **Appendice** — fuori dal deck, non persi.

---

## Prima di iniziare — le reference

In `assets/app/` ci sono i 5 screen reali dell'app, ritagliati dalla striscia della scheda Play:

| File | Cosa mostra |
|---|---|
| `app_01_home.png` | home, `Bonjour Thomas`, lista degli EDL, contatori 2 / 12 |
| `app_02_ai_room.png` | dettaglio `Salon / Séjour`, elementi rilevati dall'IA |
| `app_03_rooms.png` | lista `Pièces` con spunte verdi, icone per stanza |
| `app_04_pdf.png` | rapporto finito, `ÉTAT DES LIEUX`, icona PDF |
| `app_05_signature.png` | schermata firma, firma a mano, `Valider la signature` |

Sono a **414 × 894 px**, upscalati da uno strip a bassa risoluzione. Bastano a GPT Image come guida di layout e colore, non come sorgente pixel.

**Se puoi, sostituiscili con catture migliori prima di generare:**

- Play: `https://play.google.com/store/apps/details?id=com.papernest.edlbypapernest&hl=fr` → tasto destro sulle screenshot, salva a piena risoluzione
- App Store: cerca `Etats des lieux by papernest` sulla scheda FR
- Meglio di tutto: screenshot dal tuo telefono con **una lista lunga di mandati**. La home attuale mostra due EDL: su un pubblico B2B racconta un volume da privato, ed è il dettaglio che rende `IMG-07` credibile o no

Stessi nomi in `assets/app/` e i prompt continuano a valere.

## Il linguaggio visivo — cosa cambia col B2B

Le screenshot store attuali sono disegnate per un consumatore: robottino IA con la faccia, casetta cartoon, brillantini, gradiente saturo. Su un'agenzia quel registro lavora **contro** — legge come app per privati, e il primo problema con un professionista è la credibilità dello strumento.

La correzione tiene la marca e toglie il giocattolo. Vale per **tutti** i cinque prompt — incollalo in testa quando serve rinforzarlo:

> Style: papernest EDL brand language in a professional register. Deep violet-to-indigo
> gradient background (#6C4CF1 → #4A3AD6), slightly desaturated. A modern smartphone in
> three-quarter perspective, screen bright and crisp. Restrained matte 3D props only —
> a key ring, a document, a clipboard with green check marks. Soft studio lighting,
> subtle shadows. White bold sans-serif headline, one accent word in light violet.
> Clean, credible, business-tool feel with generous negative space.
>
> No cartoon mascot, no cartoon house, no sparkles, no emoji, no playful characters.
> Vertical 9:16.

## Regole GPT Image

1. **Allega sempre la reference indicata** e chiudi il prompt con: *"Use the attached screenshot as the reference for the phone screen content, colors and UI layout."*
2. **Formato 9:16 verticale** su tutti e cinque. Il 4:5 è un crop, non si genera.
3. Il testo francese uscirà **imperfetto**. È previsto: il copy autorevole è quello scritto nel deck.
4. **Zona morta**: niente di leggibile nel 14% in alto e nel 20% in basso — li mangiano nome account e CTA su Reels. Il badge sta in basso ma **sopra** quella fascia.
5. Il badge `20 EDL gratuits` va su tutti tranne `IMG-07` (C1: l'headline è già l'offerta).

---

# Sezione 1 — Inspiration board (`IMG-01` … `IMG-06`)

Sei celle, e **nessuna lista di brand**: la Meta Ad Library tiene solo gli annunci attivi, quindi qualunque elenco di inserzionisti scade da solo. Si cerca per **testo dell'annuncio** e si prende chi sta girando bene quella settimana.

Vai su `https://www.facebook.com/ads/library`, filtri `Pays: France` + `Statut: actives`, poi:

| ID | Ricerca | Cosa cerchi |
|---|---|---|
| `IMG-01` | `gestion locative` | chi fa già pubblicità alle agenzie |
| `IMG-02` | `professionnels de l'immobilier` | il registro che il pubblico si aspetta |
| `IMG-03` | `logiciel état des lieux` | la categoria software più vicina |
| `IMG-04` | `administrateurs de biens` | la fascia alta del buyer set |
| `IMG-05` | — | **le nostre ad**, dal vostro Ads Manager |
| `IMG-06` | — | idem, e come reggono in 9:16 |

Se una ricerca non dà niente di buono, prova `essai gratuit` + `agence immobilière`, oppure `syndic`. Servono sei esempi buoni, non queste sei ricerche esatte.

---

# Sezione 2 — Prompt GPT Image (`IMG-07` … `IMG-11`)

Il copy FR di ogni concept è quello del deck. Non inventare varianti qui: se cambia, cambia prima nel deck.

---

## `IMG-07` · C1 — L'offre

**Copy** — headline `20 EDL gratuits` · primary `Testez sur vos 20 prochains états des lieux. Sans abonnement, sans engagement.`
**Reference:** `app_01_home.png`
**Badge:** nessuno — l'headline è già l'offerta

Per un'agenzia venti états des lieux non sono un regalo, sono **circa un mese di lavoro reale**: abbastanza per provarlo su mandati veri prima di impegnarsi. È quello il messaggio, non la gratuità.

```
A vertical 9:16 mobile ad creative for a French property-inspection app sold to real
estate agencies.

Scene: a modern smartphone in three-quarter perspective, floating slightly, showing the
app's dashboard — a list of several property inspections at different street addresses,
with status counters at the top. The list is visibly long, reading as a portfolio rather
than a single flat. A rounded badge sits on the phone screen, lower-left, containing the
numeral "20" in heavy white type on a green pill. Under the phone, in white bold
sans-serif, the words "EDL gratuits".

Style: deep violet-to-indigo gradient background (#6C4CF1 → #4A3AD6), slightly
desaturated. Restrained matte 3D props: a key ring at the lower left, a folded document
at the right. Soft studio lighting, subtle shadows, generous negative space. Credible
business-tool feel.

Text in the image, exactly:
Headline: "20 EDL gratuits"
Primary text: "Testez sur vos 20 prochains états des lieux. Sans abonnement, sans engagement."

Do not include: a cartoon mascot, a cartoon house, sparkles, emoji, any price, any
currency symbol, any comparison table, any small print. Keep the bottom fifth of the
frame free of text.

Use the attached screenshot as the reference for the phone screen content, colors and
UI layout.
```

---

## `IMG-08` · C2 — Le temps sur site

**Copy** — headline `Moins de temps sur site` · primary `Un état des lieux complet réalisé sur place, sans reprise au bureau ni saisie en double.`
**Reference:** `app_01_home.png`

Per un privato "enfin simple" è sollievo. Per un'agenzia il tempo per unità **è il costo**: il confronto che conta non è app-contro-carta, sono i minuti per mandato e la doppia digitazione al rientro in ufficio che sparisce.

```
A vertical 9:16 mobile ad creative about time saved per job, for real estate
professionals.

Scene: a modern smartphone in three-quarter perspecctive showing the app's inspection
list. Beside it, floating at mid-height, a matte 3D stopwatch in the same restrained
material and violet-and-white palette — roughly a third of the phone's height, clearly
the second subject. Lower in the frame, a key ring on a tag. The setting reads as a
professional handover, not a home.

Style: deep violet-to-indigo gradient background (#6C4CF1 → #4A3AD6), slightly
desaturated. Soft studio lighting, subtle shadows, generous negative space. White bold
sans-serif headline at the top with one word in light violet.

Text in the image, exactly:
  headline — "Moins de temps sur site"
  primary text - "Un état des lieux complet réalisé sur place, sans reprise au bureau ni saisie en double."
  small pill near the bottom, above the lower fifth — "20 EDL gratuits"

Do not include: a split screen, a before/after divider, a paper form, a printed
inspection sheet, a human face, a cartoon mascot, sparkles, a branded clock.

Use the attached screenshot as the reference for the phone screen content, colors and
UI layout.
```

---

## `IMG-09` · C3 — La preuve

**Copy** — headline `Signé, conforme, archivé` · primary `Signature des deux parties et PDF conforme loi Alur, archivé et retrouvable sur tous vos mandats.`
**Reference:** `app_04_pdf.png`, `app_05_signature.png`

Headline invariata dal set B2C: funziona identica sui due target. Il primary cambia perché per un professionista la posta in gioco non è la propria caution, è la **responsabilità su un mandato altrui** e la reperibilità del documento a mesi di distanza. È il concept con l'evidenza migliore dei cinque.

```
A vertical 9:16 mobile ad creative where the hero is a document, not an app.

Scene: a completed inspection report shown as a crisp object floating in the centre of
the frame — a white multi-page document with a visible title block, tidy rows of content,
and two handwritten signatures at the bottom, side by side and clearly distinct. A small
red-and-white PDF badge on its lower-left corner. Behind it, slightly out of focus, two
or three identical reports suggesting an archive. A smartphone may appear small and
secondary at the edge, or not at all.

Style: deep violet-to-indigo gradient background (#6C4CF1 → #4A3AD6), slightly
desaturated. Soft studio lighting, realistic paper thickness and a subtle curl. Calm,
documentary, professional.

Text in the image, exactly:
  headline at the top — "Signé, conforme, archivé"
  on the document, small but legible — "loi Alur"
  primary text - "Signature des deux parties et PDF conforme loi Alur, archivé et retrouvable sur tous vos mandats."
  small pill near the bottom, above the lower fifth — "20 EDL gratuits"

Do not include: scales of justice, a gavel, a courtroom, red warning colours, a cartoon
mascot, sparkles.

Use the attached screenshots as the reference for the report layout and the signature
styling.
```

---

## `IMG-10` · C4 — La méthode

**Copy** — headline `La même méthode sur tous vos mandats` · primary `Pièce par pièce, photo par photo : le même état des lieux, quel que soit le collaborateur qui le réalise.`
**Reference:** `app_03_rooms.png`

Lo spostamento più grande dei cinque. Per un privato la completezza protegge **lui**; per un'agenzia il valore è la **standardizzazione fra collaboratori** — che il junior produca lo stesso documento del senior. Il must-not sui superlativi pesa di più qui: un professionista verifica.

```
A vertical 9:16 mobile ad creative about a repeatable, standardised process.

Scene: two smartphones. The front one, in three-quarter perspective, shows a room
checklist mid-progress — several rooms ticked with green check marks, one highlighted as
in progress, small thumbnail photographs attaching to entries. Behind it and offset,
slightly smaller and softly out of focus, a second phone shows the same checklist at a
different street address, implying the same process repeated across properties. A key
ring rests at the lower left.

Style: deep violet-to-indigo gradient background (#6C4CF1 → #4A3AD6), slightly
desaturated. Soft studio lighting, subtle shadows. White bold sans-serif headline at the
top. No mascot, no cartoon house, no sparkles.

Text in the image, exactly:
  headline — "La même méthode sur tous vos mandats"
  primary text - "Pièce par pièce, photo par photo : le même état des lieux, quel que soit le collaborateur qui le réalise."
  room names visible on the front phone — "Entrée", "Salon", "Cuisine", "Chambre",
  "Salle de bain"
  small pill near the bottom, above the lower fifth — "20 EDL gratuits"

Do not include: any superlative claim, a star rating, a comparison with another product,
a user count, a real agency name or logo.

Use the attached screenshot as the reference for the room list layout, icons and check
mark styling.
```

---

## `IMG-11` · C5 — L'IA, montrée

**Copy** — headline `L'IA rédige, vous validez` · primary `Photographiez la pièce : l'app détecte les éléments et rédige la description. Vous relisez, vous signez.`
**Reference:** `app_02_ai_room.png`

`rédige`, non `écrit`: su un pubblico professionale è la parola giusta, ed è già quella che usa la vostra scheda store. Il robottino va tolto — a un'agenzia l'IA la vendi come strumento affidabile, non come personaggio.

```
A vertical 9:16 mobile ad creative showing software writing a description by itself.

Scene: a smartphone in three-quarter perspective showing a room detail screen with a
list of detected items. One row is the focus: on the left of that row the description
field is empty with a blinking cursor, on the right the same field is already filled with
a written description — the before and the after of one field in a single frame,
connected by a subtle motion trail. Type large enough to read at thumb size.

Style: deep violet-to-indigo gradient background (#6C4CF1 → #4A3AD6), slightly
desaturated. Soft studio lighting, subtle shadows. Restrained and technical rather than
magical.

Text in the image, exactly:
  headline — "L'IA rédige, vous validez"
  primary text - "Photographiez la pièce : l'app détecte les éléments et rédige la description. Vous relisez, vous signez."
  small pill near the bottom, above the lower fifth — "20 EDL gratuits"

Do not include: a robot character or mascot of any kind, glowing magical effects,
sparkles, dense or small text, more than one highlighted field.

Use the attached screenshot as the reference for the room detail screen, its rows, its
element icons and its colors.
```

---

# Riepilogo del copy B2B

| # | Headline (FR) | Primary text (FR) |
|---|---|---|
| C1 | `20 EDL gratuits` | Testez sur vos 20 prochains états des lieux. Sans abonnement, sans engagement. |
| C2 | `Moins de temps sur site` | Un état des lieux complet réalisé sur place, sans reprise au bureau ni saisie en double. |
| C3 | `Signé, conforme, archivé` | Signature des deux parties et PDF conforme loi Alur, archivé et retrouvable sur tous vos mandats. |
| C4 | `La même méthode sur tous vos mandats` | Pièce par pièce, photo par photo : le même état des lieux, quel que soit le collaborateur qui le réalise. |
| C5 | `L'IA rédige, vous validez` | Photographiez la pièce : l'app détecte les éléments et rédige la description. Vous relisez, vous signez. |

Proposta Growth, da validare parola per parola con Brand. È lo **step 1** dei next steps del deck, e l'unico che blocca la produzione.

---

# Appendice — le esecuzioni divergenti, fuori dal deck

Tolte dal .pptx il 12/08: il deck chiede una sola esecuzione per concept. Restano qui perché sono lavoro fatto e perché servono se un canonico non convince in riunione. Non hanno un ID `IMG` — non c'è un buco nel deck che le aspetta.

**D1 · C1, la pila di mandati** — una pila di rapporti finiti, cinque separati e a fuoco in primo piano, il resto che sfuma. Nessun telefono, nessun numerone. `20 EDL gratuits` in corpo normale. Reference `app_04_pdf.png`. La quantità si suggerisce, non si conta — e un `20` gigante leggerebbe come saldo e-commerce.

**D2 · C2, tre step in un frame** — tre telefoni in fila, numerati 1-2-3, didascalie `Sur place` → `Pré-rempli` → `Signé et archivé`. Fondo viola piatto, luce uniforme, niente prop. Reference `app_02_ai_room.png`, `app_03_rooms.png`, `app_05_signature.png`. Dimostra la semplicità col **numero di passaggi** invece che col cronometro.

**D3 · C3, la notifica** — lockscreen a tutto schermo, wallpaper fotografico di un appartamento vuoto, una sola notifica: titolo `12 rue de la Paix`, corpo `État des lieux signé par les deux parties · PDF archivé`. Esce dal viola di proposito. L'indirizzo al posto del nome dell'app è il dettaglio B2B: una notifica intestata a **un mandato** dice gestione di portafoglio.

**D4 · C4, sei mandati** — griglia 2 × 3 di schede immobile, ognuna con icona, indirizzo e spunta verde. Nessun telefono. Indirizzi: `12 rue de la Paix`, `45 av. Victor Hugo`, `8 rue des Lilas`, `23 bd Saint-Michel`, `5 place Bellecour`, `17 rue Gambetta`. Sei stanze dicono un appartamento, sei indirizzi dicono un portafoglio.

**D5 · C5, la domanda a tutto schermo** — tipografia pura su viola piatto: `Qui rédige vos états des lieux ?`, due bottoni `Vos collaborateurs` / `L'IA`. Niente telefono, niente prop. Mette l'IA nella posizione di **risposta** invece che di funzionalità, e trasforma la domanda in una domanda di costo interno.

Se ne recuperi una, va rimessa nel deck via `execution_slide()` in `build_meta_creatives_deck.py` — non incollata a mano nel .pptx.

---

# Cosa resta aperto

| # | Cosa | Chi |
|---|---|---|
| 1 | **Validare il copy FR** parola per parola — blocca la produzione | Growth + Brand |
| 2 | Generare i 5 mockup `IMG-07` … `IMG-11` | Alessandro |
| 3 | Catturare i 6 riquadri dell'inspiration board | Alessandro |
| 4 | Screenshot dal telefono con una lista mandati lunga, a sostituire `app_01_home.png` | Alessandro |

Sul punto 1 c'è una cosa da non perdere di vista in riunione: i numeri sulla slide 3 vengono da Apple Ads e Google Ads su traffico **non segmentato per tipo di utente**. Reggono i cinque concept come ipotesi e ne ordinano la priorità, ma nessuno di quei dati distingue un'agenzia da un privato. Il deck lo dichiara nella riga sotto la tabella.

---

# Come si incollano nel deck

Ogni riquadro rosa è una forma PowerPoint: selezionala, `Format Picture → Fill → Picture`, oppure cancellala e incolla l'immagine allo stesso posto. I riquadri della slide 4 sono 190 × 104 pt, quelli delle slide execution sono 158 × 280 pt (già 9:16).

**Non modificare il .pptx per cambiare il testo.** Si rigenera:

```bash
cd work/growth/app-needs
.venv/bin/python build_meta_creatives_deck.py
```

Rigenerando si perdono le immagini incollate — quindi incollale **per ultime**, dopo che il copy è validato con Brand.
