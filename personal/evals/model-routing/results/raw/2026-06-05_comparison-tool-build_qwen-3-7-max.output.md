```html
<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Confronto Offerte Luce — Mercato Libero</title>
<style>
  :root{
    --paper:#F6F2EA;
    --paper-2:#EFEAD f;
    --ink:#16130F;
    --ink-soft:#3A342C;
    --mute:#7B7368;
    --line:#E3DCCE;
    --line-strong:#C7BFAE;
    --coral:#E04A30;
    --coral-soft:#FBE1D9;
    --green:#2E6A48;
    --green-soft:#DCEEE3;
    --yellow:#C99522;
    --radius:6px;
    --radius-lg:12px;
    --shadow-sm:0 1px 2px rgba(22,19,15,.06);
    --shadow-md:0 6px 24px rgba(22,19,15,.10);
    --shadow-lg:0 20px 60px rgba(22,19,15,.18);
  }
  *{box-sizing:border-box}
  html,body{margin:0;padding:0}
  body{
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;
    background:var(--paper);
    color:var(--ink);
    font-size:15px;
    line-height:1.5;
    -webkit-font-smoothing:antialiased;
    min-height:100vh;
  }
  .serif{font-family:Georgia,"Times New Roman",ui-serif,serif;letter-spacing:-.01em}
  button{font-family:inherit;cursor:pointer}
  a{color:inherit}

  /* ---------- Top bar ---------- */
  .topbar{
    border-bottom:1px solid var(--line);
    background:var(--paper);
    position:sticky;top:0;z-index:40;
    backdrop-filter:saturate(140%) blur(8px);
    background:rgba(246,242,234,.88);
  }
  .topbar-in{
    max-width:1280px;margin:0 auto;padding:14px 28px;
    display:flex;align-items:center;justify-content:space-between;gap:20px;
  }
  .brand{display:flex;align-items:center;gap:12px;font-weight:700;letter-spacing:-.01em}
  .brand-mark{
    width:32px;height:32px;border-radius:8px;
    background:var(--ink);color:var(--paper);
    display:grid;place-items:center;
    font-family:Georgia,serif;font-weight:700;font-size:18px;
  }
  .brand-sub{
    font-size:12px;color:var(--mute);font-weight:500;
    text-transform:uppercase;letter-spacing:.12em;
  }
  .top-meta{font-size:12px;color:var(--mute);text-align:right;line-height:1.4}
  .top-meta b{color:var(--ink);font-weight:600}

  /* ---------- Hero ---------- */
  .hero{
    max-width:1280px;margin:0 auto;padding:48px 28px 24px;
    display:grid;grid-template-columns:1.2fr .8fr;gap:40px;align-items:end;
  }
  .hero h1{
    font-family:Georgia,serif;font-weight:400;
    font-size:clamp(34px,5vw,58px);
    line-height:1.02;letter-spacing:-.025em;margin:0 0 14px;
  }
  .hero h1 em{font-style:italic;color:var(--coral)}
  .hero p{color:var(--ink-soft);max-width:56ch;margin:0;font-size:15.5px}
  .hero-meta{
    display:flex;flex-wrap:wrap;gap:18px;
    padding:18px 20px;border:1px solid var(--line);border-radius:var(--radius-lg);
    background:#fff;
  }
  .hero-meta .m{display:flex;flex-direction:column;min-width:0}
  .hero-meta .m small{font-size:11px;color:var(--mute);text-transform:uppercase;letter-spacing:.1em}
  .hero-meta .m b{font-family:Georgia,serif;font-size:18px;font-weight:400}
  .hero-meta .sep{width:1px;background:var(--line);margin:2px 4px}

  /* ---------- Layout ---------- */
  .shell{
    max-width:1280px;margin:0 auto;padding:12px 28px 160px;
    display:grid;grid-template-columns:280px 1fr;gap:40px;
  }
  @media(max-width:960px){
    .hero{grid-template-columns:1fr;padding:32px 20px 18px}
    .shell{grid-template-columns:1fr;gap:24px;padding:8px 20px 160px}
  }

  /* ---------- Sidebar ---------- */
  .sidebar{position:sticky;top:76px;align-self:start}
  .panel{
    background:#fff;border:1px solid var(--line);border-radius:var(--radius-lg);
    padding:20px;box-shadow:var(--shadow-sm);
  }
  .panel+.panel{margin-top:14px}
  .panel h3{
    margin:0 0 14px;font-size:12px;font-weight:700;
    text-transform:uppercase;letter-spacing:.12em;color:var(--mute);
  }
  .seg{
    display:flex;padding:3px;background:var(--paper);
    border:1px solid var(--line);border-radius:8px;
  }
  .seg button{
    flex:1;border:none;background:transparent;
    padding:9px 8px;border-radius:6px;color:var(--ink-soft);
    font-size:13px;font-weight:500;transition:all .15s ease;
  }
  .seg button:hover{color:var(--ink)}
  .seg button.active{background:var(--ink);color:var(--paper);box-shadow:var(--shadow-sm)}
  .seg-wrap+.seg-wrap{margin-top:14px}
  .seg-label{
    display:flex;justify-content:space-between;margin-bottom:6px;
    font-size:12px;color:var(--mute);font-weight:500;
  }
  .seg-label span:last-child{color:var(--ink);font-weight:600}

  .toggle{
    display:flex;align-items:center;justify-content:space-between;
    padding:6px 0;
  }
  .toggle .t-label{font-size:13.5px;color:var(--ink-soft)}
  .toggle .t-label small{display:block;color:var(--mute);font-size:11.5px;margin-top:2px}
  .switch{
    width:38px;height:22px;background:var(--line-strong);border-radius:999px;
    position:relative;transition:background .2s;border:none;padding:0;flex-shrink:0;
  }
  .switch::after{
    content:"";position:absolute;width:16px;height:16px;background:#fff;
    border-radius:50%;top:3px;left:3px;transition:left .2s;
    box-shadow:0 1px 3px rgba(0,0,0,.2);
  }
  .switch.on{background:var(--coral)}
  .switch.on::after{left:19px}

  /* ---------- Main ---------- */
  .list-head{
    display:flex;justify-content:space-between;align-items:baseline;
    padding:4px 0 16px;border-bottom:1px solid var(--line);margin-bottom:14px;
  }
  .list-head h2{
    font-family:Georgia,serif;font-weight:400;font-size:22px;margin:0;letter-spacing:-.01em;
  }
  .list-head h2 span{color:var(--mute);font-size:15px;margin-left:6px}
  .list-head .actions{display:flex;gap:8px;align-items:center}
  .count-pill{
    font-size:12px;background:var(--ink);color:var(--paper);
    padding:3px 10px;border-radius:999px;font-weight:500;
  }
  .clear-btn{
    border:none;background:transparent;color:var(--mute);font-size:13px;
    padding:6px 10px;border-radius:6px;font-weight:500;
  }
  .clear-btn:hover{color:var(--ink);background:var(--paper)}

  /* ---------- Offer row ---------- */
  .offer{
    display:grid;grid-template-columns:110px 1fr auto auto;
    gap:22px;align-items:stretch;
    background:#fff;border:1px solid var(--line);border-radius:var(--radius-lg);
    padding:22px 24px;margin-bottom:12px;position:relative;
    transition:border-color .15s,box-shadow .15s,transform .15s;
  }
  .offer:hover{border-color:var(--line-strong);box-shadow:var(--shadow-md)}
  .offer.selected{border-color:var(--coral);box-shadow:0 0 0 3px var(--coral-soft)}

  /* Score block */
  .score-block{
    display:flex;flex-direction:column;align-items:stretch;
    border-right:1px solid var(--line);padding-right:20px;gap:6px;
  }
  .score-cap{
    font-size:10.5px;text-transform:uppercase;letter-spacing:.1em;
    color:var(--mute);font-weight:600;
  }
  .score-big{
    font-family:Georgia,serif;font-size:48px;line-height:1;
    letter-spacing:-.03em;font-weight:400;
  }
  .score-badge{
    display:inline-flex;align-items:center;gap:6px;
    font-size:11px;padding:3px 8px;border-radius:4px;width:fit-content;
    font-weight:600;letter-spacing:.02em;
  }
  .score-high{background:var(--green-soft);color:var(--green)}
  .score-mid{background:#FFF3D8;color:var(--yellow)}
  .score-low{background:#F4E3DD;color:#9B3D2A}

  /* Body */
  .offer-body{min-width:0}
  .offer-head{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:4px}
  .fornitore{font-size:13px;color:var(--mute);font-weight:500}
  .offerta-nome{
    font-family:Georgia,serif;font-weight:400;font-size:22px;
    letter-spacing:-.01em;margin:0;line-height:1.25;
  }
  .tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
  .tag{
    font-size:11.5px;padding:3px 9px;border-radius:4px;
    background:var(--paper);border:1px solid var(--line);color:var(--ink-soft);
    font-weight:500;
  }
  .tag-partner{background:var(--coral-soft);border-color:transparent;color:#9D2E1B}
  .tag-fisso{background:#E8EEF5;border-color:transparent;color:#2A3D5C}
  .tag-var{background:#F5E9E4;border-color:transparent;color:#8A4028}

  .offer-meta{
    display:grid;grid-template-columns:repeat(3,auto);gap:22px;margin-top:14px;
    font-size:13px;color:var(--ink-soft);
  }
  .offer-meta .lbl{font-size:11px;color:var(--mute);text-transform:uppercase;letter-spacing:.08em;margin-bottom:2px}
  .offer-meta .val{font-family:Georgia,serif;font-size:15px;color:var(--ink)}

  .rating{display:inline-flex;align-items:center;gap:8px}
  .stars{display:inline-flex;gap:1px;color:#C99522}
  .stars .s{font-size:13px;line-height:1}
  .stars .s.empty{color:var(--line-strong)}
  .rating-num{font-weight:600;color:var(--ink)}
  .rating-n{color:var(--mute);font-size:12.5px}

  /* Price column */
  .price-block{
    border-left:1px solid var(--line);padding-left:22px;
    display:flex;flex-direction:column;justify-content:center;min-width:150px;
  }
  .price-cap{
    font-size:10.5px;text-transform:uppercase;letter-spacing:.1em;
    color:var(--mute);font-weight:600;margin-bottom:4px;
  }
  .price-big{
    font-family:Georgia,serif;font-weight:400;font-size:36px;
    line-height:1;letter-spacing:-.025em;
  }
  .price-big small{font-size:17px;color:var(--mute);margin-left:4px}
  .price-sub{font-size:12px;color:var(--mute);margin-top:6px}

  /* Action column */
  .offer-actions{
    display:flex;flex-direction:column;justify-content:center;gap:10px;
    min-width:130px;align-items:stretch;
  }
  .btn-p{
    border:none;background:var(--ink);color:var(--paper);
    padding:11px 14px;border-radius:6px;font-weight:500;font-size:13.5px;
    transition:background .15s;
  }
  .btn-p:hover{background:var(--coral)}
  .cmp{
    display:flex;align-items:center;gap:8px;
    padding:0;border:none;background:transparent;color:var(--ink-soft);
    font-size:13px;font-weight:500;
  }
  .cmp .box{
    width:18px;height:18px;border:1.5px solid var(--line-strong);
    border-radius:4px;display:grid;place-items:center;background:#fff;
    transition:all .15s;flex-shrink:0;
  }
  .cmp.on .box{background:var(--coral);border-color:var(--coral)}
  .cmp .box::after{
    content:"";width:10px;height:10px;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12' fill='none' stroke='white' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><polyline points='2,6.5 5,9.5 10,3'/></svg>");
    background-size:contain;background-repeat:no-repeat;
    opacity:0;transition:opacity .15s;
  }
  .cmp.on .box::after{opacity:1}
  .cmp:hover{color:var(--ink)}

  .empty{
    padding:80px 20px;text-align:center;color:var(--mute);
    border:1px dashed var(--line);border-radius:var(--radius-lg);background:#fff;
  }
  .empty h3{font-family:Georgia,serif;font-weight:400;color:var(--ink);font-size:20px;margin:0 0 6px}

  /* ---------- Comparison tray ---------- */
  .tray{
    position:fixed;left:50%;bottom:22px;transform:translateX(-50%);
    background:var(--ink);color:var(--paper);
    border-radius:14px;padding:12px 12px 12px 20px;
    display:flex;align-items:center;gap:16