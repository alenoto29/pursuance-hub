# Spec: persistent-call-cta

## ADDED Requirements

### Requirement: CTA telefonica sempre visibile
Una CTA di assistenza telefonica SHALL restare visibile su ogni schermata del funnel (barra bottom su mobile, elemento floating su desktop) senza coprire i controlli del funnel, con messaggio tipo "Preferisci farlo al telefono? Gratis, in 5 minuti".

#### Scenario: Visibilità persistente
- **WHEN** lo user naviga qualsiasi schermata del funnel
- **THEN** la CTA telefonica è visibile e non sovrappone i campi o i bottoni attivi

#### Scenario: Chiamata diretta
- **WHEN** lo user tocca il numero
- **THEN** si apre il dialer con link `tel:` reale

### Requirement: Callback stub
La CTA SHALL offrire anche "Ti richiamiamo noi": un mini-form (nome + telefono) con validazione client-side e submit stub coerente con il resto del funnel (nessuna richiesta di rete).

#### Scenario: Richiesta callback
- **WHEN** lo user compila nome e telefono validi e invia
- **THEN** appare conferma di presa in carico simulata senza richieste di rete e il mini-form si chiude

#### Scenario: Telefono invalido
- **WHEN** il numero inserito non è un telefono plausibile
- **THEN** appare errore inline e il form non si chiude
