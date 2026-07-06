# Grafico a Torta 3D — Prompt Template

## Come usare questo file

1. Apri questo file con un **editor di testo** (VS Code, Notepad, TextEdit) — non in anteprima GitHub o Notion
2. Compila i campi `[___]` nella sezione **I TUOI DATI**
3. Seleziona e copia TUTTO il testo tra le linee **INIZIO COPIA** e **FINE COPIA**
4. Incolla nel chatbot (ChatGPT, Claude, Gemini...)
5. Il chatbot restituisce codice HTML — incollalo nel campo `codice_testo` di WordPress

> Il codice lungo in fondo e' per il chatbot, non dovete leggerlo.
> Funziona con UN SOLO grafico per pagina WordPress.

---

<!--
===========================================================
  INIZIO COPIA — seleziona da questa riga in poi
===========================================================
-->

Genera il codice HTML completo per un grafico a torta 3D interattivo da incollare in una pagina WordPress (tema Flavor di papernest.it, campo `codice_testo`).

Il grafico deve essere visivamente identico al template di riferimento allegato sotto: stessa qualita' visiva 3D, stessa interattivita' (click su fetta o sulla legenda = evidenzia fetta + mostra spiegazione nel pannello a destra), stessa responsivita' mobile.

---

## I TUOI DATI

**Titolo sezione (H2):**
[___]

**Descrizione sotto il titolo (1-2 frasi):**
[___]

**Titolo pannello informativo (appare a destra del grafico):**
[___]

**Parti della torta** (le percentuali devono sommare 100%. Minimo 3, massimo 7. Cancella o aggiungi blocchi):

**Parte 1:**
- Nome: [___]
- Percentuale: [__]%
- Colore (opzionale, vedi palette sotto):
- Spiegazione (2-3 frasi, appare quando clicchi la fetta): [___]

**Parte 2:**
- Nome: [___]
- Percentuale: [__]%
- Colore (opzionale):
- Spiegazione: [___]

**Parte 3:**
- Nome: [___]
- Percentuale: [__]%
- Colore (opzionale):
- Spiegazione: [___]

**Parte 4:**
- Nome: [___]
- Percentuale: [__]%
- Colore (opzionale):
- Spiegazione: [___]

**Parte 5:**
- Nome: [___]
- Percentuale: [__]%
- Colore (opzionale):
- Spiegazione: [___]

**Box suggerimento** (riquadro verde in fondo al pannello — se non ti serve cancella queste 2 righe):
- Titolo: [___]
- Testo: [___]

---

## PALETTE COLORI PAPERNEST

Se non specifichi i colori, usa questi in ordine:

- Viola: #5a51ff
- Verde acqua: #00c5af
- Lime: #d9f247
- Corallo: #ff7a5c
- Ambra: #f59e0b
- Blu: #4285f4
- Rosa: #ff2056

---

## REGOLE PER LA GENERAZIONE DEL CODICE

1. Restituisci SOLO il codice HTML in un unico blocco — niente spiegazioni, commenti, preamboli o note prima o dopo il codice. Solo `<style>` + `<div>` HTML + `<script>`
2. Tutte le classi CSS devono avere prefisso `.tk` (es. `.tk .dl`, `.tk .ip`) — mai classi generiche come `.card` o `.box`
3. Il JavaScript deve essere wrappato in `setTimeout(function(){try{ ... }catch(e){if(window.console)console.warn('tk-pie3d:',e);}}, 300)` — obbligatorio per WordPress
4. Non usare MAI handler inline come `onclick` o `onchange` nel HTML — usa solo `addEventListener` nel blocco `<script>`
5. Per ogni colore della torta, genera automaticamente due varianti:
   - `dark` = 25% piu' scuro (per il fondo delle pareti 3D)
   - `mid` = 12% piu' scuro (per la parte alta delle pareti 3D)
6. Tutti i colori nel PIE_SEGS array JS devono essere in formato esadecimale a 6 cifre (#RRGGBB) — mai rgb(), hsl() o shorthand a 3 cifre
7. Il numero di elementi deve corrispondere ESATTAMENTE al numero di parti della torta. Per N parti servono:
   - N `<input type="radio">` nell'HTML
   - N regole CSS `.dn-wrap #tk-dn-X:checked ~ .dg .ip .dn-def-X{display:block}`
   - N `<label>` nella legenda
   - N `<div class="dn-def dn-def-X">` nel pannello informativo
   - N oggetti nel PIE_SEGS array JavaScript
8. Layout: 2 colonne (grafico a sinistra, pannello info a destra) sopra 768px — 1 colonna sotto 768px
9. Il grafico usa Canvas API (nessuna libreria esterna). Aggiungi `touch-action:manipulation` al canvas per reattivita' mobile
10. Se il box suggerimento e' presente nei dati, va dentro il pannello informativo di destra in fondo dopo tutte le definizioni. Se NON e' presente nei dati, omettilo completamente (niente HTML ne' CSS per `.tp`)
11. I `<input type="radio">` devono avere sia `style="display:none"` inline che la regola CSS — doppia sicurezza per WordPress
12. Il primo radio deve avere `checked` — cosi' all'apertura della pagina la prima spiegazione e' gia' visibile
13. Ogni `<input type="radio">` deve stare dentro il `<div class="dn-wrap">` (sibling della div `.dg`) — il selettore CSS `~` funziona solo tra fratelli diretti
14. Se le percentuali non sommano esattamente 100%, normalizzale proporzionalmente e segnala la correzione nel codice con un commento HTML
15. Se ci sono 6 o piu' parti, usa `grid-template-columns: 1fr 1fr 1fr` per la legenda (`.tk .dl`)
16. Converti i caratteri speciali nei testi in entita' HTML: e' accentate → `&egrave;`, `&agrave;`, `&ugrave;`; euro → `&euro;`; trattino lungo → `&mdash;`

---

## CODICE TEMPLATE DI RIFERIMENTO

Usa questo codice come base strutturale. Ha 5 segmenti di esempio — adattalo al numero di parti indicate nei dati sopra. Cambia SOLO: testi, percentuali, colori, numero di segmenti. Non toccare la logica di disegno Canvas, le funzioni di arco ellittico, o la detection del click.

```html
<style>
.tk *,.tk *::before,.tk *::after{box-sizing:border-box}
.tk{font-family:inherit;color:#2B2B2B;line-height:1.5}
.tk h2{font-weight:800;font-size:22px;margin-bottom:14px}
.tk p{font-size:15px;line-height:1.7;color:#444;margin-bottom:10px}
.tk strong{color:#2B2B2B}
.tk .sec{margin-bottom:40px}
.tk .dg{display:grid;grid-template-columns:1fr 1fr;gap:28px;align-items:start}
@media(max-width:768px){.tk .dg{grid-template-columns:1fr;gap:18px}}
.tk .dcw{display:flex;flex-direction:column;align-items:center}
.tk .dc{position:relative;width:100%;max-width:280px}
.tk .dl{display:grid;grid-template-columns:1fr 1fr;gap:5px;margin-top:14px;width:100%;max-width:360px}
.tk .dlr{display:flex;align-items:center;gap:6px;padding:7px 8px;font-size:11px;cursor:pointer;border-radius:6px;transition:background .2s}
.tk .dlr:hover{background:#F8F9FF}
.tk .dld{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.tk .dll{font-weight:600;flex:1}
.tk .dlp{font-weight:700;color:#5A51FF}
.tk .ip{background:#fff;border-radius:10px;border:1px solid #DDE2F7;padding:22px;box-shadow:0 2px 12px rgba(0,0,0,.04)}
.tk .ip h3{font-size:17px;font-weight:700;margin:0 0 10px}
.tk .ip p{font-size:14px;line-height:1.7}
.tk .tp{background:linear-gradient(135deg,#f0fdf4,#ecfdf5);border-radius:8px;padding:12px 16px;border-left:4px solid #00C5AF;margin-top:14px}
.tk .tp h4{font-size:11px;font-weight:700;color:#00C5AF;text-transform:uppercase;margin:0 0 4px}
.tk .tp p{font-size:13px;color:#374151;line-height:1.6;margin:0}
.tk .dn-wrap input[name="tk-dn"]{display:none}
.tk .dn-def{display:none}
.tk .dn-wrap #tk-dn-1:checked ~ .dg .ip .dn-def-1{display:block}
.tk .dn-wrap #tk-dn-2:checked ~ .dg .ip .dn-def-2{display:block}
.tk .dn-wrap #tk-dn-3:checked ~ .dg .ip .dn-def-3{display:block}
.tk .dn-wrap #tk-dn-4:checked ~ .dg .ip .dn-def-4{display:block}
.tk .dn-wrap #tk-dn-5:checked ~ .dg .ip .dn-def-5{display:block}
</style>

<div class="tk">
<section class="sec">
<h2>Da cosa e' composta la tua bolletta</h2>
<p>La bolletta non e' solo energia: ci sono 5 componenti. Solo la prima (materia energia, 44%) cambia tra fornitori.</p>
<div class="dn-wrap">
<input type="radio" name="tk-dn" id="tk-dn-1" checked style="display:none">
<input type="radio" name="tk-dn" id="tk-dn-2" style="display:none">
<input type="radio" name="tk-dn" id="tk-dn-3" style="display:none">
<input type="radio" name="tk-dn" id="tk-dn-4" style="display:none">
<input type="radio" name="tk-dn" id="tk-dn-5" style="display:none">
<div class="dg">
<div class="dcw">
<div class="dc" style="max-width:320px">
<canvas id="tk-pie3d" width="400" height="280" style="width:100%;display:block;cursor:pointer;touch-action:manipulation"></canvas>
</div>
<div class="dl">
<label for="tk-dn-1" class="dlr"><span class="dld" style="background:#5a51ff"></span><span class="dll">Materia energia</span><span class="dlp">44%</span></label>
<label for="tk-dn-2" class="dlr"><span class="dld" style="background:#00c5af"></span><span class="dll">Trasporto</span><span class="dlp">20%</span></label>
<label for="tk-dn-3" class="dlr"><span class="dld" style="background:#d9f247"></span><span class="dll">Oneri di sistema</span><span class="dlp">19%</span></label>
<label for="tk-dn-4" class="dlr"><span class="dld" style="background:#ff7a5c"></span><span class="dll">IVA</span><span class="dlp">10%</span></label>
<label for="tk-dn-5" class="dlr"><span class="dld" style="background:#f59e0b"></span><span class="dll">Accise</span><span class="dlp">7%</span></label>
</div>
</div>
<div class="ip">
<h3>Cosa puoi controllare?</h3>
<div class="dn-def dn-def-1">
<p><strong>Materia energia (44%)</strong> &mdash; Il costo dell'energia vera e propria. &Egrave; l'unica voce che cambia tra un fornitore e l'altro. Include prezzo &euro;/kWh e quota fissa annua.</p>
<p>Cambiando fornitore puoi agire solo su questa fetta &mdash; ma vale <strong>&euro;44 su &euro;100/mese</strong>.</p>
</div>
<div class="dn-def dn-def-2">
<p><strong>Trasporto (20%)</strong> &mdash; Costo per portare l'energia dalla centrale a casa tua attraverso la rete. Fissato da ARERA, uguale per tutti i fornitori.</p>
</div>
<div class="dn-def dn-def-3">
<p><strong>Oneri di sistema (19%)</strong> &mdash; Contributi per incentivi rinnovabili, smantellamento nucleare e agevolazioni. Stabiliti per legge.</p>
</div>
<div class="dn-def dn-def-4">
<p><strong>IVA (10%)</strong> &mdash; Imposta sul valore aggiunto al 10% (aliquota ridotta per uso domestico).</p>
</div>
<div class="dn-def dn-def-5">
<p><strong>Accise (7%)</strong> &mdash; Imposte erariali sui consumi energetici. Non dipendono dal fornitore.</p>
</div>
<div class="tp">
<h4>Come risparmiare?</h4>
<p>Confronta il prezzo &euro;/kWh tra le offerte. Scegli tariffe a prezzo fisso per stabilit&agrave;, o variabili se vuoi seguire il mercato.</p>
</div>
</div>
</div>
</div>
</section>
</div>

<script>
setTimeout(function(){try{

  var PIE_SEGS=[
    {pct:0.44,color:'#5a51ff',dark:'#3d2ed4',mid:'#4c3fe6',idx:1},
    {pct:0.20,color:'#00c5af',dark:'#008f7e',mid:'#00a997',idx:2},
    {pct:0.19,color:'#d9f247',dark:'#a8bc20',mid:'#c0d734',idx:3},
    {pct:0.10,color:'#ff7a5c',dark:'#cc4a30',mid:'#e66246',idx:4},
    {pct:0.07,color:'#f59e0b',dark:'#b87208',mid:'#d88a0a',idx:5}
  ];
  var P_CX=200,P_CY=108,P_RX=155,P_RY=62,P_DEPTH=44,P_GAP=3;

  function ptx(a){return P_CX+P_RX*Math.cos(a);}
  function pty(a){return P_CY+P_RY*Math.sin(a);}
  function segMid(s){return(s.a1+s.a2)/2;}

  function buildSegs(){
    var start=-Math.PI/2;
    for(var i=0;i<PIE_SEGS.length;i++){
      PIE_SEGS[i].a1=start;
      PIE_SEGS[i].a2=start+PIE_SEGS[i].pct*2*Math.PI;
      start=PIE_SEGS[i].a2;
    }
  }
  buildSegs();

  function drawEllipticArc(ctx,a1,a2){
    var steps=Math.ceil(Math.abs(a2-a1)/0.04)+2;
    var step=(a2-a1)/steps;
    for(var t=a1;t<=a2+0.001;t+=Math.abs(step)){ctx.lineTo(ptx(t),pty(t));}
  }
  function drawEllipticArcRev(ctx,a1,a2,dy){
    var steps=Math.ceil(Math.abs(a2-a1)/0.04)+2;
    var step=(a2-a1)/steps;
    for(var t=a2;t>=a1-0.001;t-=Math.abs(step)){ctx.lineTo(ptx(t),pty(t)+dy);}
  }

  function drawPie3dFull(activeIdx){
    var c=document.getElementById('tk-pie3d');
    if(!c||!c.getContext)return;
    var ctx=c.getContext('2d');
    ctx.clearRect(0,0,c.width,c.height);
    var hasActive=typeof activeIdx==='number';

    ctx.save();
    ctx.beginPath();
    ctx.ellipse(P_CX,P_CY+P_DEPTH+6,P_RX+4,P_RY+4,0,0,2*Math.PI);
    ctx.fillStyle='rgba(0,0,0,0.08)';
    ctx.filter='blur(8px)';
    ctx.fill();
    ctx.restore();

    for(var i=PIE_SEGS.length-1;i>=0;i--){
      var s=PIE_SEGS[i];
      var mid=segMid(s);
      var gx=Math.cos(mid)*P_GAP,gy=Math.sin(mid)*P_GAP;
      var fa1=Math.max(s.a1,-Math.PI),fa2=Math.min(s.a2,0);
      if(fa1>=fa2)continue;
      ctx.save();
      ctx.translate(gx,gy);
      ctx.beginPath();
      ctx.moveTo(ptx(fa1),pty(fa1));
      drawEllipticArc(ctx,fa1,fa2);
      ctx.lineTo(ptx(fa2),pty(fa2)+P_DEPTH);
      drawEllipticArcRev(ctx,fa1,fa2,P_DEPTH);
      ctx.closePath();
      ctx.fillStyle=hasActive?(s.idx===activeIdx?s.dark:'rgba(80,80,80,0.18)'):s.dark;
      ctx.fill();
      ctx.restore();
    }

    for(var i=0;i<PIE_SEGS.length;i++){
      var s=PIE_SEGS[i];
      var mid=segMid(s);
      var gx=Math.cos(mid)*P_GAP,gy=Math.sin(mid)*P_GAP;
      var fa1=Math.max(s.a1,0),fa2=Math.min(s.a2,Math.PI);
      if(fa1>=fa2)continue;
      ctx.save();
      ctx.translate(gx,gy);
      ctx.beginPath();
      ctx.moveTo(ptx(fa1),pty(fa1));
      drawEllipticArc(ctx,fa1,fa2);
      ctx.lineTo(ptx(fa2),pty(fa2)+P_DEPTH);
      drawEllipticArcRev(ctx,fa1,fa2,P_DEPTH);
      ctx.closePath();
      var wallGrad=ctx.createLinearGradient(P_CX,P_CY,P_CX,P_CY+P_DEPTH);
      var wColor=hasActive?(s.idx===activeIdx?s.dark:'rgba(80,80,80,0.25)'):s.dark;
      var wColorB=hasActive?(s.idx===activeIdx?s.mid:'rgba(60,60,60,0.18)'):s.mid;
      wallGrad.addColorStop(0,wColorB);
      wallGrad.addColorStop(1,wColor);
      ctx.fillStyle=wallGrad;
      ctx.fill();
      ctx.restore();
    }

    for(var i=0;i<PIE_SEGS.length;i++){
      var s=PIE_SEGS[i];
      var isActive=hasActive&&s.idx===activeIdx;
      var explode=isActive?10:P_GAP;
      var mid=segMid(s);
      var gx=Math.cos(mid)*explode,gy=Math.sin(mid)*explode;

      ctx.save();
      ctx.translate(gx,gy);

      if(!hasActive||isActive){
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(P_CX,P_CY+3);
        drawEllipticArc(ctx,s.a1,s.a2);
        ctx.closePath();
        ctx.fillStyle='rgba(0,0,0,0.06)';
        ctx.fill();
        ctx.restore();
      }

      ctx.beginPath();
      ctx.moveTo(P_CX,P_CY);
      drawEllipticArc(ctx,s.a1,s.a2);
      ctx.closePath();

      var topGrad=ctx.createLinearGradient(P_CX-P_RX,P_CY-P_RY,P_CX+P_RX*0.3,P_CY+P_RY);
      if(hasActive&&!isActive){
        topGrad.addColorStop(0,s.color+'55');
        topGrad.addColorStop(1,s.color+'33');
      }else{
        topGrad.addColorStop(0,s.color);
        topGrad.addColorStop(0.6,s.color);
        topGrad.addColorStop(1,s.dark);
      }
      ctx.fillStyle=topGrad;
      ctx.fill();

      if(!hasActive||isActive){
        ctx.save();
        ctx.beginPath();
        ctx.moveTo(P_CX,P_CY);
        drawEllipticArc(ctx,s.a1,s.a2);
        ctx.closePath();
        ctx.clip();
        var glossGrad=ctx.createLinearGradient(P_CX,P_CY-P_RY-10,P_CX,P_CY);
        glossGrad.addColorStop(0,'rgba(255,255,255,0.25)');
        glossGrad.addColorStop(1,'rgba(255,255,255,0)');
        ctx.fillStyle=glossGrad;
        ctx.fillRect(P_CX-P_RX-20,P_CY-P_RY-20,P_RX*2+40,P_RY+20);
        ctx.restore();
      }

      ctx.strokeStyle='rgba(255,255,255,0.7)';
      ctx.lineWidth=isActive?2.5:1.5;
      ctx.stroke();
      ctx.restore();
    }
  }

  drawPie3dFull();

  var pieCanvas=document.getElementById('tk-pie3d');
  if(pieCanvas){
    pieCanvas.addEventListener('click',function(e){
      try{
        var rect=pieCanvas.getBoundingClientRect();
        var scX=pieCanvas.width/rect.width,scY=pieCanvas.height/rect.height;
        var mx=(e.clientX-rect.left)*scX,my=(e.clientY-rect.top)*scY;
        var dx=(mx-P_CX)/P_RX,dy=(my-P_CY)/P_RY;
        if(dx*dx+dy*dy>1.3)return;
        var angle=Math.atan2(dy,dx);
        for(var i=0;i<PIE_SEGS.length;i++){
          var s=PIE_SEGS[i];
          var a=angle;
          while(a<-Math.PI/2)a+=2*Math.PI;
          while(a>3*Math.PI/2)a-=2*Math.PI;
          if(a>=s.a1&&a<=s.a2){
            var r=document.getElementById('tk-dn-'+s.idx);
            if(r){r.checked=true;}
            drawPie3dFull(s.idx);
            break;
          }
        }
      }catch(ex){}
    });
  }

  var dRadios=document.querySelectorAll('input[name="tk-dn"]');
  for(var i=0;i<dRadios.length;i++){
    (function(r,idx){
      r.addEventListener('change',function(){drawPie3dFull(idx);});
    })(dRadios[i],i+1);
  }

}catch(e){if(window.console)console.warn('tk-pie3d:',e);}},300);
</script>
```

<!--
===========================================================
  FINE COPIA — smetti di copiare qui
===========================================================
-->
