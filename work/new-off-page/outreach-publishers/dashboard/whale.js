(function () {
    "use strict";

    const state = { search: "", campaign: "", topic: "", newRd: "", dr: "" };
    let booted = false;

    const $ = (sel) => document.querySelector(sel);
    const fmt = (n) => new Intl.NumberFormat("it-IT").format(Number(n || 0));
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
        if (!raw) return "-";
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
    const debounce = (fn, delay) => {
        let t = null;
        return (...args) => {
            if (t) clearTimeout(t);
            t = setTimeout(() => fn(...args), delay);
        };
    };

    function data() {
        return window.WHALE_DATA || null;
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

    function renderWhaleDashboard() {
        const root = $("#whale-root");
        const d = data();
        if (!root) return;
        if (!d) {
            root.innerHTML = `<div class="whale-page"><div class="whale-shell"><div class="whale-empty">WHALE data not loaded.</div></div></div>`;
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

    function layout(d) {
        return `<div class="whale-page">
            <div class="whale-shell">
                <section class="whale-hero">
                    <div>
                        <div class="whale-eyebrow">Italian market · WHALE CRM</div>
                        <h2>WHALE operations layer</h2>
                        <p>Campagne, backlink, report, publisher e storico operativo estratti dai workbook IT. Backend check: payload statico servito dalla route dashboard esistente.</p>
                    </div>
                    <div class="whale-source-card">
                        <div class="whale-source-title">Input xlsx</div>
                        <ul>${(d.sources || []).map((s) => `<li><strong>${esc(s.file)}</strong><br><span>${esc((s.sheets || []).join(", "))}</span></li>`).join("")}</ul>
                    </div>
                </section>

                <div class="whale-kpis" id="whale-kpis"></div>

                <nav class="whale-subnav">
                    <a href="#whale-overview">Overview</a>
                    <a href="#whale-campaigns">Campagne</a>
                    <a href="#whale-placements">Placement</a>
                    <a href="#whale-publishers">Publisher CRM</a>
                    <a href="#whale-reports">Report & risorse</a>
                    <button class="whale-action" id="whale-export">Export filtered CSV</button>
                </nav>

                <div class="whale-filters">
                    <label>Cerca <input id="whale-search" type="text" placeholder="Campagna, publisher, URL, topic"></label>
                    <label>Campagna <select id="whale-campaign-filter"></select></label>
                    <label>Topic <select id="whale-topic-filter"></select></label>
                    <label>New RD <select id="whale-newrd-filter"><option value="">Tutti</option><option value="yes">Yes</option><option value="no">No</option><option value="unknown">Unknown</option></select></label>
                    <label>DR <select id="whale-dr-filter"><option value="">Tutti</option><option value="50">50+</option><option value="25-49">25-49</option><option value="0-24">0-24</option></select></label>
                    <button class="whale-action" id="whale-reset">Reset</button>
                </div>

                <section class="whale-section" id="whale-overview">
                    <div class="whale-section-head">
                        <div><h3>Overview & analytics</h3><p>Primo livello: stato aggregato delle campagne WHALE italiane.</p></div>
                        <div class="whale-muted" id="whale-count"></div>
                    </div>
                    <div class="whale-grid-2">
                        <div class="whale-panel">
                            <h4>Current batch</h4>
                            <div class="whale-current" id="whale-current"></div>
                        </div>
                        <div class="whale-panel">
                            <h4>Weekly trend</h4>
                            <div class="whale-bars" id="whale-week-bars"></div>
                        </div>
                    </div>
                    <div class="whale-grid-2" style="margin-top:16px">
                        <div class="whale-panel"><h4>Top topics</h4><div class="whale-rank" id="whale-topics"></div></div>
                        <div class="whale-panel"><h4>Destination domains</h4><div class="whale-rank" id="whale-destinations"></div></div>
                    </div>
                </section>

                <section class="whale-section" id="whale-campaigns">
                    <div class="whale-section-head">
                        <div><h3>Campagne</h3><p>Secondo livello: performance per campagna, con esempi di placement apribili.</p></div>
                    </div>
                    <div class="whale-campaigns" id="whale-campaign-list"></div>
                </section>

                <section class="whale-section" id="whale-placements">
                    <div class="whale-section-head">
                        <div><h3>Placement & backlink</h3><p>Terzo livello: URL pubblicati, backlink ricevuti, DR e destinazione.</p></div>
                        <div class="whale-muted" id="whale-placement-note"></div>
                    </div>
                    <div class="whale-table-wrap"><table class="whale-table">
                        <thead><tr><th>Data</th><th>Campagna</th><th>Publisher</th><th>DR</th><th>Articolo</th><th>Backlink</th><th>New RD</th></tr></thead>
                        <tbody id="whale-placement-table"></tbody>
                    </table></div>
                </section>

                <section class="whale-section" id="whale-publishers">
                    <div class="whale-section-head">
                        <div><h3>Publisher CRM</h3><p>Quarto livello: contatti publisher IT, subscription state, storico backlink e topic.</p></div>
                        <div class="whale-muted" id="whale-publisher-note"></div>
                    </div>
                    <div class="whale-table-wrap"><table class="whale-table">
                        <thead><tr><th>Status</th><th>Email</th><th>Dominio</th><th>DR</th><th>BL storici</th><th>Topic</th><th>Esempio</th></tr></thead>
                        <tbody id="whale-publisher-table"></tbody>
                    </table></div>
                </section>

                <section class="whale-section" id="whale-reports">
                    <div class="whale-section-head">
                        <div><h3>Report & risorse</h3><p>Ultimo livello: report history IT e link operativi Whale.</p></div>
                    </div>
                    <div class="whale-grid-2">
                        <div class="whale-panel"><h4>Report history</h4><div id="whale-report-list"></div></div>
                        <div class="whale-panel"><h4>Risorse operative</h4><div class="whale-resource-grid" id="whale-resource-list"></div></div>
                    </div>
                </section>
            </div>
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

    function renderDynamic() {
        const d = data();
        const rows = filteredPlacements();
        renderKpis(d, rows);
        renderOverview(d, rows);
        renderCampaigns(filteredCampaigns());
        renderPlacements(rows);
        renderPublishers(d.publishers || []);
        renderReports(d.reports || [], d.resources || []);
    }

    function renderKpis(d, rows) {
        const uniqueArticles = new Set(rows.map((r) => r.rp_url).filter(Boolean)).size;
        const uniquePubs = new Set(rows.map((r) => r.publisher_domain).filter(Boolean)).size;
        const drs = rows.map((r) => Number(r.dr || 0)).filter(Boolean);
        const avgDr = drs.length ? (drs.reduce((a, b) => a + b, 0) / drs.length).toFixed(1) : "0";
        const campaigns = new Set(rows.map((r) => r.campaign).filter((c) => c && c !== "Unassigned")).size;
        $("#whale-kpis").innerHTML = [
            ["Backlink", rows.length, "righe italiane WHALE"],
            ["Articoli RP", uniqueArticles, "published article unici"],
            ["Campagne", campaigns, `${fmt(d.meta.campaigns)} totali nel dataset`],
            ["Publisher", uniquePubs, "domini che hanno pubblicato"],
            ["AVG DR", avgDr, "calcolato sui placement filtrati"],
            ["New RD", rows.filter((r) => String(r.new_rd || "").toLowerCase().startsWith("yes")).length, `${fmt(d.meta.new_rd)} totali`],
        ].map(([label, value, note]) => `<div class="whale-kpi"><span>${label}</span><strong>${fmt(value)}</strong><small>${esc(note)}</small></div>`).join("");
        $("#whale-count").textContent = `${fmt(rows.length)} placement filtrati · ${fmt(d.meta.total_backlinks)} totali`;
    }

    function renderOverview(d, rows) {
        const cb = d.meta.current_batch || {};
        $("#whale-current").innerHTML = [
            ["Campagne", cb.campaigns],
            ["Backlink", cb.backlinks],
            ["RP", cb.rp],
            ["Email", cb.email_sent],
            ["AVG DR", cb.avg_dr],
        ].map(([label, value]) => `<div class="whale-mini-stat"><strong>${fmt(value)}</strong><span>${label}</span></div>`).join("");

        const weeks = [...(d.weekly || [])].slice(0, 14).reverse();
        const maxBl = Math.max(1, ...weeks.map((w) => w.backlinks || 0));
        $("#whale-week-bars").innerHTML = weeks.map((w) => {
            const h = Math.max(4, Math.round((w.backlinks / maxBl) * 140));
            return `<div class="whale-bar" title="Week ${w.week}: ${w.backlinks} BL, ${w.rp} RP">
                <div class="whale-bar-fill" style="height:${h}px"></div><span>W${w.week}</span>
            </div>`;
        }).join("");

        renderRank("#whale-topics", rollup(rows, "topic").slice(0, 8), "count");
        renderRank("#whale-destinations", rollup(rows, "destination_domain").slice(0, 8), "count");
    }

    function rollup(rows, field) {
        const counts = new Map();
        rows.forEach((r) => {
            const key = r[field] || "Unknown";
            counts.set(key, (counts.get(key) || 0) + 1);
        });
        return [...counts.entries()].map(([name, count]) => ({ name, count })).sort((a, b) => b.count - a.count);
    }

    function renderRank(sel, rows) {
        const max = Math.max(1, ...rows.map((r) => r.count));
        $(sel).innerHTML = rows.map((r) => `<div class="whale-rank-row">
            <div class="whale-rank-name" title="${esc(r.name)}">${esc(r.name)}</div>
            <div class="whale-rank-track"><div class="whale-rank-fill" style="width:${Math.round((r.count / max) * 100)}%"></div></div>
            <div>${fmt(r.count)}</div>
        </div>`).join("") || `<div class="whale-empty">No data</div>`;
    }

    function renderCampaigns(campaigns) {
        $("#whale-campaign-list").innerHTML = campaigns.slice(0, 60).map((c) => {
            const samples = (c.sample_placements || []).slice(0, 5).map((p) =>
                `<a href="${esc(p.rp_url)}" target="_blank">${esc(shortUrl(p.rp_url))}</a>`
            ).join("");
            return `<article class="whale-campaign-card">
                <h4 title="${esc(c.name)}">${esc(c.name)}</h4>
                <div class="whale-campaign-meta">${esc(c.topic)} · ${c.first_date ? niceDate(c.first_date) : "-"} → ${c.last_date ? niceDate(c.last_date) : "-"}</div>
                <div class="whale-campaign-stats">
                    <div><strong>${fmt(c.backlinks)}</strong><span>BL</span></div>
                    <div><strong>${fmt(c.unique_rp)}</strong><span>RP</span></div>
                    <div><strong>${fmt(c.publishers)}</strong><span>Pub.</span></div>
                    <div><strong>${c.avg_dr || "-"}</strong><span>DR</span></div>
                </div>
                <button class="whale-action whale-focus-campaign" data-campaign="${esc(c.name)}">Filtra</button>
                <details><summary>Placement sample</summary><div class="whale-sample-list">${samples || "Nessun URL"}</div></details>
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
        $("#whale-placement-note").textContent = `Mostro ${fmt(Math.min(rows.length, limit))} di ${fmt(rows.length)} righe`;
        $("#whale-placement-table").innerHTML = rows.slice(0, limit).map((p) => `<tr>
            <td>${niceDate(p.date)}</td>
            <td><strong>${esc(p.campaign)}</strong><br><span class="whale-muted">${esc(p.topic)}</span></td>
            <td>${esc(p.publisher_domain || "-")}</td>
            <td><span class="whale-pill ${drBand(p.dr) === "low" ? "bad" : drBand(p.dr) === "mid" ? "warn" : ""}">${p.dr || "-"}</span></td>
            <td>${p.rp_url ? `<a href="${esc(p.rp_url)}" target="_blank">${esc(shortUrl(p.rp_url))}</a>` : "-"}</td>
            <td>${p.backlink_url ? `<a href="${esc(p.backlink_url)}" target="_blank">${esc(shortUrl(p.backlink_url))}</a>` : "-"}</td>
            <td>${esc(p.new_rd || "-")}</td>
        </tr>`).join("") || `<tr><td colspan="7"><div class="whale-empty">Nessun placement con questi filtri.</div></td></tr>`;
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
        $("#whale-publisher-note").textContent = `${fmt(rows.length)} contatti publisher`;
        $("#whale-publisher-table").innerHTML = rows.slice(0, 450).map((p) => {
            const status = String(p.status || "Unknown");
            const cls = status === "Subscribed" ? "" : status.toLowerCase().includes("unsubscribe") ? "bad" : "warn";
            return `<tr>
                <td><span class="whale-pill ${cls}">${esc(status)}</span></td>
                <td>${p.email ? `<a href="mailto:${esc(p.email)}">${esc(p.email)}</a>` : "-"}</td>
                <td>${esc(p.domain || "-")}</td>
                <td>${p.dr || "-"}</td>
                <td>${fmt(p.backlinks || 0)}</td>
                <td>${esc(p.topic || "-")}</td>
                <td>${esc(p.example_campaign || "-")}</td>
            </tr>`;
        }).join("") || `<tr><td colspan="7"><div class="whale-empty">Nessun publisher.</div></td></tr>`;
    }

    function renderReports(reports, resources) {
        $("#whale-report-list").innerHTML = reports.map((r) => `<div class="whale-resource" style="margin-bottom:10px">
            <strong>${esc(r.topic || r.title || "Report")}</strong>
            <span class="whale-pill">${esc(r.status || "Tracked")}</span>
            <p>${esc(r.title || "")}</p>
            <p class="whale-muted">Launch ${niceDate(r.launch_date)} · ${fmt((r.placements || []).length)} placement · ${esc(r.docs || "")}</p>
        </div>`).join("") || `<div class="whale-empty">Nessun report IT tracciato.</div>`;
        $("#whale-resource-list").innerHTML = resources.slice(0, 24).map((r) => `<div class="whale-resource">
            <strong>${esc(r.name || "Risorsa")}</strong>
            ${r.url ? `<a href="${esc(r.url)}" target="_blank">Apri risorsa</a>` : ""}
            <p>${esc(r.description || "")}</p>
            <span class="whale-muted">${esc(r.section || "")}</span>
        </div>`).join("");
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
