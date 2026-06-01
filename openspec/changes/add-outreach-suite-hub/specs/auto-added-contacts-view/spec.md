## ADDED Requirements

### Requirement: Tab contatti auto-aggiunti
La dashboard di `outreach-publishers` SHALL esporre un tab che lista i contatti con `enrichment_source = 'journalist-finder'`, mostrando per ciascuno almeno nome, publisher ed email e la `created_at` (data di aggiunta).

#### Scenario: Visualizzazione contatti auto-aggiunti
- **WHEN** l'utente apre il nuovo tab della dashboard
- **THEN** vede l'elenco dei soli contatti auto-aggiunti con la rispettiva `data_added`

#### Scenario: Nessuno stato outreach
- **WHEN** l'utente guarda una riga del tab
- **THEN** NON è presente alcuna colonna di stato outreach o data di contatto (solo `data_added`)

#### Scenario: Contatti curati a mano esclusi
- **WHEN** esistono contatti senza flag `auto_added`
- **THEN** non compaiono in questo tab
