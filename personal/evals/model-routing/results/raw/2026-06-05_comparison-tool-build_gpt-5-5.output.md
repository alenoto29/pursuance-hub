<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Comparatore offerte luce | Fornitori energia</title>
  <style>
    :root{
      --ink:#102235;
      --muted:#647489;
      --muted-2:#8793a3;
      --paper:#fbf7ef;
      --surface:#ffffff;
      --surface-2:#f4efe6;
      --line:#e7dfd2;
      --brand:#123c69;
      --brand-2:#0f6f78;
      --accent:#ff7a45;
      --accent-2:#ffd166;
      --green:#2f9e70;
      --red:#c75353;
      --shadow:0 18px 50px rgba(16,34,53,.12);
      --shadow-soft:0 8px 24px rgba(16,34,53,.08);
      --radius-xl:28px;
      --radius-lg:20px;
      --radius-md:14px;
      --radius-sm:10px;
      --focus:0 0 0 4px rgba(255,122,69,.22);
      --max:1240px;
    }

    *{box-sizing:border-box}
    html{scroll-behavior:smooth}
    body{
      margin:0;
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color:var(--ink);
      background:
        radial-gradient(circle at 8% 0%, rgba(255,209,102,.28), transparent 32rem),
        radial-gradient(circle at 92% 8%, rgba(15,111,120,.16), transparent 28rem),
        linear-gradient(180deg, #fffaf2 0%, #faf6ed 46%, #f7f2e9 100%);
      min-height:100vh;
    }

    button, select, input{
      font:inherit;
    }

    button{
      border:0;
      cursor:pointer;
    }

    button:focus-visible, select:focus-visible, input:focus-visible, label:focus-within{
      outline:none;
      box-shadow:var(--focus);
    }

    .topbar{
      position:sticky;
      top:0;
      z-index:50;
      backdrop-filter: blur(18px);
      background:rgba(251,247,239,.78);
      border-bottom:1px solid rgba(231,223,210,.75);
    }

    .topbar-inner{
      max-width:var(--max);
      margin:0 auto;
      padding:14px 22px;
      display:flex;
      align-items:center;
      justify-content:space-between;
      gap:18px;
    }

    .brandmark{
      display:flex;
      align-items:center;
      gap:12px;
      min-width:0;
    }

    .brand-icon{
      width:42px;
      height:42px;
      border-radius:15px;
      background:
        linear-gradient(135deg, var(--brand) 0%, var(--brand-2) 58%, var(--accent) 100%);
      display:grid;
      place-items:center;
      color:white;
      font-weight:900;
      letter-spacing:-.08em;
      box-shadow:0 10px 24px rgba(18,60,105,.22);
    }

    .brand-text{
      display:flex;
      flex-direction:column;
      line-height:1.05;
    }

    .brand-text strong{
      font-size:16px;
      letter-spacing:-.02em;
    }

    .brand-text span{
      font-size:12px;
      color:var(--muted);
      margin-top:3px;
    }

    .top-actions{
      display:flex;
      align-items:center;
      gap:10px;
      color:var(--muted);
      font-size:13px;
      white-space:nowrap;
    }

    .pill{
      display:inline-flex;
      align-items:center;
      gap:7px;
      border:1px solid var(--line);
      background:rgba(255,255,255,.65);
      padding:8px 11px;
      border-radius:999px;
      color:var(--ink);
      font-weight:700;
    }

    .hero{
      max-width:var(--max);
      margin:0 auto;
      padding:52px 22px 28px;
      display:grid;
      grid-template-columns: minmax(0, 1.2fr) minmax(300px, .8fr);
      gap:28px;
      align-items:stretch;
    }

    .hero-copy{
      padding:20px 0 10px;
    }

    .eyebrow{
      display:inline-flex;
      align-items:center;
      gap:9px;
      color:var(--brand-2);
      font-weight:900;
      text-transform:uppercase;
      letter-spacing:.12em;
      font-size:12px;
      margin-bottom:18px;
    }

    .eyebrow::before{
      content:"";
      width:36px;
      height:2px;
      border-radius:999px;
      background:var(--accent);
    }

    h1{
      margin:0;
      font-size:clamp(38px, 6vw, 72px);
      line-height:.94;
      letter-spacing:-.07em;
      color:var(--ink);
      max-width:800px;
    }

    .hero-copy p{
      margin:22px 0 0;
      color:var(--muted);
      font-size:18px;
      line-height:1.55;
      max-width:680px;
    }

    .hero-card{
      position:relative;
      overflow:hidden;
      border-radius:var(--radius-xl);
      background:
        linear-gradient(145deg, rgba(18,60,105,.97), rgba(15,111,120,.96));
      color:white;
      box-shadow:var(--shadow);
      min-height:320px;
      padding:26px;
      isolation:isolate;
    }

    .hero-card::before{
      content:"";
      position:absolute;
      inset:auto -80px -110px auto;
      width:290px;
      height:290px;
      background:rgba(255,122,69,.75);
      border-radius:50%;
      filter:blur(2px);
      z-index:-1;
    }

    .hero-card::after{
      content:"";
      position:absolute;
      inset:38px 28px auto auto;
      width:104px;
      height:104px;
      border:1px solid rgba(255,255,255,.22);
      border-radius:30px;
      transform:rotate(10deg);
      z-index:-1;
    }

    .hero-card-top{
      display:flex;
      justify-content:space-between;
      gap:16px;
      align-items:flex-start;
    }

    .hero-card h2{
      margin:0;
      max-width:260px;
      font-size:25px;
      line-height:1.08;
      letter-spacing:-.04em;
    }

    .small-badge{
      background:rgba(255,255,255,.14);
      border:1px solid rgba(255,255,255,.22);
      border-radius:999px;
      padding:8px 10px;
      font-size:12px;
      font-weight:800;
      white-space:nowrap;
    }

    .hero-metrics{
      display:grid;
      grid-template-columns:1fr 1fr;
      gap:12px;
      margin-top:50px;
    }

    .hero-metric{
      border:1px solid rgba(255,255,255,.18);
      background:rgba(255,255,255,.11);
      border-radius:18px;
      padding:16px;
    }

    .hero-metric b{
      display:block;
      font-size:28px;
      letter-spacing:-.04em;
      margin-bottom:4px;
    }

    .hero-metric span{
      color:rgba(255,255,255,.78);
      font-size:13px;
      line-height:1.35;
    }

    .content{
      max-width:var(--max);
      margin:0 auto;
      padding:0 22px 120px;
      display:grid;
      grid-template-columns: 300px minmax(0, 1fr);
      gap:24px;
      align-items:start;
    }

    .filters{
      position:sticky;
      top:86px;
      background:rgba(255,255,255,.76);
      border:1px solid rgba(231,223,210,.95);
      box-shadow:var(--shadow-soft);
      border-radius:var(--radius-xl);
      padding:18px;
      backdrop-filter: blur(16px);
    }

    .filters-title{
      display:flex;
      align-items:center;
      justify-content:space-between;
      gap:12px;
      padding-bottom:14px;
      border-bottom:1px solid var(--line);
      margin-bottom:16px;
    }

    .filters-title h2{
      margin:0;
      font-size:18px;
      letter-spacing:-.03em;
    }

    .reset{
      color:var(--brand-2);
      background:transparent;
      font-weight:900;
      font-size:13px;
      padding:6px 4px;
    }

    .filter-block{
      margin-top:18px;
    }

    .filter-label{
      display:block;
      color:var(--muted);
      font-size:12px;
      font-weight:900;
      text-transform:uppercase;
      letter-spacing:.11em;
      margin-bottom:10px;
    }

    .segmented{
      display:grid;
      gap:8px;
    }

    .segmented.three{
      grid-template-columns:1fr;
    }

    .seg-btn{
      width:100%;
      text-align:left;
      color:var(--ink);
      background:#fff;
      border:1px solid var(--line);
      padding:11px 12px;
      border-radius:14px;
      font-weight:850;
      display:flex;
      align-items:center;
      justify-content:space-between;
      gap:8px;
      transition:transform .18s ease, border-color .18s ease, background .18s ease, color .18s ease;
    }

    .seg-btn:hover{
      transform:translateY(-1px);
      border-color:rgba(15,111,120,.35);
      background:#fcfbf8;
    }

    .seg-btn.active{
      color:white;
      border-color:transparent;
      background:linear-gradient(135deg, var(--brand), var(--brand-2));
      box-shadow:0 10px 24px rgba(18,60,105,.18);
    }

    .seg-btn small{
      color:inherit;
      opacity:.72;
      font-weight:900;
    }

    .select-wrap{
      position:relative;
    }

    select{
      width:100%;
      appearance:none;
      background:#fff;
      color:var(--ink);
      border:1px solid var(--line);
      border-radius:14px;
      padding:12px 40px 12px 12px;
      font-weight:800;
      cursor:pointer;
    }

    .select-wrap::after{
      content:"⌄";
      position:absolute;
      right:14px;
      top:50%;
      transform:translateY(-58%);
      color:var(--muted);
      pointer-events:none;
      font-size:18px;
      font-weight:900;
    }

    .note{
      margin-top:18px;
      background:var(--surface-2);
      border:1px dashed #d8cbb9;
      color:var(--muted);
      border-radius:18px;
      padding:13px;
      font-size:12.5px;
      line-height:1.45;
    }

    .results-head{
      display:flex;
      justify-content:space-between;
      gap:16px;
      align-items:flex-end;
      margin:4px 0 16px;
    }

    .results-head h2{
      margin:0;
      font-size:28px;
      letter-spacing:-.05em;
    }

    .results-head p{
      margin:6px 0 0;
      color:var(--muted);
      font-size:14px;
    }

    .result-count{
      display:inline-flex;
      align-items:center;
      gap:8px;
      background:#fff;
      border:1px solid var(--line);
      border-radius:999px;
      padding:10px 13px;
      color:var(--muted);
      font-size:13px;
      font-weight:800;
      white-space:nowrap;
    }

    .result-count b{
      color:var(--ink);
      font-size:16px;
    }

    .offers{
      display:grid;
      gap:14px;
    }

    .offer{
      display:grid;
      grid-template-columns:minmax(0, 1.3fr) 168px 160px 158px 136px;
      gap:16px;
      align-items:center;
      background:rgba(255,255,255,.86);
      border:1px solid rgba(231,223,210,.96);
      border-radius:24px;
      padding:16px;
      box-shadow:0 1px 0 rgba(255,255,255,.8) inset;
      transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease, background .18s ease;
      position:relative;
      overflow:hidden;
    }

    .offer::before{
      content:"";
      position:absolute;
      left:0;
      top:0;
      bottom:0;
      width:5px;
      background:linear-gradient(180deg, var(--brand-2), var(--accent));
      opacity:0;
      transition:opacity .18s ease;
    }

    .offer:hover{
      transform:translateY(-2px);
      box-shadow:var(--shadow-soft);
      border-color:#dacdbc;
      background:#fff;
    }

    .offer.selected{
      border-color:rgba(255,122,69,.68);
      box-shadow:0 14px 36px rgba(255,122,69,.13);
    }

    .offer.selected::before{
      opacity:1;
    }

    .offer-main{
      min-width:0;
    }

    .provider-row{
      display:flex;
      align-items:center;
      gap:10px;
      flex-wrap:wrap;
      margin-bottom:9px;
    }

    .logo-dot{
      width:38px;
      height:38px;
      flex:0 0 38px;
      border-radius:14px;
      display:grid;
      place-items:center;
      color:white;
      background:linear-gradient(135deg, var(--brand), var(--brand-2));
      font-weight:950;
      letter-spacing:-.05em;
      box-shadow:0 8px 18px rgba(18,60,105,.15);
    }

    .provider{
      font-weight:950;
      letter-spacing:-.03em;
      font-size:18px;
    }

    .tag{
      display:inline-flex;
      align-items:center;
      gap:6px;
      border-radius:999px;
      padding:5px 8px;
      font-size:11px;
      font-weight:950;
      letter-spacing:.02em;
      text-transform:uppercase;
      border:1px solid transparent;
      white-space:nowrap;
    }

    .tag.fixed{
      background:#eaf3ff;
      color:#15538d;
      border-color:#cfe4f8;
    }

    .tag.variable{
      background:#eaf8f5;
      color:#0f6f78;
      border-color:#c9e8e4;
    }

    .tag.partner{
      background:#fff0e7;
      color:#b55322;
      border-color:#ffd5bd;
    }

    .tag.nonpartner{
      background:#f1f2f4;
      color:#657183;
      border-color:#e0e2e6;
    }

    .offer-name{
      margin:0;
      color:var(--muted);
      line-height:1.35;
      font-size:14px;
    }

    .metric{
      min-width:0;
    }

   