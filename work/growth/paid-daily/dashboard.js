/* Chart runtime for the paid-daily dashboard.
   No external libraries: SVG built by hand, redrawn on filter change and on resize.
   Rules followed: one axis per chart (never dual), colour follows the entity (a filter
   never repaints the survivors), 2px surface gaps between touching marks, one tooltip
   listing every series at the hovered day. */
(function () {
  const DATA = window.__PAID_DAILY__;
  const rows = DATA.daily_rows;

  const CHANNEL_COLOR = {
    "Apple Ads": "var(--s1)",
    "Google App Campaigns": "var(--s2)",
    "Organic": "var(--s3)",
  };
  const OTHER = "var(--muted-mark)";
  const colorOf = (channel) => CHANNEL_COLOR[channel] || OTHER;

  const EVENT_LABEL = {
    af_complete_registration: "registrations",
    credit_used: "credit_used",
    af_purchase: "purchases",
  };
  const EVENT_COLOR = {
    af_complete_registration: "var(--s1)",
    credit_used: "var(--s2)",
    af_purchase: "var(--s3)",
  };

  const state = {
    days: 30,
    platform: "all",
    hidden: new Set(),
  };

  const num = (v) => (v === null || v === undefined || v === "" ? null : Number(v));
  const sum = (list) => list.reduce((total, v) => total + (num(v) || 0), 0);
  const eur = (v) => (v === null ? "—" : "€" + v.toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  const int = (v) => (v === null ? "—" : String(Math.round(v)));
  const ratio = (v, digits = 2) => (v === null ? "—" : v.toFixed(digits));
  const div = (a, b) => (b ? a / b : null);
  // event counts where the raw export supplies them, unique users where only the transcribed
  // charts do — `events_basis` on the row says which reading it is.
  const eventValue = (row, event) => {
    const count = num(row[event + "_events"]);
    return count === null ? num(row[event + "_users"]) : count;
  };

  function filtered() {
    let out = rows.filter((r) => r.availability === "available");
    if (state.platform !== "all") out = out.filter((r) => r.platform === state.platform);
    if (state.days) {
      const all = [...new Set(out.map((r) => r.date))].sort();
      const cut = all[Math.max(0, all.length - state.days)];
      out = out.filter((r) => r.date >= cut);
    }
    return out;
  }

  function channelsIn(list) {
    const found = [...new Set(list.map((r) => r.channel_display))];
    const order = ["Apple Ads", "Google App Campaigns", "Organic"];
    return [...order.filter((c) => found.includes(c)), ...found.filter((c) => !order.includes(c)).sort()];
  }

  const daysIn = (list) => [...new Set(list.map((r) => r.date))].sort();

  /* ---------------------------------------------------------------- chart core */

  const PAD = { top: 18, right: 16, bottom: 26, left: 46 };
  const svgNS = "http://www.w3.org/2000/svg";

  function el(name, attrs, parent) {
    const node = document.createElementNS(svgNS, name);
    for (const key in attrs) node.setAttribute(key, attrs[key]);
    if (parent) parent.appendChild(node);
    return node;
  }

  function niceMax(value) {
    if (!value) return 1;
    const magnitude = Math.pow(10, Math.floor(Math.log10(value)));
    const steps = [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10];
    for (const step of steps) if (value <= step * magnitude) return step * magnitude;
    return 10 * magnitude;
  }

  const tooltip = document.getElementById("tooltip");

  function showTooltip(event, title, lines) {
    tooltip.textContent = "";
    const head = document.createElement("div");
    head.className = "tt-title";
    head.textContent = title;
    tooltip.appendChild(head);
    lines.forEach((line) => {
      const row = document.createElement("div");
      row.className = "tt-row";
      const key = document.createElement("span");
      key.className = "tt-key";
      key.style.background = line.color || "transparent";
      const value = document.createElement("strong");
      value.textContent = line.value;
      const label = document.createElement("span");
      label.className = "tt-label";
      label.textContent = line.label;
      row.append(key, value, label);
      tooltip.appendChild(row);
    });
    tooltip.hidden = false;
    const box = tooltip.getBoundingClientRect();
    let x = event.clientX + 14;
    let y = event.clientY + 14;
    if (x + box.width > window.innerWidth - 8) x = event.clientX - box.width - 14;
    if (y + box.height > window.innerHeight - 8) y = event.clientY - box.height - 14;
    tooltip.style.transform = `translate(${x}px, ${y}px)`;
  }

  const hideTooltip = () => { tooltip.hidden = true; };

  /** Shared frame: axes, gridlines, x labels, and one transparent hit column per day. */
  function frame(host, days, max, formatY) {
    host.textContent = "";
    const width = host.clientWidth || 640;
    const height = host.clientHeight || 260;
    const svg = el("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img" }, host);
    const plotW = width - PAD.left - PAD.right;
    const plotH = height - PAD.top - PAD.bottom;
    const y = (value) => PAD.top + plotH - (value / max) * plotH;
    const band = plotW / Math.max(days.length, 1);

    for (let i = 0; i <= 4; i++) {
      const value = (max / 4) * i;
      el("line", { x1: PAD.left, x2: width - PAD.right, y1: y(value), y2: y(value), class: i ? "grid" : "axis" }, svg);
      const label = el("text", { x: PAD.left - 8, y: y(value) + 4, class: "tick", "text-anchor": "end" }, svg);
      label.textContent = formatY(value);
    }
    const step = Math.max(1, Math.ceil(days.length / 10));
    days.forEach((day, index) => {
      if (index % step) return;
      const label = el("text", { x: PAD.left + band * (index + 0.5), y: height - 8, class: "tick", "text-anchor": "middle" }, svg);
      label.textContent = day.slice(5);
    });
    return { svg, width, height, plotH, y, band, marks: el("g", {}, svg) };
  }

  function hitColumns(ctx, days, tooltipFor) {
    const layer = el("g", {}, ctx.svg);
    days.forEach((day, index) => {
      const rect = el("rect", {
        x: PAD.left + ctx.band * index, y: PAD.top, width: ctx.band, height: ctx.plotH,
        class: "hit", tabindex: "0", role: "button", "aria-label": day,
      }, layer);
      const enter = (event) => {
        const info = tooltipFor(day);
        if (info && info.lines.length) showTooltip(event, day, info.lines);
        rect.classList.add("hot");
      };
      rect.addEventListener("pointermove", enter);
      rect.addEventListener("mousemove", enter);
      rect.addEventListener("focus", (e) => {
        const box = rect.getBoundingClientRect();
        enter({ clientX: box.left + box.width / 2, clientY: box.top + 40 });
      });
      const leave = () => { hideTooltip(); rect.classList.remove("hot"); };
      rect.addEventListener("pointerleave", leave);
      rect.addEventListener("mouseleave", leave);
      rect.addEventListener("blur", () => { hideTooltip(); rect.classList.remove("hot"); });
    });
  }

  const GAP = 2;

  /** Stacked columns: one stack per day, one segment per series. */
  function stackedBars(host, days, series, format) {
    const totals = days.map((day) => sum(series.map((s) => s.byDay[day] || 0)));
    const max = niceMax(Math.max(...totals, 0));
    const ctx = frame(host, days, max, format.axis);
    const barW = Math.min(24, ctx.band * 0.62);
    days.forEach((day, index) => {
      let baseline = ctx.y(0);
      series.forEach((s) => {
        const value = s.byDay[day] || 0;
        if (!value) return;
        const top = baseline - (value / max) * ctx.plotH;
        const height = Math.max(1, baseline - top - GAP);
        el("rect", {
          x: PAD.left + ctx.band * index + (ctx.band - barW) / 2, y: top, width: barW, height,
          rx: 4, fill: s.color, class: "bar",
        }, ctx.marks);
        baseline = top;
      });
    });
    hitColumns(ctx, days, (day) => ({
      lines: series.filter((s) => s.byDay[day]).map((s) => ({ color: s.color, value: format.value(s.byDay[day]), label: s.label })),
    }));
  }

  /** Grouped columns: two or three series side by side, same unit, one axis. */
  function groupedBars(host, days, series, format) {
    const max = niceMax(Math.max(...days.map((day) => Math.max(...series.map((s) => s.byDay[day] || 0))), 0));
    const ctx = frame(host, days, max, format.axis);
    const slot = Math.min(24, (ctx.band * 0.72) / series.length);
    days.forEach((day, index) => {
      const groupWidth = slot * series.length;
      series.forEach((s, position) => {
        const value = s.byDay[day];
        if (!value) return;
        const top = ctx.y(value);
        el("rect", {
          x: PAD.left + ctx.band * index + (ctx.band - groupWidth) / 2 + position * slot,
          y: top, width: Math.max(2, slot - GAP), height: Math.max(1, ctx.y(0) - top),
          rx: 4, fill: s.color, class: "bar",
        }, ctx.marks);
      });
    });
    hitColumns(ctx, days, (day) => ({
      lines: series.map((s) => ({ color: s.color, value: format.value(s.byDay[day] ?? null), label: s.label })),
    }));
  }

  /** Lines with end markers; gaps where a value is not measurable. */
  function lines(host, days, series, format) {
    const values = series.flatMap((s) => days.map((d) => s.byDay[d]).filter((v) => v !== null && v !== undefined));
    const max = niceMax(Math.max(...values, 0));
    const ctx = frame(host, days, max, format.axis);
    series.forEach((s) => {
      let path = "";
      let open = false;
      days.forEach((day, index) => {
        const value = s.byDay[day];
        const x = PAD.left + ctx.band * (index + 0.5);
        if (value === null || value === undefined) { open = false; return; }
        path += `${open ? "L" : "M"}${x} ${ctx.y(value)}`;
        open = true;
      });
      if (path) el("path", { d: path, fill: "none", stroke: s.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, ctx.marks);
      days.forEach((day, index) => {
        const value = s.byDay[day];
        if (value === null || value === undefined) return;
        el("circle", { cx: PAD.left + ctx.band * (index + 0.5), cy: ctx.y(value), r: 4, fill: s.color, class: "dot" }, ctx.marks);
      });
    });
    hitColumns(ctx, days, (day) => ({
      lines: series.filter((s) => s.byDay[day] !== null && s.byDay[day] !== undefined)
        .map((s) => ({ color: s.color, value: format.value(s.byDay[day]), label: s.label })),
    }));
  }

  /* ------------------------------------------------------------------- panels */

  function legend(host, series) {
    host.textContent = "";
    series.forEach((s) => {
      const item = document.createElement("button");
      item.className = "key" + (state.hidden.has(s.key) ? " off" : "");
      item.type = "button";
      const swatch = document.createElement("i");
      swatch.style.background = s.color;
      const label = document.createElement("span");
      label.textContent = s.label;
      item.append(swatch, label);
      item.addEventListener("click", () => {
        if (state.hidden.has(s.key)) state.hidden.delete(s.key); else state.hidden.add(s.key);
        render();
      });
      host.appendChild(item);
    });
  }

  function byDayFor(list, days, pick) {
    const map = Object.create(null);
    days.forEach((day) => { map[day] = null; });
    list.forEach((row) => {
      const value = pick(row);
      if (value === null || value === undefined) return;
      map[row.date] = (map[row.date] || 0) + value;
    });
    return map;
  }

  function panel(id, days, allSeries, format, kind) {
    const host = document.querySelector(`#${id} .plot`);
    const keys = document.querySelector(`#${id} .keys`);
    // a series with nothing in this slice is not a legend entry — it would read as "zero"
    const series = allSeries.filter((s) => days.some((day) => {
      const value = s.byDay[day];
      return value !== null && value !== undefined && value !== 0;
    }));
    const visible = series.filter((s) => !state.hidden.has(s.key));
    legend(keys, series);
    if (!days.length || !visible.length) {
      host.textContent = "";
      const empty = document.createElement("p");
      empty.className = "empty";
      empty.textContent = "Nothing to plot in this slice.";
      host.appendChild(empty);
      return;
    }
    ({ stacked: stackedBars, grouped: groupedBars, line: lines })[kind](host, days, visible, format);
  }

  const FORMAT_EUR = { axis: (v) => "€" + (v >= 100 ? Math.round(v) : v.toFixed(v < 10 ? 1 : 0)), value: (v) => eur(v) };
  const FORMAT_INT = { axis: (v) => String(Math.round(v)), value: (v) => int(v) };
  const FORMAT_RATIO = { axis: (v) => v.toFixed(v < 10 ? 1 : 0), value: (v) => ratio(v) };

  function kpis(list) {
    const paid = list.filter((r) => r.is_paid);
    const spend = sum(paid.map((r) => r.spend_eur));
    const installs = sum(paid.map((r) => r.installs));
    const revenue = sum(list.map((r) => r.revenue_eur));
    const credits = sum(list.map((r) => eventValue(r, "credit_used")));
    const registrations = sum(list.map((r) => eventValue(r, "af_complete_registration")));
    const tiles = [
      { label: "Paid spend", value: eur(spend), note: "native exports" },
      { label: "Paid installs", value: int(installs), note: "platform export (native)" },
      { label: "Blended CPI", value: installs >= 3 ? eur(div(spend, installs)) : "—", note: "hidden below 3 installs" },
      { label: "Revenue", value: eur(revenue), note: "gross, on activity date" },
      { label: "credit_used", value: int(credits), note: "unique users, attribution date" },
      { label: "Registrations", value: int(registrations), note: "unique users, attribution date" },
    ];
    const host = document.getElementById("kpis");
    host.textContent = "";
    tiles.forEach((tile) => {
      const card = document.createElement("div");
      card.className = "kpi";
      const label = document.createElement("span");
      label.className = "label";
      label.textContent = tile.label;
      const value = document.createElement("span");
      value.className = "value";
      value.textContent = tile.value;
      const note = document.createElement("span");
      note.className = "note";
      note.textContent = tile.note;
      card.append(label, value, note);
      host.appendChild(card);
    });
  }

  function table(list) {
    const host = document.getElementById("table-host");
    if (!host) return;  // the shareable build ships charts only
    host.textContent = "";
    const table = document.createElement("table");
    const head = document.createElement("thead");
    const headRow = document.createElement("tr");
    const columns = ["date", "platform", "channel_display", "campaign_name", "spend_eur", "installs",
      "installs_source", "installs_native", "installs_af",
      "af_complete_registration_events", "credit_used_events", "af_purchase_events",
      "revenue_eur", "cpi_eur", "roas_daily_activity", "flags"];
    columns.forEach((column) => {
      const cell = document.createElement("th");
      cell.textContent = column;
      headRow.appendChild(cell);
    });
    head.appendChild(headRow);
    const body = document.createElement("tbody");
    [...list].reverse().slice(0, 300).forEach((row) => {
      const line = document.createElement("tr");
      columns.forEach((column) => {
        const cell = document.createElement("td");
        const value = row[column];
        cell.textContent = Array.isArray(value) ? value.join(" ") : (value === null || value === undefined ? "—" : String(value));
        line.appendChild(cell);
      });
      body.appendChild(line);
    });
    table.append(head, body);
    host.appendChild(table);
  }

  function render() {
    const list = filtered();
    const days = daysIn(list);
    const channels = channelsIn(list);
    kpis(list);

    // `installs` is the authoritative count: platform export on paid, AppsFlyer on organic.
    const installSeries = channels.map((channel) => ({
      key: "inst:" + channel, label: channel, color: colorOf(channel),
      byDay: byDayFor(list.filter((r) => r.channel_display === channel), days, (r) => num(r.installs)),
    }));
    panel("chart-installs", days, installSeries, FORMAT_INT, "stacked");

    const spendSeries = channels.filter((c) => c !== "Organic").map((channel) => ({
      key: "spend:" + channel, label: channel, color: colorOf(channel),
      byDay: byDayFor(list.filter((r) => r.channel_display === channel), days, (r) => num(r.spend_eur)),
    }));
    panel("chart-spend", days, spendSeries, FORMAT_EUR, "stacked");

    panel("chart-money", days, [
      { key: "money:spend", label: "spend", color: "var(--s1)", byDay: byDayFor(list, days, (r) => num(r.spend_eur)) },
      { key: "money:revenue", label: "revenue", color: "var(--s2)", byDay: byDayFor(list, days, (r) => num(r.revenue_eur)) },
    ], FORMAT_EUR, "grouped");

    // Paid only: organic has no native side, so including it would inflate the AppsFlyer bar
    // and invert the comparison this chart exists to make.
    const paidRows = list.filter((r) => r.is_paid);
    panel("chart-gap", days, [
      { key: "gap:native", label: "native (platform)", color: "var(--s1)", byDay: byDayFor(paidRows, days, (r) => num(r.installs_native)) },
      { key: "gap:af", label: "attributed (AppsFlyer)", color: "var(--s2)", byDay: byDayFor(paidRows, days, (r) => num(r.installs_af)) },
    ], FORMAT_INT, "grouped");

    const cpiSeries = channels.filter((c) => c !== "Organic").map((channel) => {
      const spend = byDayFor(list.filter((r) => r.channel_display === channel), days, (r) => num(r.spend_eur));
      const installs = byDayFor(list.filter((r) => r.channel_display === channel), days, (r) => num(r.installs));
      const byDay = Object.create(null);
      days.forEach((day) => { byDay[day] = installs[day] ? div(spend[day] || 0, installs[day]) : null; });
      return { key: "cpi:" + channel, label: channel, color: colorOf(channel), byDay };
    });
    panel("chart-cpi", days, cpiSeries, FORMAT_EUR, "line");

    const eventSeries = Object.keys(EVENT_LABEL).map((event) => ({
      key: "ev:" + event, label: EVENT_LABEL[event], color: EVENT_COLOR[event],
      byDay: byDayFor(list, days, (r) => eventValue(r, event)),
    }));
    panel("chart-events", days, eventSeries, FORMAT_INT, "stacked");

    const spendAll = byDayFor(list, days, (r) => num(r.spend_eur));
    const creditsAll = byDayFor(list, days, (r) => eventValue(r, "credit_used"));
    const costPerCredit = Object.create(null);
    days.forEach((day) => { costPerCredit[day] = creditsAll[day] ? div(spendAll[day] || 0, creditsAll[day]) : null; });
    // one unit per axis: the EUR cost only. The volume behind it lives in the events chart.
    panel("chart-credit", days, [
      { key: "cc:cost", label: "cost per credit_used", color: "var(--s2)", byDay: costPerCredit },
    ], FORMAT_EUR, "line");

    table(list);
    document.getElementById("slice").textContent =
      `${days.length} days · ${list.length} rows · platform: ${state.platform}`;
  }

  /* ------------------------------------------------------------------ controls */

  document.querySelectorAll("[data-range]").forEach((button) => {
    button.addEventListener("click", () => {
      state.days = Number(button.dataset.range);
      document.querySelectorAll("[data-range]").forEach((other) => other.classList.toggle("on", other === button));
      render();
    });
  });
  document.querySelectorAll("[data-platform]").forEach((button) => {
    button.addEventListener("click", () => {
      state.platform = button.dataset.platform;
      document.querySelectorAll("[data-platform]").forEach((other) => other.classList.toggle("on", other === button));
      render();
    });
  });

  let resizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(render, 120);
  });

  render();
})();
