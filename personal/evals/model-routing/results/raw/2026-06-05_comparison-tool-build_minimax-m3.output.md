Let me analyze the requirements carefully:

1. Single self-contained HTML file with inline CSS/JS
2. No external CDN/fonts/network calls
3. Italian language
4. Comparison tool for energy offers
5. Use only the provided data
6. Show punteggio_editoriale as given, don't recompute
7. Filters: tipo fisso/variabile, partner/non-partner
8. Sort: by stima mensile, by punteggio editoriale
9. Compare 2+ offers side by side
10. Show price/stima mensile, reviews (rating + n_recensioni), and punteggio_editoriale
11. Production-grade, distinctive design - NOT generic AI bootstrap look
12. Good typography, spacing, color, hierarchy, responsive, hover/active states

Let me design this carefully. I want to create something that feels like a real Papernest quality tool:

**Design approach:**
- Editorial, magazine-style typography (system fonts, large headlines, careful weight contrast)
- Warm but professional color palette - maybe a deep ink/charcoal with a warm accent (amber/terracotta for "luce"/light theme)
- Card-based layout with clear hierarchy
- Use a custom grid that emphasizes comparison
- Sticky filter bar
- Side-by-side comparison drawer/panel

**Color palette ideas:**
- Background: warm off-white #F7F4EE or #FAF7F2
- Primary text: #1A1A1A
- Accent: deep warm amber/orange like #D97757 or a deep teal
- Subtle: #6B6B6B
- Highlight for scores: maybe gold for high scores

Let me think about typography. I'll use a system font stack with strong hierarchy. Maybe use Georgia/serif for editorial headers, and sans-serif for data.

**Layout:**
- Header with title, subtitle, key meta
- Sticky filter/sort toolbar
- Grid of offer cards
- Floating compare bar at bottom when items selected
- Compare modal/drawer that opens with side-by-side view

Let me think about the data display per card:
- Fornitore name
- Offer name
- Tipo (fisso/variabile) badge
- Partner badge
- Big number: stima mensile €XX
- Rating: stars + numeric
- N recensioni
- Punteggio editoriale (as a circular progress or bar)
- Select/compare button

For comparison view:
- Modal or sliding panel
- Side by side with rows for each attribute
- Highlight differences/winner

Let me code this up. I'll be careful to:
- Use only the data provided
- Not recompute punteggio_editoriale
- Make it work offline
- Make it look distinctive, not generic

Let me write the code now. I'll aim for a high-quality, polished result.

Design decisions:
- Color: ink #1A1A1A, paper #F8F5EE, accent #D4673F (warm terracotta), sage #6B8E7F for secondary, muted text #6B6B6B
- Typography: 'Georgia', serif for display; -apple-system stack for UI
- Layout: asymmetric, editorial

Let me start coding.

Actually, let me think about the comparison experience more carefully. A good approach:
1. Each card has a "Confronta" toggle button
2. When 2+ selected, a sticky bar appears at bottom showing count + "Confronta selezionate" button
3. Clicking opens a side-by-side comparison view (could be a fullscreen overlay or expanding drawer)
4. In comparison, each column is an offer, rows are: fornitore, tipo, prezzo kWh, quota fissa, stima mensile, rating, n recensioni, punteggio editoriale
5. Best value highlighted in each row (but be careful not to over-recommend)

Let me also think about sort options. The user said at least by stima mensile and by punteggio editoriale. I'll add more: by rating, by prezzo kWh. Default sort by punteggio editoriale descending since it's the editorial pick.

Filter: tipo (tutti/fisso/variabile), partner (tutti/solo partner/solo non partner)

Let me write the HTML now.

I'll structure it like:
```
- Header (brand mark, title, meta line)
- Controls bar (filters, sort, count)
- Cards grid
- Selection bar (when items selected)
- Compare modal (hidden by default)
```

For the rating display, I want a nice visual. Maybe filled dots or stars. Let me use stars but custom-styled.

For punteggio_editoriale, a circular progress or horizontal bar would be nice.

Let me also add a "highlighted differences" feature in comparison - using color to mark best in row.

One more thing: the consumo_riferimento_kwh_anno is 2700. I should show this in the meta so users understand the estimate.

OK let me code this up. I'll aim for ~600-800 lines of polished code.

```html
<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Confronta Offerte Luce — Mercato Libero</title>
<style>
  :root {
    --ink: #14110F;
    --ink-soft: #2B2724;
    --paper: #F7F3EA;
    --paper-deep: #EFE9DC;
    --line: #D9D2C2;
    --muted: #7A7066;
    --accent: #C2522A;
    --accent-soft: #E8C9B5;
    --sage: #4F6B5E;
    --gold: #B8862A;
    --good: #4F6B5E;
    --warn: #B8862A;
    --bad: #A03A2C;
    --shadow: 0 1px 0 rgba(20,17,15,0.04), 0 8px 24px -12px rgba(20,17,15,0.12);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: var(--paper); color: var(--ink); }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', system-ui, sans-serif;
    font-size: 15px;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    min-height: 100vh;
  }
  .serif { font-family: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, 'Times New Roman', serif; }
  
  .shell { max-width: 1280px; margin: 0 auto; padding: 0 32px; }
  
  /* Header */
  header.top {
    padding: 28px 0 24px;
    border-bottom: 1px solid var(--line);
    margin-bottom: 24px;
  }
  .top-row { display: flex; align-items: baseline; justify-content: space-between; gap: 24px; flex-wrap: wrap; }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-mark { 
    width: 36px; height: 36px; border-radius: 50%;
    background: var(--ink); color: var(--paper);
    display: grid; place-items: center;
    font-family: 'Iowan Old Style', Georgia, serif; font-weight: 700; font-size: 18px;
  }
  .brand-name { font-weight: 600; letter-spacing: -0.01em; }
  .brand-sub { font-size: 12px; color: var(--muted); letter-spacing: 0.06em; text-transform: uppercase; }
  
  .meta-line { font-size: 12px; color: var(--muted); letter-spacing: 0.04em; text-transform: uppercase; }
  
  /* Hero */
  .hero { padding: 12px 0 32px; max-width: 820px; }
  h1.title {
    font-family: 'Iowan Old Style', Georgia, serif;
    font-weight: 500;
    font-size: clamp(34px, 5vw, 52px);
    line-height: 1.05;
    letter-spacing: -0.02em;
    margin-bottom: 12px;
  }
  h1.title em { font-style: italic; color: var(--accent); }
  .subtitle { font-size: 17px; color: var(--ink-soft); max-width: 620px; }
  
  /* Controls */
  .controls {
    display: flex; align-items: center; gap: 24px; flex-wrap: wrap;
    padding: 16px 0;
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
    margin-bottom: 28px;
    position: sticky; top: 0; background: var(--paper); z-index: 10;
  }
  .control-group { display: flex; align-items: center; gap: 10px; }
  .control-label { font-size: 11px; color: var(--muted); letter-spacing: 0.1em; text-transform: uppercase; }
  .seg { display: inline-flex; border: 1px solid var(--line); border-radius: 999px; padding: 3px; background: var(--paper-deep); }
  .seg button {
    border: 0; background: transparent; color: var(--ink-soft);
    font: inherit; font-size: 13px; padding: 6px 14px; border-radius: 999px;
    cursor: pointer; transition: all 0.15s ease;
  }
  .seg button:hover { color: var(--ink); }
  .seg button.active { background: var(--ink); color: var(--paper); }
  
  .results-count { margin-left: auto; font-size: 13px; color: var(--muted); }
  .results-count strong { color: var(--ink); font-weight: 600; }
  
  /* Cards grid */
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
    padding-bottom: 120px;
  }
  
  .card {
    background: #FFFCF5;
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 22px 22px 18px;
    position: relative;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    display: flex; flex-direction: column;
  }
  .card:hover { transform: translateY(-2px); box-shadow: var(--shadow); border-color: #C8BFA8; }
  .card.selected { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent), var(--shadow); }
  
  .card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 16px; }
  .fornitore { font-size: 13px; color: var(--muted); letter-spacing: 0.02em; }
  .offerta { font-family: 'Iowan Old Style', Georgia, serif; font-size: 19px; font-weight: 500; line-height: 1.2; margin-top: 2px; }
  
  .select-btn {
    flex-shrink: 0;
    width: 30px; height: 30px; border-radius: 50%;
    border: 1.5px solid var(--line);
    background: var(--paper); color: transparent;
    display: grid; place-items: center;
    cursor: pointer; transition: all 0.15s ease;
  }
  .select-btn:hover { border-color: var(--ink); }
  .card.selected .select-btn { background: var(--accent); border-color: var(--accent); color: white; }
  
  .badges { display: flex; gap: 6px; margin-bottom: 18px; flex-wrap: wrap; }
  .badge {
    font-size: 10.5px; letter-spacing: 0.08em; text-transform: uppercase;
    padding: 4px 9px; border-radius: 4px; font-weight: 600;
    display: inline-flex; align-items: center; gap: 5px;
  }
  .badge-fisso { background: #E8E2D0; color: #5B4D2D; }
  .badge-variabile { background: #DDD9C7; color: #4D4226; }
  .badge-partner { background: var(--ink); color: var(--paper); }
  .badge-pun { background: #E5E0D0; color: #4A3D1F; }
  
  .price-block {
    padding: 18px 0;
    border-top: 1px dashed var(--line);
    border-bottom: 1px dashed var(--line);
    margin-bottom: 18px;
  }
  .price-label { font-size: 11px; color: var(--muted); letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 4px; }
  .price-value {
    font-family: 'Iowan Old Style', Georgia, serif;
    font-size: 38px; font-weight: 500; letter-spacing: -0.02em;
    line-height: 1; color: var(--ink);
  }
  .price-value .euro { font-size: 22px; vertical-align: top; line-height: 1; padding-top: 2px; }
  .price-value .per { font-size: 14px; color: var(--muted); font-style: italic; font-family: Georgia, serif; margin-left: 4px; font-weight: 400; }
  .price-sub { font-size: 12px; color: var(--muted); margin-top: 6px; }
  .price-sub strong { color: var(--ink-soft); font-weight: 500; }
  
  .meta-row {
    display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
    margin-bottom: 16px;
  }
  .meta-item { }
  .meta-key { font-size: 10.5px; color: var(--muted); letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 4px; }
  .meta-val { font-size: 14px; color: var(--ink); display: flex; align-items: center; gap: 4px; }
  
  .stars { display: inline-flex; gap: 1px; color: var(--gold); font-size: 13px; line-height: 1; }
  .stars .empty { color: var(--line); }
  .rating-num { font-weight: 600; }
  .rating-count { color: var(--muted); font-size: 12px; }
  
  .score-bar {
    background: var(--paper-deep);
    border-radius: 6px;
    padding: 10px 12px;
    display: flex; align-items: center; gap: 10px;
  }
  .score-track { flex: 1; height: 6px; background: rgba(20,17,15,0.08); border-radius: 99px; overflow: hidden; }
  .score-fill { height: 100%; background: var(--ink); border-radius: 99px; transition: width 0.4s ease; }
  .score-num { font-family: 'Iowan Old Style', Georgia, serif; font-size: 18px; font-weight: 500; }
  .score-num small { font-size: 11px; color: var(--muted); font-weight: 400; margin-left: 1px; }
  .score-label { font-size: 10.5px; color: var(--muted); letter-spacing: 0.08em; text-transform: uppercase; }
  
  /* Selection bar */
  .selbar {
    position: fixed; left: 0; right: 0; bottom: 0;
    background: var(--ink); color: var(--paper);
    padding: 16px 24px;
    z-index: 50;
    transform: translateY(100%);
    transition: transform 0.25s ease;
  }
  .selbar.open { transform: translateY(0); }
  .selbar-inner { max-width: 1280px; margin: 0 auto; display: flex; align-items: center; gap: 16px; }
  .selbar-count { font-family: 'Iowan Old Style', Georgia, serif; font-size: 17px; }
  .selbar-count strong { color: var(--accent-soft); }
  .selbar-chips { display: flex; gap: 6px; flex-wrap: wrap; flex: 1; }
  .chip { background: rgba(255,255,255,0.1); padding: 4px 10px; border-radius: 99px; font-size: 12px; display: flex; align-items: center; gap: 6px; }
  .chip-x { cursor: pointer; opacity: 0.7; }
  .chip-x:hover { opacity: 1; }
  .btn-primary {
    background: var(--accent); color: white; border: 0; padding: 12px 22px;
    border-radius: 99px; font: inherit; font-size: 14px; font-weight: 500;
    cursor: pointer; transition: background 0.15s ease;
  }
  .btn-primary:hover { background: #B04724; }
  .btn-primary:disabled { background: rgba(255,255,255,0.2); cursor: not-allowed; }
  .btn-ghost