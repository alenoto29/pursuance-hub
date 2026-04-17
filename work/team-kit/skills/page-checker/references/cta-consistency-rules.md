# CTA Consistency — Reference

Rules for auditing Call-To-Action coherence with page intent. Pillar 5 of page-checker.

## What's a CTA

- Buttons ("Attiva ora", "Chiama Papernest", "Richiedi callback")
- Phone callout boxes with number
- Email/form submission prompts
- Sticky/floating banners
- In-text imperative with link ("Scopri le tariffe", "Confronta ora")

Not a CTA: generic internal link in body prose (that's pillar 4).

---

## Intent extraction

From H1, extract primary intent:

| Intent type | H1 signal | Expected CTA |
|---|---|---|
| Compare | "confronta", "migliori", "offerte [X]" | Comparator / callback for advice |
| Attivare | "attiva", "come attivare" | Direct activation / call |
| Informare | "cos'e", "come funziona" | Soft CTA (read more, related) |
| Calcolare | "quanto costa", "simulatore" | Calculator / callback |
| Trasloco | "voltura", "subentro", "trasloco" | Process-specific call |

**Check C1**: CTA text aligned with intent? 
- H1 "Offerte luce gas dual" + CTA "Attiva la migliore offerta **luce**" → **Mismatch Medio** (dual page, CTA says luce only)

---

## Coherence checks

### C1. Topic match

CTA text must mention or clearly imply the page topic.

- H1 "Offerte seconda casa" + CTA "Attiva l'offerta giusta per te" → weak but OK (generic)
- H1 "Offerte seconda casa" + CTA "Trova l'offerta luce per la casa principale" → Critico (contradictory)

### C2. Consistency across CTAs

If multiple CTAs exist on same page, they must:
- Use consistent wording (not "Attiva ora" in one box, "Parla con un esperto" in another, "Chiama subito" in third, without a reason)
- Point to consistent actions (all call, or all form, or clearly differentiated: "Chiama" vs "Richiedi callback" is OK)
- Use consistent phone number / email (different numbers per section = Critico unless explicitly explained)

### C3. Phone number validity

Extract all phone numbers. Check:
- Format is Italian valid (`+39`, prefix, landline or mobile pattern)
- Number matches papernest.it official contact page
- "Numero verde" claim only if number starts with 800

Every phone number must be fact-checked against `https://www.papernest.it/contact/` (or current official source).

### C4. Hours consistency

If CTA box displays hours, they must match papernest official:
- Reference: `https://www.papernest.it/contact/`
- Historical finding (2026-04): ufficiale "Lun-Gio 8:30-21:00, Ven 8:30-19:00, Sab 9:30-17:30". Pagine di molte landing dicono erroneamente "Lun-Ven 9:00-20:00, Sab 9:00-17:00".
- Always verify against the live contact page at audit time.

### C5. CTA density

Per page:
- 1 CTA = under-served (medium-to-long page should have at least 2)
- 2-4 CTAs = OK (top, mid, bottom)
- 5+ CTAs with same wording = over-solicitation (Medio, UX issue)

### C6. Friction statements near CTA

A CTA followed by contradictory copy = low conversion.

- CTA "Attiva in 2 minuti" + next paragraph "Il processo di attivazione richiede 7-10 giorni lavorativi" → Medio (mixed message)
- Generic "Chiamaci" without hours nearby → Basso

### C7. Legal/compliance proximity

For energy offers:
- Near CTA that triggers activation, must be clear opt-out / recesso mention OR link to it
- Near price claims, data validity must be visible (no "attiva a 0,10 €/kWh" without date)

---

## Output format

```markdown
## 5. CTA Consistency

### Intent extracted from H1
- H1: "..."
- Primary intent: [Compare | Attivare | Informare | Calcolare | Trasloco]

### CTA inventory

| # | CTA text | Type (btn/call/form) | Position | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama Papernest" | call | top | 02 82 94 48 14 |

### Findings

| # | Issue | Severity | Fix |
|---|---|---|---|
| C1 | CTA says "offerta luce" on a dual page | Medio | Change to "offerta luce e gas" |
| C3 | Phone 02 82 94 48 14 not found on papernest.it/contact | Medio | Verify or replace |
| C4 | Hours in CTA box wrong (Sab 17:00 vs real 17:30) | Medio | Update to 17:30 |

### Verdict
[Consistent ✓ | Minor drift ⚠ | Misaligned ✗]
```

---

## Anti-complacency

If CTA audit returns 0 findings on a page with >= 2 CTAs:
- Re-check phone numbers against live contact page
- Re-check hours against live contact page
- Re-check each CTA text against H1 intent one more time (did the first pass miss nuance?)

Document both passes. No page is "perfect" — at least wording suggestions will exist.
