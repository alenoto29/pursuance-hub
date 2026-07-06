(function () {
    "use strict";

    const state = { search: "", campaign: "", topic: "", newRd: "", dr: "" };
    let booted = false;

    const $ = (sel) => document.querySelector(sel);
    const fmt = (n) => new Intl.NumberFormat("it-IT").format(Number(n || 0));
    const num1 = (n) => Number(n || 0).toLocaleString("it-IT", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    const esc = (value) => {
        if (value === null || value === undefined) return "";
        const div = document.createElement("div");
        div.textContent = String(value);
        return div.innerHTML;
    };
    const shortUrl = (url) => {
        if (!url) return "";
        try {
            const u = new URL(url);
            return `${u.hostname.replace(/^www\./, "")}${u.pathname === "/" ? "" : u.pathname}`.slice(0, 70);
        } catch {
            return String(url).slice(0, 70);
        }
    };
    const niceDate = (raw) => {
        if (!raw) return "—";
        const d = new Date(String(raw).replace(" ", "T"));
        if (Number.isNaN(d.getTime())) return String(raw);
        return d.toLocaleDateString("it-IT", { day: "2-digit", month: "short", year: "numeric" });
    };
    const drBand = (dr) => {
        const v = Number(dr || 0);
        if (v >= 50) return "high";
        if (v >= 25) return "mid";
        return "low";
    };
    const drLabel = { high: "Alta", mid: "Media", low: "Bassa" };
    const debounce = (fn, delay) => {
        let t = null;
        return (...args) => {
            if (t) clearTimeout(t);
            t = setTimeout(() => fn(...args), delay);
        };
    };

    // Friendly names for the papernest destination properties.
    const DEST_INFO = {
        "prontobolletta": "ProntoBolletta — comparatore luce & gas",
        "prontobolletta.it": "ProntoBolletta — comparatore luce & gas",
        "energia-luce": "Energia-Luce — guida alle offerte energia",
        "energia-luce.it": "Energia-Luce — guida alle offerte energia",
        "prestoenergia": "PrestoEnergia — offerte energia",
        "prestoenergia.it": "PrestoEnergia — offerte energia",
        "papernest.it": "papernest.it — sito principale",
        "papernest.com": "papernest.com — sito principale",
        "internet-casa": "Internet-Casa — offerte internet",
        "internet-casa.it": "Internet-Casa — offerte internet",
    };
    const destInfo = (domain) => DEST_INFO[String(domain || "").toLowerCase()] || "Pagina di destinazione papernest";

    // Plain-language glossary — the "even a child understands" layer.
    const GLOSSARY = [
        ["Backlink (BL)", "Un link da un altro sito che punta a una pagina papernest. Più backlink di qualità ottieni, più Google considera autorevole il sito."],
        ["Articolo / RP", "La pagina giornalistica che contiene il backlink (Referring Page). È il pezzo che il publisher ha pubblicato."],
        ["DR — Domain Rating", "Voto di forza del sito che ti linka, da 0 a 100 (fonte Ahrefs). Più è alto, più quel link è prezioso."],
        ["New RD", "Un dominio che linka papernest per la prima volta (New Referring Domain). Vale più di un sito che ti linka di nuovo."],
        ["Publisher", "La testata o il sito che pubblica l'articolo (es. una rivista online)."],
        ["Campagna", "L'iniziativa o il report attorno a cui si fa l'outreach verso i giornalisti."],
        ["Email inviate", "Quanti contatti di outreach sono stati mandati ai giornalisti per ottenere pubblicazioni."],
        ["Destinazione", "Il sito papernest verso cui punta il backlink (es. ProntoBolletta, Energia-Luce)."],
    ];

    function data() {
        return window.WHALE_DATA || null;
    }

    let dataLoading = false;
    function ensureData(done) {
        if (window.WHALE_DATA !== undefined || dataLoading) return done();
        dataLoading = true;
        const s = document.createElement("script");
        s.src = "whale_data.js";
        s.onload = () => { dataLoading = false; done(); };
        s.onerror = () => { dataLoading = false; window.WHALE_DATA = null; done(); };
        document.head.appendChild(s);
    }

    function filteredPlacements() {
        const d = data();
        if (!d) return [];
        const search = state.search.toLowerCase().trim();
        return (d.placements || []).filter((row) => {
            if (state.campaign && row.campaign !== state.campaign) return false;
            if (state.topic && row.topic !== state.topic) return false;
            if (state.newRd && String(row.new_rd || "").toLowerCase() !== state.newRd) return false;
            if (state.dr) {
                const dr = Number(row.dr || 0);
                if (state.dr === "50" && dr < 50) return false;
                if (state.dr === "25-49" && (dr < 25 || dr >= 50)) return false;
                if (state.dr === "0-24" && dr >= 25) return false;
            }
            if (search) {
                const haystack = [
                    row.campaign, row.topic, row.rp_url, row.backlink_url,
                    row.publisher_domain, row.destination_domain, row.new_rd,
                ].join(" ").toLowerCase();
                if (!haystack.includes(search)) return false;
            }
            return true;
        });
    }

    function filteredCampaigns() {
        const rows = filteredPlacements();
        const lookup = new Map((data().campaigns || []).map((c) => [c.name, c]));
        const visible = new Set(rows.map((r) => r.campaign));
        return [...visible].map((name) => lookup.get(name)).filter(Boolean)
            .sort((a, b) => b.backlinks - a.backlinks);
    }

    const isFiltered = () => state.search || state.campaign || state.topic || state.newRd || state.dr;

    function renderWhaleDashboard() {
        ensureData(renderWhaleDashboardInner);
    }

    function renderWhaleDashboardInner() {
        const root = $("#whale-root");
        const d = data();
        if (!root) return;
        if (!d) {
            root.innerHTML = `<div class="whale-page"><div class="whale-shell"><div class="whale-empty">Dati WHALE non caricati.</div></div></div>`;
            return;
        }
        if (!booted) {
            root.innerHTML = layout(d);
            bindControls();
            booted = true;
        }
        syncControls();
        renderDynamic();
    }

    /* ── Static skeleton + dataset-level (non-filtered) content ──────── */
    function layout(d) {
        const m = d.meta || {};
        return `<div class="whale-page">
            <div class="whale-shell">

                <section class="whale-hero">
                    <div class="whale-hero-lead">
                        <div class="whale-eyebrow">WHALE · Mercato italiano · Off-page SEO</div>
                        <h2>Quanta autorità abbiamo costruito per papernest in Italia</h2>
                        <p>Ogni volta che una testata pubblica un nostro articolo e mette un link verso papernest,
                        guadagniamo un <strong>backlink</strong>: un voto di fiducia che aiuta papernest a salire su Google.
                        Questa pagina raccoglie tutto il lavoro WHALE sul mercato italiano e lo spiega in parole semplici.</p>
                        <div class="whale-dateline">
                            <span>Aggiornato al ${esc(niceDate(m.generated_at))}</span>
                            <span>${fmt(m.weeks_tracked)} settimane tracciate</span>
                            <span>${(d.sources || []).length} file sorgente</span>
                        </div>
                    </div>
                    <div class="whale-headline">
                        <div class="whale-headline-num">${fmt(m.total_backlinks)}</div>
                        <div class="whale-headline-cap">backlink totali ottenuti<br>su <strong>${fmt(m.unique_published_articles)}</strong> articoli pubblicati da <strong>${fmt(m.unique_publishers)}</strong> testate</div>
                    </div>
                </section>

                <div class="whale-kpis" id="whale-kpis"></div>
                <p class="whale-kpis-note" id="whale-kpis-note"></p>

                <nav class="whale-subnav">
                    <a href="#whale-chain">In breve</a>
                    <a href="#whale-overview">Andamento</a>
                    <a href="#whale-campaigns">Campagne</a>
                    <a href="#whale-placements">Backlink</a>
                    <a href="#whale-publishers">Publisher</a>
                    <a href="#whale-reports">Report</a>
                    <a href="#whale-glossary">Glossario</a>
                    <button class="whale-action" id="whale-export">Esporta CSV</button>
                </nav>

                <div class="whale-filters">
                    <label>Cerca <input id="whale-search" type="text" placeholder="Campagna, publisher, URL, topic"></label>
                    <label>Campagna <select id="whale-campaign-filter"></select></label>
                    <label>Topic <select id="whale-topic-filter"></select></label>
                    <label>Nuovo dominio <select id="whale-newrd-filter"><option value="">Tutti</option><option value="yes">Sì</option><option value="no">No</option><option value="unknown">Sconosciuto</option></select></label>
                    <label>Forza DR <select id="whale-dr-filter"><option value="">Tutte</option><option value="50">Alta (50+)</option><option value="25-49">Media (25–49)</option><option value="0-24">Bassa (0–24)</option></select></label>
                    <button class="whale-action whale-action-ghost" id="whale-reset">Azzera</button>
                </div>

                <!-- 01 — value chain -->
                <section class="whale-section" id="whale-chain">
                    <div class="whale-section-head">
                        <div><h3>Come nasce un backlink</h3><p>Dal contatto via email fino al link guadagnato: ogni passo del lavoro WHALE, in fila.</p></div>
                    </div>
                    ${renderChain(d)}
                </section>

                <!-- 02 — trend -->
                <section class="whale-section" id="whale-overview">
                    <div class="whale-section-head">
                        <div><h3>Andamento nel tempo</h3><p>Quanti backlink e articoli abbiamo prodotto, settimana per settimana, e cosa stiamo facendo adesso.</p></div>
                        <div class="whale-muted" id="whale-count"></div>
                    </div>
                    <div class="whale-explain">📌 <strong>Cosa guardare:</strong> le barre mostrano i backlink per settimana — più alta la barra, più link ottenuti quella settimana. Passa il mouse per i dettagli.</div>
                    <div class="whale-grid-2">
                        <div class="whale-panel">
                            <h4>Lavoro in corso ora (ultimo batch)</h4>
                            <div class="whale-current" id="whale-current"></div>
                            <p class="whale-panel-note">Le campagne ancora attive in questo momento.</p>
                        </div>
                        <div class="whale-panel">
                            <h4>Backlink per settimana</h4>
                            <div class="whale-bars" id="whale-week-bars"></div>
                        </div>
                    </div>
                    <div class="whale-panel whale-panel-full">
                        <h4>Dettaglio ultime settimane</h4>
                        <div class="whale-table-wrap"><table class="whale-table whale-table-compact">
                            <thead><tr><th>Sett.</th><th>Campagne</th><th>Backlink</th><th>Articoli</th><th>Nuovi RP</th><th>DR medio</th><th>Email</th><th>Note</th></tr></thead>
                            <tbody id="whale-week-table"></tbody>
                        </table></div>
                    </div>
                    <div class="whale-grid-2" style="margin-top:0">
                        <div class="whale-panel"><h4>Argomenti più pubblicati</h4><div class="whale-rank" id="whale-topics"></div><p class="whale-panel-note">Di cosa parlano gli articoli che ci hanno linkato.</p></div>
                        <div class="whale-panel"><h4>Dove puntano i backlink</h4><div class="whale-rank" id="whale-destinations"></div><p class="whale-panel-note">Quale sito papernest riceve il link.</p></div>
                    </div>
                </section>

                <!-- 03 — campaigns -->
                <section class="whale-section" id="whale-campaigns">
                    <div class="whale-section-head">
                        <div><h3>Le campagne</h3><p>Ogni campagna è un'iniziativa di outreach. Ecco quanto ha reso ciascuna, dalla più forte.</p></div>
                        <div class="whale-muted" id="whale-campaign-note"></div>
                    </div>
                    <div class="whale-explain">📌 Ordina per numero di backlink. <strong>BL</strong> = backlink, <strong>RP</strong> = articoli, <strong>Pub.</strong> = testate diverse, <strong>DR</strong> = forza media. Clicca “Vedi backlink” per filtrare la tabella sotto.</div>
                    <div class="whale-campaigns" id="whale-campaign-list"></div>
                </section>

                <!-- 04 — placements -->
                <section class="whale-section" id="whale-placements">
                    <div class="whale-section-head">
                        <div><h3>Ogni singolo backlink</h3><p>La lista completa: data, campagna, chi ha pubblicato, forza del sito, l'articolo e dove punta il link.</p></div>
                        <div class="whale-muted" id="whale-placement-note"></div>
                    </div>
                    ${renderDrLegend()}
                    <div class="whale-table-wrap"><table class="whale-table">
                        <thead><tr><th>Data</th><th>Campagna</th><th>Publisher</th><th>DR</th><th>Articolo</th><th>Backlink</th><th>Nuovo dominio</th></tr></thead>
                        <tbody id="whale-placement-table"></tbody>
                    </table></div>
                </section>

                <!-- 05 — publishers -->
                <section class="whale-section" id="whale-publishers">
                    <div class="whale-section-head">
                        <div><h3>I publisher (CRM)</h3><p>I contatti delle testate italiane: chi è iscritto alla nostra lista, chi si è disiscritto, con che forza e su che temi.</p></div>
                        <div class="whale-muted" id="whale-publisher-note"></div>
                    </div>
                    <div id="whale-pub-split"></div>
                    <div class="whale-table-wrap"><table class="whale-table">
                        <thead><tr><th>Stato</th><th>Email</th><th>Dominio</th><th>DR</th><th>Backlink avuti</th><th>Topic</th><th>Esempio pubblicato</th></tr></thead>
                        <tbody id="whale-publisher-table"></tbody>
                    </table></div>
                </section>

                <!-- 06 — reports & resources -->
                <section class="whale-section" id="whale-reports">
                    <div class="whale-section-head">
                        <div><h3>Report & risorse</h3><p>I report prodotti per il mercato italiano e i materiali operativi del progetto WHALE.</p></div>
                    </div>
                    <div class="whale-panel whale-panel-full"><h4>Report prodotti (storico)</h4><div id="whale-report-list"></div></div>
                    <div class="whale-panel whale-panel-full" style="margin-top:0"><h4>Risorse operative</h4><div class="whale-resource-grid" id="whale-resource-list"></div></div>
                </section>

                <!-- 07 — glossary + sources -->
                <section class="whale-section" id="whale-glossary">
                    <div class="whale-section-head">
                        <div><h3>Glossario — come si legge</h3><p>Ogni termine spiegato in una frase. Se qualcosa non è chiaro, parti da qui.</p></div>
                    </div>
                    <div class="whale-legend">
                        ${GLOSSARY.map(([t, def]) => `<div class="whale-legend-item"><dt>${esc(t)}</dt><dd>${esc(def)}</dd></div>`).join("")}
                    </div>
                    <div class="whale-panel whale-panel-full" style="margin-top:18px">
                        <h4>Da dove arrivano questi dati</h4>
                        <ul class="whale-source-list">
                            ${(d.sources || []).map((s) => `<li><strong>${esc(s.file)}</strong><span>${esc((s.sheets || []).join(" · "))}</span></li>`).join("")}
                        </ul>
                        <p class="whale-panel-note">Solo righe del mercato italiano (Italy) e di tipo progetto “whale”. Altri mercati ed altri tipi di progetto sono esclusi.</p>
                    </div>
                </section>

            </div>
        </div>`;
    }

    function renderChain(d) {
        const m = d.meta || {};
        const emails = m.email_sent_tracked || 0;
        const articles = m.unique_published_articles || 0;
        const backlinks = m.total_backlinks || 0;
        const newRd = m.new_rd || 0;
        const blPerArt = articles ? num1(backlinks / articles) : "0";
        const artPer100 = emails ? num1((articles / emails) * 100) : "0";
        const steps = [
            ["✉️", fmt(emails), "Email inviate", "Contatti di outreach mandati ai giornalisti."],
            ["📰", fmt(articles), "Articoli pubblicati", "Pezzi usciti con un nostro link dentro (RP)."],
            ["🔗", fmt(backlinks), "Backlink ottenuti", "Link totali verso papernest (un articolo può darne più di uno)."],
            ["⭐", fmt(newRd), "Nuovi domini", "Siti che ci hanno linkato per la prima volta."],
        ];
        return `<div class="whale-chain">
            ${steps.map((s, i) => `
                <div class="whale-chain-step">
                    <div class="whale-chain-ico">${s[0]}</div>
                    <div class="whale-chain-num">${s[1]}</div>
                    <div class="whale-chain-lbl">${s[2]}</div>
                    <div class="whale-chain-desc">${s[3]}</div>
                </div>
                ${i < steps.length - 1 ? `<div class="whale-chain-arrow">→</div>` : ""}
            `).join("")}
        </div>
        <div class="whale-chain-ratios">
            <div><strong>${artPer100}</strong><span>articoli ogni 100 email inviate</span></div>
            <div><strong>${blPerArt}</strong><span>backlink in media per articolo</span></div>
            <div><strong>${num1(m.avg_dr)}</strong><span>forza media (DR) dei link ottenuti</span></div>
        </div>`;
    }

    function renderDrLegend() {
        return `<div class="whale-dr-legend">
            <span class="whale-dr-key"><i class="whale-dot high"></i> <strong>Alta</strong> · DR 50+ — sito molto forte</span>
            <span class="whale-dr-key"><i class="whale-dot mid"></i> <strong>Media</strong> · DR 25–49 — sito discreto</span>
            <span class="whale-dr-key"><i class="whale-dot low"></i> <strong>Bassa</strong> · DR 0–24 — sito piccolo o dato mancante</span>
        </div>`;
    }

    function bindControls() {
        $("#whale-search").addEventListener("input", debounce((e) => {
            state.search = e.target.value;
            renderDynamic();
        }, 120));
        $("#whale-campaign-filter").addEventListener("change", (e) => { state.campaign = e.target.value; renderDynamic(); });
        $("#whale-topic-filter").addEventListener("change", (e) => { state.topic = e.target.value; renderDynamic(); });
        $("#whale-newrd-filter").addEventListener("change", (e) => { state.newRd = e.target.value; renderDynamic(); });
        $("#whale-dr-filter").addEventListener("change", (e) => { state.dr = e.target.value; renderDynamic(); });
        $("#whale-reset").addEventListener("click", () => {
            state.search = ""; state.campaign = ""; state.topic = ""; state.newRd = ""; state.dr = "";
            syncControls(); renderDynamic();
        });
        $("#whale-export").addEventListener("click", exportFilteredCsv);

        // Static (non-filtered) blocks: render once after layout.
        renderStatic();
    }

    function renderStatic() {
        const d = data();
        renderCurrentBatch(d);
        renderWeekBars(d);
        renderWeekTable(d);
        renderPublisherSplit(d);
        renderReports(d.reports || [], d.resources || []);
    }

    function syncControls() {
        const d = data();
        fillSelect($("#whale-campaign-filter"), "Tutte", (d.campaigns || []).map((c) => c.name), state.campaign);
        fillSelect($("#whale-topic-filter"), "Tutti", (d.topics || []).map((t) => t.name), state.topic);
        $("#whale-search").value = state.search;
        $("#whale-newrd-filter").value = state.newRd;
        $("#whale-dr-filter").value = state.dr;
    }

    function fillSelect(sel, allLabel, values, selected) {
        const prev = sel.value;
        sel.innerHTML = `<option value="">${allLabel}</option>` + values
            .filter(Boolean)
            .map((v) => `<option value="${esc(v)}">${esc(v)}</option>`)
            .join("");
        sel.value = selected || prev || "";
    }

    /* ── Reactive (filter-dependent) blocks ──────────────────────────── */
    function renderDynamic() {
        const d = data();
        const rows = filteredPlacements();
        renderKpis(d, rows);
        renderRank("#whale-topics", rollup(rows, "topic").slice(0, 8));
        renderRank("#whale-destinations", rollup(rows, "destination_domain").slice(0, 8), true);
        renderCampaigns(filteredCampaigns());
        renderPlacements(rows);
        renderPublishers(d.publishers || []);
    }

    function renderKpis(d, rows) {
        const m = d.meta || {};
        const uniqueArticles = new Set(rows.map((r) => r.rp_url).filter(Boolean)).size;
        const uniquePubs = new Set(rows.map((r) => r.publisher_domain).filter(Boolean)).size;
        const drs = rows.map((r) => Number(r.dr || 0)).filter(Boolean);
        const avgDr = drs.length ? num1(drs.reduce((a, b) => a + b, 0) / drs.length) : "0";
        const campaigns = new Set(rows.map((r) => r.campaign).filter((c) => c && c !== "Unassigned")).size;
        const newRd = rows.filter((r) => String(r.new_rd || "").toLowerCase().startsWith("yes")).length;
        const cards = [
            ["Backlink", fmt(rows.length), "link totali verso papernest", "accent"],
            ["Articoli", fmt(uniqueArticles), "pagine uniche che ci linkano", ""],
            ["Testate", fmt(uniquePubs), "publisher diversi coinvolti", ""],
            ["Campagne", fmt(campaigns), "iniziative di outreach", ""],
            ["DR medio", avgDr, "forza media (0–100) dei link", ""],
            ["Nuovi domini", fmt(newRd), "siti al primo link", ""],
        ];
        $("#whale-kpis").innerHTML = cards.map(([label, value, note, cls]) =>
            `<div class="whale-kpi ${cls}"><span>${label}</span><strong>${value}</strong><small>${note}</small></div>`
        ).join("");
        $("#whale-kpis-note").innerHTML = isFiltered()
            ? `Stai vedendo <strong>${fmt(rows.length)}</strong> backlink filtrati su <strong>${fmt(m.total_backlinks)}</strong> totali. Azzera i filtri per la vista completa.`
            : `Vista completa: tutti i <strong>${fmt(m.total_backlinks)}</strong> backlink del mercato italiano. Usa i filtri qui sotto per restringere.`;
        $("#whale-count").textContent = `${fmt(rows.length)} backlink in vista`;
    }

    function renderCurrentBatch(d) {
        const cb = (d.meta && d.meta.current_batch) || {};
        $("#whale-current").innerHTML = [
            ["Campagne", cb.campaigns],
            ["Backlink", cb.backlinks],
            ["Articoli", cb.rp],
            ["Email", cb.email_sent],
            ["DR medio", cb.avg_dr],
        ].map(([label, value]) => `<div class="whale-mini-stat"><strong>${fmt(value)}</strong><span>${label}</span></div>`).join("");
    }

    function renderWeekBars(d) {
        const weeks = [...(d.weekly || [])].slice(0, 16).reverse();
        const maxBl = Math.max(1, ...weeks.map((w) => w.backlinks || 0));
        $("#whale-week-bars").innerHTML = weeks.map((w) => {
            const h = Math.max(3, Math.round((w.backlinks / maxBl) * 150));
            return `<div class="whale-bar" title="Settimana ${w.week}: ${fmt(w.backlinks)} backlink · ${fmt(w.rp)} articoli · DR ${num1(w.avg_dr)}">
                <div class="whale-bar-val">${fmt(w.backlinks)}</div>
                <div class="whale-bar-fill" style="height:${h}px"></div><span>S${w.week}</span>
            </div>`;
        }).join("") || `<div class="whale-empty">Nessun dato settimanale.</div>`;
    }

    function renderWeekTable(d) {
        const weeks = (d.weekly || []).slice(0, 12);
        $("#whale-week-table").innerHTML = weeks.map((w) => `<tr>
            <td><strong>S${w.week}</strong></td>
            <td>${fmt(w.campaigns)}</td>
            <td><strong>${fmt(w.backlinks)}</strong></td>
            <td>${fmt(w.rp)}</td>
            <td>${fmt(w.new_rp)}</td>
            <td><span class="whale-pill ${drBand(w.avg_dr)}">${num1(w.avg_dr)}</span></td>
            <td>${fmt(w.email_sent)}</td>
            <td class="whale-muted">${esc(w.comments || "—")}</td>
        </tr>`).join("") || `<tr><td colspan="8"><div class="whale-empty">Nessun dato.</div></td></tr>`;
    }

    function rollup(rows, field) {
        const counts = new Map();
        rows.forEach((r) => {
            const key = r[field] || "Sconosciuto";
            counts.set(key, (counts.get(key) || 0) + 1);
        });
        return [...counts.entries()].map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count);
    }

    function renderRank(sel, rows, isDest) {
        const max = Math.max(1, ...rows.map((r) => r.count));
        $(sel).innerHTML = rows.map((r) => {
            const sub = isDest ? `<div class="whale-rank-sub">${esc(destInfo(r.name))}</div>` : "";
            return `<div class="whale-rank-row">
                <div class="whale-rank-name" title="${esc(r.name)}">${esc(r.name)}${sub}</div>
                <div class="whale-rank-track"><div class="whale-rank-fill" style="width:${Math.round((r.count / max) * 100)}%"></div></div>
                <div>${fmt(r.count)}</div>
            </div>`;
        }).join("") || `<div class="whale-empty">Nessun dato.</div>`;
    }

    function renderCampaigns(campaigns) {
        $("#whale-campaign-note").textContent = `${fmt(campaigns.length)} campagne in vista`;
        $("#whale-campaign-list").innerHTML = campaigns.slice(0, 60).map((c) => {
            const samples = (c.samples || []).map((url) =>
                `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(url))}</a>`
            ).join("");
            return `<article class="whale-campaign-card">
                <h4 title="${esc(c.name)}">${esc(c.name)}</h4>
                <div class="whale-campaign-meta">${esc(c.topic)} · ${c.first_date ? niceDate(c.first_date) : "—"} → ${c.last_date ? niceDate(c.last_date) : "—"}</div>
                <div class="whale-campaign-stats">
                    <div><strong>${fmt(c.backlinks)}</strong><span>Backlink</span></div>
                    <div><strong>${fmt(c.unique_rp)}</strong><span>Articoli</span></div>
                    <div><strong>${fmt(c.publishers)}</strong><span>Testate</span></div>
                    <div><strong>${c.avg_dr || "—"}</strong><span>DR medio</span></div>
                </div>
                <button class="whale-action whale-focus-campaign" data-campaign="${esc(c.name)}">Vedi backlink →</button>
                <details><summary>Articoli di esempio</summary><div class="whale-sample-list">${samples || "Nessun URL"}</div></details>
            </article>`;
        }).join("") || `<div class="whale-empty">Nessuna campagna con questi filtri.</div>`;
        document.querySelectorAll(".whale-focus-campaign").forEach((btn) => {
            btn.addEventListener("click", () => {
                state.campaign = btn.dataset.campaign;
                syncControls();
                renderDynamic();
                $("#whale-placements").scrollIntoView({ behavior: "smooth", block: "start" });
            });
        });
    }

    function renderPlacements(rows) {
        const limit = 350;
        $("#whale-placement-note").textContent = `Mostro ${fmt(Math.min(rows.length, limit))} di ${fmt(rows.length)} backlink`;
        $("#whale-placement-table").innerHTML = rows.slice(0, limit).map((p) => {
            const band = p.dr ? drBand(p.dr) : "";
            return `<tr>
                <td class="whale-nowrap">${niceDate(p.date)}</td>
                <td><strong>${esc(p.campaign)}</strong><br><span class="whale-muted">${esc(p.topic)}</span></td>
                <td>${esc(p.publisher_domain || "—")}</td>
                <td><span class="whale-pill ${band}" title="Forza ${drLabel[band] || "n/d"}">${p.dr || "—"}</span></td>
                <td>${p.rp_url ? `<a href="${esc(p.rp_url)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(p.rp_url))}</a>` : "—"}</td>
                <td>${p.backlink_url ? `<a href="${esc(p.backlink_url)}" target="_blank" rel="noopener noreferrer">${esc(shortUrl(p.backlink_url))}</a>` : "—"}</td>
                <td>${esc(p.new_rd || "—")}</td>
            </tr>`;
        }).join("") || `<tr><td colspan="7"><div class="whale-empty">Nessun backlink con questi filtri.</div></td></tr>`;
    }

    function renderPublisherSplit(d) {
        const pubs = d.publishers || [];
        const m = d.meta || {};
        const sub = m.subscribed_publishers || 0;
        const unsub = m.unsubscribed_publishers || 0;
        const total = m.publisher_contacts || pubs.length || 0;
        const other = Math.max(0, total - sub - unsub);
        const pct = (n) => total ? Math.round((n / total) * 100) : 0;
        $("#whale-pub-split").innerHTML = `
            <div class="whale-split-bar">
                <div class="whale-split-seg good" style="width:${pct(sub)}%" title="Iscritti: ${fmt(sub)}"></div>
                <div class="whale-split-seg bad" style="width:${pct(unsub)}%" title="Disiscritti: ${fmt(unsub)}"></div>
                <div class="whale-split-seg neutral" style="width:${pct(other)}%" title="Altro/sconosciuto: ${fmt(other)}"></div>
            </div>
            <div class="whale-split-legend">
                <span><i class="whale-dot good"></i> <strong>${fmt(sub)}</strong> iscritti — possiamo ricontattarli</span>
                <span><i class="whale-dot bad"></i> <strong>${fmt(unsub)}</strong> disiscritti — non scrivere più</span>
                <span><i class="whale-dot neutral"></i> <strong>${fmt(other)}</strong> altro/da verificare</span>
                <span class="whale-muted">Totale <strong>${fmt(total)}</strong> contatti</span>
            </div>`;
    }

    function renderPublishers(publishers) {
        const search = state.search.toLowerCase().trim();
        let rows = publishers.filter((p) => {
            if (!search) return true;
            return [p.email, p.domain, p.topic, p.example_campaign, p.status].join(" ").toLowerCase().includes(search);
        });
        rows = rows.sort((a, b) => {
            const sub = (b.status === "Subscribed") - (a.status === "Subscribed");
            if (sub) return sub;
            return Number(b.dr || 0) - Number(a.dr || 0);
        });
        $("#whale-publisher-note").textContent = `${fmt(rows.length)} contatti`;
        $("#whale-publisher-table").innerHTML = rows.slice(0, 450).map((p) => {
            const status = String(p.status || "Sconosciuto");
            const cls = status === "Subscribed" ? "good" : status.toLowerCase().includes("unsubscribe") ? "bad" : "neutral";
            const label = status === "Subscribed" ? "Iscritto" : status.toLowerCase().includes("unsubscribe") ? "Disiscritto" : status;
            return `<tr>
                <td><span class="whale-pill ${cls === "good" ? "" : cls === "bad" ? "bad" : "warn"}">${esc(label)}</span></td>
                <td>${p.email ? `<a href="mailto:${esc(p.email)}">${esc(p.email)}</a>` : "—"}</td>
                <td>${esc(p.domain || "—")}</td>
                <td><span class="whale-pill ${p.dr ? drBand(p.dr) : ""}">${p.dr || "—"}</span></td>
                <td>${fmt(p.backlinks || 0)}</td>
                <td>${esc(p.topic || "—")}</td>
                <td class="whale-muted">${esc(p.example_campaign || "—")}</td>
            </tr>`;
        }).join("") || `<tr><td colspan="7"><div class="whale-empty">Nessun publisher.</div></td></tr>`;
    }

    function renderReports(reports, resources) {
        $("#whale-report-list").innerHTML = reports.map((r) => `<div class="whale-report-row">
            <div class="whale-report-main">
                <strong>${esc(r.topic || r.title || "Report")}</strong>
                <span class="whale-pill">${esc(r.status || "Tracciato")}</span>
                ${r.title && r.topic ? `<p>${esc(r.title)}</p>` : ""}
                ${r.focus ? `<p class="whale-muted">${esc(r.focus)}</p>` : ""}
            </div>
            <div class="whale-report-side">
                <span>Lancio: <strong>${niceDate(r.launch_date)}</strong></span>
                <span><strong>${fmt((r.placements || []).length)}</strong> placement</span>
                ${r.docs ? `<a href="${esc(r.docs)}" target="_blank" rel="noopener noreferrer">Doc</a>` : ""}
                ${r.data_sheet ? `<a href="${esc(r.data_sheet)}" target="_blank" rel="noopener noreferrer">Dati</a>` : ""}
            </div>
        </div>`).join("") || `<div class="whale-empty">Nessun report italiano tracciato.</div>`;

        $("#whale-resource-list").innerHTML = (resources || []).map((r) => `<div class="whale-resource">
            <strong>${esc(r.name || "Risorsa")}</strong>
            ${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">Apri →</a>` : ""}
            ${r.description ? `<p>${esc(r.description)}</p>` : ""}
            <span class="whale-muted">${esc(r.section || "")}</span>
        </div>`).join("") || `<div class="whale-empty">Nessuna risorsa.</div>`;
    }

    function exportFilteredCsv() {
        const rows = filteredPlacements();
        const headers = ["date", "campaign", "topic", "publisher_domain", "dr", "rp_url", "backlink_url", "destination_domain", "new_rd"];
        const csv = [headers.join(",")].concat(rows.map((r) => headers.map((h) => {
            const value = String(r[h] || "").replace(/"/g, '""');
            return `"${value}"`;
        }).join(","))).join("\n");
        const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "whale_it_filtered.csv";
        a.click();
        URL.revokeObjectURL(a.href);
    }

    window.renderWhaleDashboard = renderWhaleDashboard;
})();
