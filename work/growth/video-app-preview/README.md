# Video App Preview — EDL by papernest (FR, iOS)

Data: 2026-09-03
Owner: Alessandro (produzione in solitaria: registrazione, montaggio, export, upload)
Mercato: Francia, storefront App Store FR, locale `fr-FR` sola
App: EDL (état des lieux) — iOS `États des lieux - papernest`

Cartella nuova, non ancora versionata. Qui vive tutto il materiale del video: brief, storyboard, script di export, note di produzione. Gli asset pesanti (registrazioni, render, .mp4) restano fuori repo (vedi § Struttura).

---

## 1. Obiettivo

Un app preview per la scheda App Store FR, **15–25 secondi**, che porti chi guarda dentro il flusso reale dell'app dalla foto di una pièce alla firma, e lo faccia venire voglia di fare il primo état des lieux subito.

Due varianti dallo stesso storyboard:

| Variante | Dove va | Cosa contiene | Vincolo |
|---|---|---|---|
| **A — In-app** | App Store (product page + search results) | 100% screen capture dell'app + transizioni + overlay testo | Guideline 2.3.4: **solo** screen capture, niente live action |
| **B — Live action** | Meta ads, Google App Campaigns, Play promo video (YouTube), LinkedIn | Apertura live action (persona in una pièce, zoom nel telefono) generata con Higgsfield → poi stesso flusso in-app della A | Play: ≥80% del video deve essere UX reale dell'app |

Ordine di produzione: **prima la A**. La B riusa il montaggio della A e aggiunge solo l'apertura.

## 2. Target e problema

**Target B2B** (deciso 2026-08-12, vale per tutto `work/growth/`): agences immobilières + administrateurs de biens, in seconda battuta propriétaires bailleurs. Il locataire compare nel flusso (firma) ma non è il buyer.

Tre problemi che l'app risolve, in ordine di priorità per il video:

1. **Plus vite** — EDL più rapido (foto + IA che prepara la descrizione).
2. **Plus simple** — EDL più facile (pièce par pièce, progression chiara, niente carta né ressaisie).
3. **Plusieurs biens** — gestione di più EDL / biens in un posto solo (historique, riutilizzo dell'EDL d'entrée per la sortie).

Il 3 è quello che parla alle agenzie; il 1 è quello che si vede meglio in 20 secondi. Il video mostra 1 e 2, allude al 3 nella chiusura.

## 3. Arco psicologico (dalle note)

Quattro leve, nell'ordine in cui devono scattare:

1. **Immersione** — chi guarda deve sentirsi *nella* situazione: in una pièce, telefono in mano, EDL da fare adesso.
2. **Meraviglia** — sorpresa nel vedere come funziona (la foto che diventa descrizione). Il video stesso deve sembrare curato.
3. **Frenesia** — voglia di provare il primo EDL subito dopo.
4. **Bolla** — tutto il video è un unico viaggio fluido, senza stacchi bruschi: una sola camera che scorre, transizioni morbide, ritmo costante.

Tono: **professionale, coerente, affidabile**. Niente effetti da consumer app, niente emoji, niente "wow" gratuiti. Deve trasmettere qualità e cura senza dichiararle.

Nota di realismo dalle note: non serve un video da Oscar. Serve che qualità, pensiero e creatività *si vedano* nel video, non che ci siano soltanto.

## 4. Struttura narrativa

Un solo flusso, senza tagli concettuali: **pièce → foto → IA → pièce suivante → signature → PDF → (loop)**.

Il vincolo Apple (solo screen capture) si risolve così: il primo frame non è una persona che fotografa una stanza, è **il viewfinder della fotocamera dentro l'app** che inquadra una pièce reale. È screen capture legittima (la UI dell'app è a schermo), ma l'occhio vede una stanza vera → immersione senza violare la regola. Nella variante B, questo stesso frame è il punto in cui lo zoom live action "entra" nel telefono.

Chiusura a loop: l'ultimo frame (PDF firmé) sfuma sul primo (viewfinder). Sull'App Store i preview in autoplay ripartono da capo: il loop rende il riavvio invisibile e rinforza la "bolla".

### Storyboard draft — Variante A (target ~20 s)

Copy FR provvisorio, da validare con Brand. Overlay brevi (≤ 5 parole), leggibili senza audio.

| # | t | Schermata app | Azione a schermo | Overlay FR | Transizione → |
|---|---|---|---|---|---|
| 1 | 0–3 s | Camera in-app (AI photo) che inquadra un salon | Scatto foto | *(nessuno: lasciare respirare l'immagine)* | dissolvenza morbida |
| 2 | 3–7 s | `app_02_ai_room` → `app_02_ai_writes_description` | L'IA rileva gli elementi e scrive la descrizione, testo che appare progressivamente | **L'IA rédige pour vous** | scroll continuo |
| 3 | 7–10 s | `app_03_rooms_progression` | Salon ✓, passaggio a Cuisine, progress bar avanza | **Pièce par pièce** | swipe laterale |
| 4 | 10–13 s | `app_03_rooms_grid` | Vista di tutte le pièces, la maggior parte completate | **Tout est sauvegardé** | zoom-in |
| 5 | 13–16 s | `app_05_signature` | Firma del locataire tracciata a dito | **Signature sur place** | dissolvenza |
| 6 | 16–19 s | `app_07_phone_signed_pdf` / `app_04_pdf` | PDF generato, scroll rapido del rapporto | **Rapport PDF, conforme loi Alur** | fade |
| 7 | 19–21 s | End frame brand | Logo papernest + "États des lieux" | *(logo)* → dissolve sul frame 1 per il loop | — |

Riferimenti visivi per ogni schermata: `../app-needs/assets/app/` (nomi file nella colonna "Schermata app"). Sono screenshot statici: il video va **registrato** dal device, non animato dai PNG.

**Poster frame**: default Apple = frame a 5 s. Con questo storyboard cade sull'IA che scrive la descrizione: bene, è il momento "meraviglia". Se il montaggio cambia, impostarlo a mano in App Store Connect (cambiarlo su un preview già approvato richiede nuova review).

**Cosa NON mostrare** (decisioni prese):

- **`20 EDL gratuits`** e qualsiasi riferimento a crediti, prezzo, promo: **fuori**. Coerente con il pacchetto ASO Play del 2026-08-28. Apple vieta prezzi specifici nei preview (variano per regione) e la Guideline 2.3.7 esclude "prices, terms" dai metadata. L'offerta resta nei paid ads.
- Login/onboarding, splash, schermate vuote.
- Dati personali reali: usare l'account demo di Design (nomi, indirizzi, locataire fittizi).
- Riferimenti stagionali o date.

**Cosa dichiarare**: se una feature mostrata richiede acquisto (crediti oltre i 20 inclusi) o login, Apple chiede di dirlo nel preview (overlay o end frame). Da verificare con Product cosa è gated: se il flusso mostrato è interamente disponibile con i crediti inclusi, basta una riga nell'end frame tipo *"Crédits supplémentaires disponibles en achat intégré"*. Decidere prima del montaggio finale.

## 5. Specifiche tecniche Apple (ufficiali)

Fonti: `developer.apple.com/app-store/app-previews/`, `developer.apple.com/help/app-store-connect/reference/app-preview-specifications`, App Review Guidelines § 2.3. Verificate il 2026-09-03.

### Contenuto (Guideline 2.3.4 + pagina App Previews)

- "Previews may only use video screen captures of the app itself." Ammessi: narrazione, overlay video o testuali "to help explain anything that isn't clear from the video alone".
- **Vietato live action**: niente persone che interagiscono col device, niente over-the-shoulder, niente dita che toccano lo schermo.
- Footage catturato **sul device**, alla risoluzione nativa della UI (non zoom).
- Testo leggibile, a schermo abbastanza a lungo da leggerlo.
- Niente prezzi specifici, niente riferimenti stagionali.
- Transizioni semplici (dissolvenze, fade). Evitare transizioni che suggeriscono funzionalità inesistenti.
- Grafica e hotspot di tocco ammessi per mostrare l'interazione.
- Contenuto adatto a tutte le età; solo materiale di cui si hanno i diritti (musica inclusa, per tutti i territori).
- **Obbligo di disclosure**: in-app purchase, abbonamento, login richiesto → nel footage o nell'end frame.
- Autoplay **con audio muto** di default; se l'utente ha disattivato l'autoplay vede il poster frame.
- Fino a **3 preview per lingua** per product page. Appaiono nella product page e nei risultati di ricerca.

### File

| Spec | Valore |
|---|---|
| Durata | **min 15 s, max 30 s** |
| Peso massimo | 500 MB |
| Frame rate | max **30 fps**, progressivo |
| Orientamento | portrait o landscape (iPhone) |
| Poster frame default | 5 s |
| Codec video H.264 | 10–12 Mbps target, fino a High Profile Level 4.0; `.mov` `.m4v` `.mp4` |
| Codec video ProRes 422 HQ | VBR ~220 Mbps, `.mov` sola |
| Audio | stereo obbligatorio, 256 kbps AAC (H.264) o PCM/AAC (ProRes); 44.1 o 48 kHz; tutte le tracce abilitate |
| Config stereo | 1 traccia 2 canali L/R, oppure 2 tracce mono L/R |

Nota audio: anche se il video è pensato muto, il file deve avere una traccia audio stereo valida. Esportare con traccia silenziosa o con letto musicale leggero (di cui si hanno i diritti). Il letto musicale non è obbligatorio: la decisione presa è **muted-first**, il messaggio sta tutto negli overlay.

### Risoluzioni iPhone (portrait) e fallback

| Display | Portrait | Modelli (esempi) | Se manca |
|---|---|---|---|
| **6.9"** | **886 × 1920** | 17 Pro Max, 16 Pro Max, 16 Plus, 15 Pro Max, 14 Pro Max, iPhone Air | — |
| 6.5" | 886 × 1920 | 14 Plus, 13/12/11 Pro Max, 11, XS Max, XR | usa 6.9" scalato |
| 6.3" | 886 × 1920 | 17 Pro, 17, 16 Pro, 16, 15 Pro, 15, 14 Pro | usa 6.5" scalato |
| 6.1" | 886 × 1920 | 16e, 14, 13, 13 mini, 12, 11 Pro, XS, X | usa 6.5" scalato |

**Conseguenza pratica**: **un solo master 886 × 1920 portrait caricato sul 6.9"** copre tutti gli iPhone moderni via fallback a cascata. Il 5.5" e 4.7" (16:9) sono legacy: per coprirli servirebbe un secondo export, ma l'app probabilmente non gira più su quei device. Verificare il deployment target iOS con Product; se ≥ iOS 16, ignorarli.

iPad: **fuori scope** (deciso: solo iPhone). Se in futuro l'app supporta iPad, servono export 1200 × 1600 separati.

### Registrazione

Apple indica QuickTime Player su macOS con device via USB (File → Nuova registrazione filmato → sorgente iPhone), oppure iMovie / Final Cut Pro. La registrazione nativa su iPhone 16 Pro Max esce a 1320 × 2868 (19.5:9): stessa proporzione di 886 × 1920, scala senza crop.

Best practice non obbligatorie ma che fanno "store": status bar pulita (ora 9:41, batteria piena, segnale pieno — su iOS si ottiene con Xcode `xcrun simctl status_bar` sul simulatore, o si maschera in post), nessuna notifica, modalità Non disturbare attiva, luminosità al massimo.

## 6. Google Play — promo video (per la variante B)

Fonte: `support.google.com/googleplay/android-developer/answer/9866151`. Il Play promo video è un altro oggetto: è un **link YouTube**, non un upload.

- URL di un singolo video YouTube (non playlist/canale, niente parametri tipo timecode).
- Privacy **public o unlisted**, mai private. Embeddable. Monetizzazione **disattivata**. Nessuna age restriction.
- Portrait o landscape entrambi supportati. Autoplay inline muto **solo i primi 30 s** → tenerlo corto.
- Almeno l'**80% del video deve mostrare l'esperienza reale** dell'app → nella variante B l'apertura live action va tenuta a ~3–4 s su 20.
- Core features nei primi 10 s. Localizzare UI e audio. Sottotitoli consigliati.
- Niente claim di performance ingannevoli, niente CTA tipo "Téléchargez maintenant".
- Il **feature graphic** fa da cover: l'utente vede il feature graphic con play button sopra. Va coerente col primo frame del video. Ricordare: feature graphic **senza** `20 EDL gratuits` (vedi `../app-needs/ASO-GOOGLE-PLAY-DEPLOY-FR.md`).

## 7. Variante B — apertura live action (Higgsfield)

Strumento scelto: **Higgsfield** (image-to-video con movimenti camera cinematici). Serve per i primi ~3–4 s e basta.

Shot immaginato nelle note: una donna nera in una pièce, telefono in mano, inquadra la stanza per la foto IA. La camera si avvicina al telefono, lo schermo del telefono riempie il frame → **match cut** sul frame 1 della variante A (viewfinder in-app). Da lì il montaggio è identico alla A.

Punti aperti per Higgsfield:

- Il frame di arrivo dello zoom deve **combaciare** con la registrazione reale dell'app (stessa pièce o pièce credibile, stesso orientamento, stesso punto di scatto). Generare prima la registrazione A, poi usare un suo frame come reference per Higgsfield.
- Mani e device generati devono sembrare un iPhone reale senza esserlo (loghi Apple = IP altrui). Inquadrare stretto sullo schermo.
- Coerenza persona: se servono più shot, usare un character reference fisso.
- Tono B2B: abbigliamento professionale, pièce curata ma vera (appartamento da consegnare, non showroom).

## 8. Pipeline di produzione

Tutto in solitaria, con Design come fornitore di account demo.

1. **Accesso demo** — chiedere a Design l'account con dati demo (bien, pièces, locataire fittizio in FR). Verificare che il flusso completo (foto IA → signature → PDF) sia percorribile senza crediti mancanti.
2. **Registrazione** — iPhone 6.9" via QuickTime, una registrazione per scena, ripetute finché pulite. Cartella locale `~/video-app-preview-raw/` (fuori repo).
3. **Montaggio A** — timeline ~20 s: ritmo costante, transizioni solo dissolve/fade/swipe, overlay FR come da storyboard, end frame logo, loop. Tool: iMovie / Final Cut / DaVinci (a scelta). Export 886 × 1920, H.264 10–12 Mbps, 30 fps, AAC stereo 256 kbps.
4. **Check pre-upload** — durata 15–30 s, peso < 500 MB, niente prezzi/crediti, niente dati personali, disclosure IAP se serve, poster frame scelto.
5. **Upload** — App Store Connect → versione app → Previews and Screenshots → iPhone 6.9" → `fr-FR`. Il preview va in review insieme ai metadata.
6. **Variante B** — Higgsfield per l'apertura, match cut sul frame 1, stesso montaggio. Export separati: 9:16 per Meta/Play, 16:9 o 1:1 per GAC se serve (da confermare con i requisiti asset Google, fuori scope qui).
7. **Play** — carico su YouTube (unlisted, no ads), link in Play Console.

Misura dopo il deploy: conversion rate product page su App Store Connect (Analytics → Metrics → Conversion Rate, storefront FR), confrontato con le 4 settimane precedenti. Non è un A/B: Apple lo permette solo con Product Page Optimization, che si può attivare in seguito **sul solo preview** come test isolato.

## 9. Struttura cartella

```
video-app-preview/
├── README.md              ← questo file (brief + specs + pipeline)
├── storyboard.csv         ← storyboard scena per scena (import in Google Sheets), copy FR da validare
├── scripts/               ← (eventuale) ffmpeg export/check
└── .tmp/                  ← throwaway locale, non committato
```

Registrazioni, render, .mp4 e output Higgsfield: **fuori repo** (`~/video-app-preview-raw/`). Nel repo solo testo e script.

## 10. Decisioni prese (2026-09-03)

- Due varianti: A in-app (store), B live action (ads/Play). A prima.
- Produzione: Alessandro solo. Design fornisce solo l'account demo.
- Muted-first: nessun VO; overlay testo portano il messaggio. Traccia audio stereo comunque nel file (requisito formato).
- Solo iPhone, solo `fr-FR`. Master unico 886 × 1920 su 6.9".
- `20 EDL gratuits` e prezzi fuori dal video.
- Flusso confermato: home → nouvel EDL → pièces → photo IA → description → signature → PDF.
- Higgsfield per l'apertura live action della B.

## 11. Da chiarire

- Deployment target iOS (per decidere se servono export 5.5"/4.7" legacy).
- Cosa è gated da IAP nel flusso mostrato → testo disclosure end frame.
- Copy FR degli overlay: validazione Brand (come già per gli screenshot, `../app-needs/PHOTO-CHECKLIST.md` § "Testo ancora da completare").
- Letto musicale: sì/no, e da quale libreria con diritti worldwide.
- Se caricare anche un secondo preview (fino a 3 per lingua): es. uno sul "plusieurs biens" per le agenzie.
