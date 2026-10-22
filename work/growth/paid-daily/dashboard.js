/* Interactive runtime for the paid-daily dashboard.
   No external libraries: SVG is built by hand and redrawn on every filter change.
   One unit per plot, stable entity colours, honest gaps for values that are not measured. */
(function () {
  const DATA = window.__PAID_DAILY__;
  const rows = DATA.daily_rows;
  const playDeviceRows = DATA.google_play_device_impression_rows || [];
  const storeImpressionRows = DATA.store_impression_rows || [];
  const productInventoryRows = DATA.product_inventory_rows || [];
  const estimatedCreditRows = DATA.estimated_credit_rows || [];
  const estimatedCreditSummary = DATA.estimated_credit_summary || {};
  const metricCoverage = DATA.metric_coverage || {};
  const confirmedPurchases = DATA.confirmed_purchase_rows || [];
  const campaignInventoryRows = DATA.campaign_inventory_rows || [];
  const campaignInventorySummary = DATA.campaign_inventory_summary || {};
  const paidSources = new Set(
    rows.filter((row) => row.is_paid).map((row) => row.channel_display),
  );

  const CHANNEL_COLOR = {
    "Apple Ads": "var(--source-apple)",
    "Google App Campaigns": "var(--source-google)",
    "Meta": "var(--source-meta)",
    "Organic": "var(--source-organic)",
    "Google Play Store": "var(--store-play)",
    "App Store": "var(--store-app)",
  };
  const OTHER = "var(--muted-mark)";
  const colorOf = (channel) => CHANNEL_COLOR[channel] || OTHER;

  const EVENT_LABEL = {
    af_complete_registration: "registrations",
    credit_used: "inventory users",
    af_purchase: "credit purchasers",
  };
  const FUNNEL_COLOR = {
    install: "var(--event-install)",
    af_complete_registration: "var(--event-registration)",
    credit_used: "var(--event-inventory)",
    af_purchase: "var(--event-purchase)",
    inventory_created: "var(--product-created)",
    inventory_signed: "var(--product-signed)",
  };
  const GRAIN_LABEL = { day: "day", week: "week", month: "month" };

  const allDates = [...new Set(rows.map((row) => row.date))].sort();
  const dataMin = allDates[0] || "";
  const dataMax = allDates[allDates.length - 1] || "";
  const state = {
    days: 30,
    from: null,
    to: null,
    grain: "day",
    platform: "all",
    sources: new Set(),
    hidden: new Set(),
  };

  const num = (value) => (
    value === null || value === undefined || value === "" ? null : Number(value)
  );
  const valuesMeasured = (list) => list.map(num).filter((value) => value !== null);
  const sumMeasured = (list) => {
    const measured = valuesMeasured(list);
    return measured.length ? measured.reduce((total, value) => total + value, 0) : null;
  };
  const eur = (value) => (
    value === null ? "—" : "€" + value.toLocaleString("en-GB", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })
  );
  const int = (value) => (value === null ? "—" : String(Math.round(value)));
  const decimal = (value, digits = 1) => (value === null ? "—" : value.toFixed(digits));
  const pct = (value) => (value === null ? "—" : `${value.toFixed(1)}%`);
  const div = (numerator, denominator) => (
    numerator === null || numerator === undefined || !denominator ? null : numerator / denominator
  );
  const userValue = (row, event) => num(row[event + "_users"]);

  const parseUTC = (date) => new Date(date + "T00:00:00Z");
  const iso = (date) => date.toISOString().slice(0, 10);
  const addDays = (date, amount) => {
    const value = parseUTC(date);
    value.setUTCDate(value.getUTCDate() + amount);
    return iso(value);
  };
  const later = (a, b) => (a > b ? a : b);
  const earlier = (a, b) => (a < b ? a : b);

  function selectedBounds() {
    if (!dataMin || !dataMax) return { from: "", to: "" };
    if (state.from && state.to) return { from: state.from, to: state.to };
    if (!state.days) return { from: dataMin, to: dataMax };
    return { from: later(dataMin, addDays(dataMax, -(state.days - 1))), to: dataMax };
  }

  function dateFiltered() {
    const bounds = selectedBounds();
    let out = rows.filter((row) => row.availability !== "not_available");
    if (bounds.from) out = out.filter((row) => row.date >= bounds.from && row.date <= bounds.to);
    return out;
  }

  // Same-length window immediately before the selected one; null when it would
  // start before the first measured day (a partial window is not comparable).
  function previousBounds() {
    const bounds = selectedBounds();
    if (!bounds.from) return null;
    const length = Math.round((parseUTC(bounds.to) - parseUTC(bounds.from)) / 86400000) + 1;
    const from = addDays(bounds.from, -length);
    if (from < dataMin) return null;
    return { from, to: addDays(bounds.from, -1), length };
  }

  function filtered(bounds = null) {
    let out = bounds
      ? rows.filter((row) => row.availability !== "not_available"
        && row.date >= bounds.from && row.date <= bounds.to)
      : dateFiltered();
    if (state.platform !== "all") out = out.filter((row) => row.platform === state.platform);
    out = out.filter((row) => state.sources.has(row.channel_display));
    return out;
  }

  function channelsIn(list) {
    const found = [...new Set(list.map((row) => row.channel_display))];
    const order = ["Apple Ads", "Google App Campaigns", "Meta", "Organic"];
    return [
      ...order.filter((channel) => found.includes(channel)),
      ...found.filter((channel) => !order.includes(channel)).sort(),
    ];
  }

  const availableSources = channelsIn(
    rows.filter((row) => row.availability !== "not_available"),
  );
  availableSources.forEach((source) => state.sources.add(source));

  function periodKey(date) {
    if (state.grain === "day") return date;
    if (state.grain === "month") return date.slice(0, 7) + "-01";
    const value = parseUTC(date);
    const offset = (value.getUTCDay() + 6) % 7;
    value.setUTCDate(value.getUTCDate() - offset);
    return iso(value);
  }

  function naturalPeriodEnd(key) {
    if (state.grain === "day") return key;
    if (state.grain === "week") return addDays(key, 6);
    const value = parseUTC(key);
    value.setUTCMonth(value.getUTCMonth() + 1);
    value.setUTCDate(0);
    return iso(value);
  }

  const SHORT_MONTH = new Intl.DateTimeFormat("en-GB", { month: "short", timeZone: "UTC" });
  const LONG_DATE = new Intl.DateTimeFormat("en-GB", {
    day: "numeric", month: "short", year: "numeric", timeZone: "UTC",
  });
  const MONTH_YEAR = new Intl.DateTimeFormat("en-GB", {
    month: "short", year: "numeric", timeZone: "UTC",
  });

  const humanDate = (date) => LONG_DATE.format(parseUTC(date));
  function compactRange(start, end) {
    const first = parseUTC(start);
    const last = parseUTC(end);
    if (start === end) return `${first.getUTCDate()} ${SHORT_MONTH.format(first)}`;
    if (first.getUTCMonth() === last.getUTCMonth()) {
      return `${first.getUTCDate()}–${last.getUTCDate()} ${SHORT_MONTH.format(last)}`;
    }
    return `${first.getUTCDate()} ${SHORT_MONTH.format(first)}–${last.getUTCDate()} ${SHORT_MONTH.format(last)}`;
  }

  function periodsIn(list) {
    const bounds = selectedBounds();
    const keys = [...new Set(list.map((row) => periodKey(row.date)))].sort();
    return keys.map((key) => {
      const naturalEnd = naturalPeriodEnd(key);
      const visibleStart = later(key, bounds.from);
      const visibleEnd = earlier(naturalEnd, bounds.to);
      const partial = visibleStart !== key || visibleEnd !== naturalEnd;
      const short = state.grain === "month"
        ? MONTH_YEAR.format(parseUTC(key))
        : compactRange(visibleStart, visibleEnd);
      const full = state.grain === "day"
        ? humanDate(key)
        : `${humanDate(visibleStart)} – ${humanDate(visibleEnd)}${partial ? " · partial" : ""}`;
      return { key, start: visibleStart, end: visibleEnd, short, full, partial };
    });
  }

  function panelTitles() {
    const unit = GRAIN_LABEL[state.grain];
    const titles = {
      "chart-installs": `Installs per ${unit}`,
      "chart-spend": `Spend per ${unit}`,
      "chart-impressions": `Impressions per ${unit}`,
      "chart-play-devices": state.grain === "day" ? "Google Play device reach per day" : `Google Play device-days per ${unit}`,
      "chart-cpi": `CPI per ${unit}`,
      "chart-events": `Users & inventories by funnel stage per ${unit}`,
      "chart-funnel-drop": `Install → inventory conversion per ${unit}`,
    };
    Object.entries(titles).forEach(([id, title]) => {
      document.querySelector(`#${id} h3`).textContent = title;
    });
  }

  /* ---------------------------------------------------------------- chart core */

  const PAD = { top: 18, right: 16, bottom: 30, left: 50 };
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

  function signedBounds(values) {
    if (!values.length) return { min: -1, max: 1 };
    let min = Math.min(0, ...values);
    let max = Math.max(0, ...values);
    if (min === max) return min === 0 ? { min: -1, max: 1 } : { min: min - 1, max: max + 1 };
    const pad = (max - min) * 0.08;
    if (min < 0) min -= pad;
    if (max > 0) max += pad;
    return { min, max };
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

  function frame(host, periods, min, max, formatY) {
    host.textContent = "";
    const width = host.clientWidth || 640;
    const height = host.clientHeight || 260;
    const svg = el("svg", {
      width, height, viewBox: `0 0 ${width} ${height}`, role: "img",
    }, host);
    const plotW = width - PAD.left - PAD.right;
    const plotH = height - PAD.top - PAD.bottom;
    const span = max - min || 1;
    const y = (value) => PAD.top + ((max - value) / span) * plotH;
    const band = plotW / Math.max(periods.length, 1);

    for (let index = 0; index <= 4; index++) {
      const value = min + (span / 4) * index;
      const isZero = Math.abs(value) < span / 10000;
      el("line", {
        x1: PAD.left,
        x2: width - PAD.right,
        y1: y(value),
        y2: y(value),
        class: isZero ? "axis zero" : "grid",
      }, svg);
      const label = el("text", {
        x: PAD.left - 8,
        y: y(value) + 4,
        class: "tick",
        "text-anchor": "end",
      }, svg);
      label.textContent = formatY(value);
    }
    const step = Math.max(1, Math.ceil(periods.length / 9));
    periods.forEach((period, index) => {
      if (index % step) return;
      const label = el("text", {
        x: PAD.left + band * (index + 0.5),
        y: height - 8,
        class: "tick",
        "text-anchor": "middle",
      }, svg);
      label.textContent = period.short;
    });
    return { svg, width, height, plotH, y, band, pad: PAD, marks: el("g", {}, svg) };
  }

  function tooltipLines(key, series, fallbackFormat) {
    return series.map((item) => {
      const value = item.byPeriod[key];
      const format = item.format || fallbackFormat;
      const label = typeof item.tooltipLabel === "function"
        ? item.tooltipLabel(key)
        : item.label;
      return {
        color: item.color,
        value: format.value(value === undefined ? null : value),
        label,
      };
    });
  }

  function hitColumns(ctx, periods, tooltipFor) {
    const layer = el("g", {}, ctx.svg);
    const pad = ctx.pad || PAD;
    periods.forEach((period, index) => {
      const rect = el("rect", {
        x: pad.left + ctx.band * index,
        y: pad.top,
        width: ctx.band,
        height: ctx.plotH,
        class: "hit",
        tabindex: "0",
        role: "button",
        "aria-label": period.full,
      }, layer);
      const enter = (event) => {
        const lines = tooltipFor(period.key);
        if (lines.length) showTooltip(event, period.full, lines);
        rect.classList.add("hot");
      };
      rect.addEventListener("pointermove", enter);
      rect.addEventListener("mousemove", enter);
      rect.addEventListener("focus", () => {
        const box = rect.getBoundingClientRect();
        enter({ clientX: box.left + box.width / 2, clientY: box.top + 40 });
      });
      const leave = () => { hideTooltip(); rect.classList.remove("hot"); };
      rect.addEventListener("pointerleave", leave);
      rect.addEventListener("mouseleave", leave);
      rect.addEventListener("blur", leave);
    });
  }

  const GAP = 2;

  function stackedBars(host, periods, series, format, options = {}) {
    const totals = periods.map((period) => (
      sumMeasured(series.map((item) => item.byPeriod[period.key])) || 0
    ));
    const max = niceMax(Math.max(...totals, 0));
    const ctx = frame(host, periods, 0, max, format.axis);
    const barW = Math.min(24, ctx.band * 0.62);
    periods.forEach((period, index) => {
      let baseline = ctx.y(0);
      series.forEach((item) => {
        const value = item.byPeriod[period.key];
        if (value === null || value === undefined || value === 0) return;
        const top = baseline - (value / max) * ctx.plotH;
        const height = Math.max(1, baseline - top - GAP);
        el("rect", {
          x: PAD.left + ctx.band * index + (ctx.band - barW) / 2,
          y: top,
          width: barW,
          height,
          rx: 4,
          fill: item.color,
          class: "bar",
        }, ctx.marks);
        baseline = top;
      });
    });
    const tooltipSeries = options.tooltipSeries || series;
    hitColumns(ctx, periods, (key) => tooltipLines(key, tooltipSeries, format));
  }

  function groupedBars(host, periods, series, format, options = {}) {
    const max = niceMax(Math.max(...periods.map((period) => (
      Math.max(...series.map((item) => item.byPeriod[period.key] || 0))
    )), 0));
    const ctx = frame(host, periods, 0, max, format.axis);
    const slot = Math.min(24, (ctx.band * 0.72) / series.length);
    periods.forEach((period, index) => {
      const groupWidth = slot * series.length;
      series.forEach((item, position) => {
        const value = item.byPeriod[period.key];
        if (value === null || value === undefined || value === 0) return;
        const top = ctx.y(value);
        el("rect", {
          x: PAD.left + ctx.band * index + (ctx.band - groupWidth) / 2 + position * slot,
          y: top,
          width: Math.max(2, slot - GAP),
          height: Math.max(1, ctx.y(0) - top),
          rx: 4,
          fill: item.color,
          class: "bar",
        }, ctx.marks);
      });
    });
    const tooltipSeries = options.tooltipSeries || series;
    hitColumns(ctx, periods, (key) => tooltipLines(key, tooltipSeries, format));
  }

  function comboChart(host, periods, bars, line, barFormat, lineFormat, options = {}) {
    host.textContent = "";
    const pad = { top: 26, right: 54, bottom: 30, left: 50 };
    const width = host.clientWidth || 640;
    const height = host.clientHeight || 280;
    const svg = el("svg", {
      width, height, viewBox: `0 0 ${width} ${height}`, role: "img",
    }, host);
    const plotW = width - pad.left - pad.right;
    const plotH = height - pad.top - pad.bottom;
    const band = plotW / Math.max(periods.length, 1);
    const barValues = bars.flatMap((item) => (
      periods.map((period) => item.byPeriod[period.key])
        .filter((value) => value !== null && value !== undefined)
    ));
    const barMax = niceMax(Math.max(...barValues, 0));
    const lineValues = line
      ? periods.map((period) => line.byPeriod[period.key])
        .filter((value) => value !== null && value !== undefined)
      : [];
    const lineBounds = options.signedLine
      ? signedBounds(lineValues)
      : { min: 0, max: niceMax(Math.max(...lineValues, 0)) };
    const lineSpan = lineBounds.max - lineBounds.min || 1;
    const yBar = (value) => pad.top + plotH - (value / barMax) * plotH;
    const yLine = (value) => (
      pad.top + ((lineBounds.max - value) / lineSpan) * plotH
    );
    const marks = el("g", {}, svg);

    for (let index = 0; index <= 4; index++) {
      const fraction = index / 4;
      const leftValue = barMax * fraction;
      const rightValue = lineBounds.min + lineSpan * fraction;
      const y = pad.top + plotH - fraction * plotH;
      el("line", {
        x1: pad.left,
        x2: width - pad.right,
        y1: y,
        y2: y,
        class: Math.abs(rightValue) < lineSpan / 10000 ? "axis zero" : "grid",
      }, svg);
      const leftLabel = el("text", {
        x: pad.left - 8, y: y + 4, class: "tick", "text-anchor": "end",
      }, svg);
      leftLabel.textContent = barFormat.axis(leftValue);
      if (line) {
        const rightLabel = el("text", {
          x: width - pad.right + 8, y: y + 4, class: "tick", "text-anchor": "start",
        }, svg);
        rightLabel.textContent = lineFormat.axis(rightValue);
      }
    }

    const step = Math.max(1, Math.ceil(periods.length / 9));
    periods.forEach((period, index) => {
      if (index % step) return;
      const label = el("text", {
        x: pad.left + band * (index + 0.5),
        y: height - 8,
        class: "tick",
        "text-anchor": "middle",
      }, svg);
      label.textContent = period.short;
    });

    if (bars.length) {
      const slot = Math.min(22, (band * 0.72) / bars.length);
      periods.forEach((period, index) => {
        const groupWidth = slot * bars.length;
        bars.forEach((item, position) => {
          const value = item.byPeriod[period.key];
          if (value === null || value === undefined || value === 0) return;
          const top = yBar(value);
          const x = pad.left + band * index + (band - groupWidth) / 2 + position * slot;
          el("rect", {
            x,
            y: top,
            width: Math.max(2, slot - GAP),
            height: Math.max(1, yBar(0) - top),
            rx: 4,
            fill: item.color,
            class: "bar",
          }, marks);
          if (periods.length <= 14) {
            const label = el("text", {
              x: x + Math.max(2, slot - GAP) / 2,
              y: Math.max(pad.top + 10, top - 5),
              class: "value-label",
              "text-anchor": "middle",
              fill: item.color,
            }, marks);
            label.textContent = barFormat.value(value);
          }
        });
      });
    }

    if (line) {
      let path = "";
      let open = false;
      periods.forEach((period, index) => {
        const value = line.byPeriod[period.key];
        if (value === null || value === undefined) {
          open = false;
          return;
        }
        const x = pad.left + band * (index + 0.5);
        path += `${open ? "L" : "M"}${x} ${yLine(value)}`;
        open = true;
      });
      if (path) {
        el("path", {
          d: path,
          fill: "none",
          stroke: line.color,
          "stroke-width": line.width || 2.4,
          "stroke-linejoin": "round",
          "stroke-linecap": "round",
        }, marks);
      }
      const measuredCount = lineValues.length;
      periods.forEach((period, index) => {
        const value = line.byPeriod[period.key];
        if (value === null || value === undefined) return;
        const x = pad.left + band * (index + 0.5);
        const y = yLine(value);
        el("circle", {
          cx: x, cy: y, r: line.radius || 4, fill: line.color, class: "dot",
        }, marks);
        if (measuredCount <= 16) {
          const label = el("text", {
            x,
            y: Math.max(pad.top + 10, y - 9),
            class: "value-label",
            "text-anchor": "middle",
            fill: line.color,
          }, marks);
          label.textContent = lineFormat.value(value);
        }
      });
    }

    const tooltipSeries = options.tooltipSeries || [...bars, ...(line ? [line] : [])];
    hitColumns({
      svg, plotH, band, pad,
    }, periods, (key) => tooltipLines(key, tooltipSeries, barFormat));
  }

  function lines(host, periods, series, format, options = {}) {
    const values = series.flatMap((item) => (
      periods.map((period) => item.byPeriod[period.key])
        .filter((value) => value !== null && value !== undefined)
    ));
    const bounds = options.signed
      ? signedBounds(values)
      : { min: 0, max: niceMax(Math.max(...values, 0)) };
    const ctx = frame(host, periods, bounds.min, bounds.max, format.axis);
    series.forEach((item) => {
      let path = "";
      let open = false;
      periods.forEach((period, index) => {
        const value = item.byPeriod[period.key];
        const x = PAD.left + ctx.band * (index + 0.5);
        if (value === null || value === undefined) {
          open = false;
          return;
        }
        path += `${open ? "L" : "M"}${x} ${ctx.y(value)}`;
        open = true;
      });
      if (path) {
        el("path", {
          d: path,
          fill: "none",
          stroke: item.color,
          "stroke-width": item.width || 2,
          "stroke-linejoin": "round",
          "stroke-linecap": "round",
        }, ctx.marks);
      }
      periods.forEach((period, index) => {
        const value = item.byPeriod[period.key];
        if (value === null || value === undefined) return;
        el("circle", {
          cx: PAD.left + ctx.band * (index + 0.5),
          cy: ctx.y(value),
          r: item.radius || 4,
          fill: item.color,
          class: "dot",
        }, ctx.marks);
      });
    });
    const tooltipSeries = options.tooltipSeries || series;
    hitColumns(ctx, periods, (key) => tooltipLines(key, tooltipSeries, format));
  }

  /* ------------------------------------------------------------------- panels */

  function legend(host, series) {
    host.textContent = "";
    series.forEach((item) => {
      const button = document.createElement("button");
      button.className = "key" + (state.hidden.has(item.key) ? " off" : "");
      button.type = "button";
      const swatch = document.createElement("i");
      swatch.style.background = item.color;
      const label = document.createElement("span");
      label.textContent = item.label;
      button.append(swatch, label);
      button.addEventListener("click", () => {
        if (state.hidden.has(item.key)) state.hidden.delete(item.key);
        else state.hidden.add(item.key);
        render();
      });
      host.appendChild(button);
    });
  }

  function byPeriodFor(list, periods, pick) {
    const map = Object.create(null);
    periods.forEach((period) => { map[period.key] = null; });
    list.forEach((row) => {
      const key = periodKey(row.date);
      if (!(key in map)) return;
      const value = pick(row);
      if (value === null || value === undefined) return;
      map[key] = (map[key] === null ? 0 : map[key]) + value;
    });
    return map;
  }

  function dailyValues(list, pick) {
    const map = Object.create(null);
    list.forEach((row) => {
      const value = pick(row);
      if (value === null || value === undefined) return;
      map[row.date] = (map[row.date] === undefined ? 0 : map[row.date]) + value;
    });
    return map;
  }

  function sumDailyByPeriod(list, periods, pick, coverage = null) {
    const daily = dailyValues(list, pick);
    const values = Object.create(null);
    const measuredDays = Object.create(null);
    periods.forEach((period) => {
      let days;
      if (coverage) {
        const windows = coverage.windows || [[coverage.from, coverage.to]];
        const measured = new Set();
        windows.forEach(([from, to]) => {
          const start = later(period.start, from);
          const end = earlier(period.end, to);
          for (let date = start; date <= end; date = addDays(date, 1)) measured.add(date);
        });
        days = [...measured];
      } else {
        days = Object.keys(daily).filter((date) => date >= period.start && date <= period.end);
      }
      measuredDays[period.key] = days.length;
      values[period.key] = days.length
        ? days.reduce((total, date) => total + (daily[date] ?? 0), 0)
        : null;
    });
    return { values, measuredDays };
  }

  function eventCoverage(list, event = null) {
    if (event) {
      const platforms = [...new Set(list.map((row) => row.platform))];
      const declarations = platforms.map((platform) => metricCoverage[platform]?.[event]);
      if (declarations.some((entry) => entry !== undefined)) {
        return { windows: declarations.flatMap((entry) => entry?.windows || []) };
      }
      const field = event === "installs_af" ? event : event + "_users";
      const dates = list.filter((row) => num(row[field]) !== null).map((row) => row.date).sort();
      return { windows: dates.length ? [[dates[0], dates[dates.length - 1]]] : [] };
    }
    const dates = list.filter((row) => (
      Object.keys(EVENT_LABEL).some((event) => userValue(row, event) !== null)
    )).map((row) => row.date).sort();
    return dates.length ? { from: dates[0], to: dates[dates.length - 1] } : null;
  }

  function registrationCoveredRows(list) {
    if (Object.keys(metricCoverage).length) {
      return list.filter((row) => (metricCoverage[row.platform]?.af_complete_registration?.windows || [])
        .some(([from, to]) => row.date >= from && row.date <= to));
    }
    const dates = list.filter((row) => (
      userValue(row, "af_complete_registration") !== null
    )).map((row) => row.date).sort();
    if (!dates.length) return [];
    const from = dates[0];
    const to = dates[dates.length - 1];
    return list.filter((row) => row.date >= from && row.date <= to);
  }

  function productCoverage() {
    const dates = productInventoryRows.map((row) => row.date).sort();
    return dates.length ? { from: dates[0], to: dates[dates.length - 1] } : null;
  }

  function productCoveredRows(list) {
    const coverage = productCoverage();
    return coverage
      ? list.filter((row) => row.date >= coverage.from && row.date <= coverage.to)
      : [];
  }

  function ratioMap(numerator, denominator, periods, multiplier = 1) {
    const map = Object.create(null);
    periods.forEach((period) => {
      const top = numerator[period.key];
      const bottom = denominator[period.key];
      map[period.key] = top === null || top === undefined || !bottom
        ? null
        : (top / bottom) * multiplier;
    });
    return map;
  }

  function measuredSeries(series, periods) {
    return series.filter((item) => periods.some((period) => {
      const value = item.byPeriod[period.key];
      return value !== null && value !== undefined;
    }));
  }

  function emptyState(host, message) {
    host.textContent = "";
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = message;
    host.appendChild(empty);
  }

  function drawPanel(id, periods, allSeries, format, kind, options = {}) {
    const host = document.querySelector(`#${id} .plot`);
    const keys = document.querySelector(`#${id} .keys`);
    const series = measuredSeries(allSeries, periods);
    const visible = series.filter((item) => !state.hidden.has(item.key));
    legend(keys, series);
    if (!periods.length || !visible.length) {
      emptyState(host, "Nothing to plot in this slice.");
      return;
    }
    const draw = { stacked: stackedBars, grouped: groupedBars, line: lines }[kind];
    draw(host, periods, visible, format, options);
  }

  function drawComboPanel(
    id,
    periods,
    allBars,
    allLine,
    barFormat,
    lineFormat,
    options = {},
  ) {
    const host = document.querySelector(`#${id} .plot`);
    const keys = document.querySelector(`#${id} .keys`);
    const bars = measuredSeries(allBars, periods);
    const line = measuredSeries([allLine], periods)[0] || null;
    const legendSeries = [...bars, ...(line ? [line] : [])];
    legend(keys, legendSeries);
    const visibleBars = bars.filter((item) => !state.hidden.has(item.key));
    const visibleLine = line && !state.hidden.has(line.key) ? line : null;
    if (!periods.length || (!visibleBars.length && !visibleLine)) {
      emptyState(host, "Nothing to plot in this slice.");
      return;
    }
    const tooltipSeries = [...visibleBars, ...(visibleLine ? [visibleLine] : [])];
    comboChart(host, periods, visibleBars, visibleLine, barFormat, lineFormat, {
      ...options,
      tooltipSeries,
    });
  }

  const FORMAT_EUR = {
    axis: (value) => "€" + (Math.abs(value) >= 100
      ? Math.round(value)
      : value.toFixed(Math.abs(value) < 10 ? 1 : 0)),
    value: eur,
  };
  const FORMAT_INT = { axis: (value) => String(Math.round(value)), value: int };
  const FORMAT_DECIMAL = { axis: (value) => decimal(value, 1), value: (value) => decimal(value, 1) };
  const FORMAT_PCT = {
    axis: (value) => `${Math.round(value)}%`,
    value: pct,
  };
  const FORMAT_ROI_UNIT = {
    axis: (value) => decimal(value, 1),
    value: (value) => decimal(value, 2),
  };

  function kpiValues(list) {
    const paid = list.filter((row) => row.is_paid);
    const registrationPaid = registrationCoveredRows(paid);
    const spend = sumMeasured(paid.map((row) => row.spend_eur));
    const installs = sumMeasured(paid.map((row) => row.installs));
    const credits = sumMeasured(list.map((row) => userValue(row, "credit_used")));
    const registrations = sumMeasured(list.map((row) => userValue(row, "af_complete_registration")));
    const paidRegistrations = sumMeasured(
      registrationPaid.map((row) => userValue(row, "af_complete_registration")),
    );
    const registrationSpend = sumMeasured(registrationPaid.map((row) => row.spend_eur));
    return {
      spend, installs, credits, registrations,
      cpi: installs !== null && installs >= 3 ? div(spend, installs) : null,
      costPerRegistration: div(registrationSpend, paidRegistrations),
    };
  }

  // better: +1 = higher is good, -1 = lower is good, 0 = neutral (spend).
  function deltaText(current, previous, better, prev) {
    if (!prev) return { text: "no previous period to compare", tone: "flat" };
    if (current === null || previous === null || previous === 0) {
      return { text: `— vs previous ${prev.length}d`, tone: "flat" };
    }
    const change = (current - previous) / Math.abs(previous);
    const arrow = change > 0.005 ? "▲" : change < -0.005 ? "▼" : "■";
    const sign = change > 0 ? "+" : "";
    const tone = better === 0 || arrow === "■" ? "flat"
      : (change > 0) === (better > 0) ? "good" : "bad";
    return { text: `${arrow} ${sign}${Math.round(change * 100)}% vs previous ${prev.length}d`, tone };
  }

  function kpis(list) {
    const now = kpiValues(list);
    const prev = previousBounds();
    const before = prev ? kpiValues(filtered(prev)) : {};
    const tile = (label, key, format, note, better) => ({
      label, value: format(now[key]), note, delta: deltaText(now[key], before[key] ?? null, better, prev),
    });
    const tiles = [
      tile("Paid spend", "spend", eur, "native exports", 0),
      tile("Paid installs", "installs", int, "platform export (native)", 1),
      tile("Paid CPI", "cpi", eur, "active paid-source spend ÷ platform installs", -1),
      tile("Inventory users", "credits", int, "sum of daily unique users, activity date", 1),
      tile("Registrations", "registrations", int, "sum of daily unique users, activity date", 1),
      tile("Cost / registration", "costPerRegistration", eur, "paid spend ÷ paid registrations", -1),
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
      const delta = document.createElement("span");
      delta.className = "delta " + tile.delta.tone;
      delta.textContent = tile.delta.text;
      const note = document.createElement("span");
      note.className = "note";
      note.textContent = tile.note;
      card.append(label, value, delta, note);
      host.appendChild(card);
    });
    const bounds = selectedBounds();
    const purchases = confirmedPurchases.filter((row) => row.date >= bounds.from && row.date <= bounds.to);
    const reconciliation = document.getElementById("purchase-reconciliation");
    reconciliation.hidden = !purchases.length;
    if (purchases.length) {
      const total = sumMeasured(purchases.map((row) => row.revenue_eur));
      reconciliation.textContent = `Confirmed app-wide purchases: ${purchases.length} · ${eur(total)} gross (user-confirmed). Source/platform unassigned; date filter only. Separate from AppsFlyer revenue above and from attribution ROI.`;
    }
  }

  function roiByPeriod(paidRows, revenueRows, periods) {
    const spendDaily = dailyValues(paidRows, (row) => num(row.spend_eur));
    const revenueDaily = dailyValues(revenueRows, (row) => num(row.revenue_eur));
    const roi = Object.create(null);
    const coverageLabel = Object.create(null);
    periods.forEach((period) => {
      const spendDates = Object.keys(spendDaily).filter((date) => (
        date >= period.start && date <= period.end && spendDaily[date] !== null
      ));
      const coveredDates = spendDates.filter((date) => revenueDaily[date] !== undefined);
      const spend = sumMeasured(coveredDates.map((date) => spendDaily[date]));
      const revenue = sumMeasured(coveredDates.map((date) => revenueDaily[date]));
      roi[period.key] = spend ? (revenue - spend) / spend : null;
      coverageLabel[period.key] = coveredDates.length < spendDates.length
        ? `ROI · partial revenue coverage ${coveredDates.length}/${spendDates.length}d`
        : "ROI";
    });
    return { roi, coverageLabel };
  }

  function moneyPanel(periods, paidRows, organicRows) {
    const spend = byPeriodFor(paidRows, periods, (row) => num(row.spend_eur));
    const paidRevenue = byPeriodFor(paidRows, periods, (row) => num(row.revenue_eur));
    const organicRevenue = byPeriodFor(organicRows, periods, (row) => num(row.revenue_eur));
    const roiData = roiByPeriod(paidRows, [...paidRows, ...organicRows], periods);
    const bars = [
      {
        key: "money:spend", label: "paid spend", color: "var(--metric-spend)",
        byPeriod: spend, format: FORMAT_EUR,
      },
      {
        key: "money:revenue", label: "paid revenue", color: "var(--metric-revenue)",
        byPeriod: paidRevenue, format: FORMAT_EUR,
      },
      {
        key: "money:organic-revenue", label: "organic revenue", color: "var(--source-organic)",
        byPeriod: organicRevenue, format: FORMAT_EUR,
      },
    ];
    const roiLine = {
      key: "money:roi",
      label: "ROI",
      color: "var(--mixed)",
      byPeriod: roiData.roi,
      format: FORMAT_ROI_UNIT,
      tooltipLabel: (key) => roiData.coverageLabel[key],
      width: 2.5,
    };
    drawComboPanel(
      "chart-money",
      periods,
      bars,
      roiLine,
      FORMAT_EUR,
      FORMAT_ROI_UNIT,
      { signedLine: true },
    );
  }

  function sourceSummary(
    list,
    label,
    signedInventories = null,
    firstTimeSignedUsers = null,
    productCostSpend = null,
  ) {
    const paid = list.filter((row) => row.is_paid);
    const registrationPaid = registrationCoveredRows(paid);
    const spend = sumMeasured(paid.map((row) => row.spend_eur));
    const paidInstalls = sumMeasured(paid.map((row) => row.installs));
    const installs = sumMeasured(list.map((row) => row.installs));
    const registrations = sumMeasured(
      list.map((row) => userValue(row, "af_complete_registration")),
    );
    const paidRegistrations = sumMeasured(
      registrationPaid.map((row) => userValue(row, "af_complete_registration")),
    );
    const registrationSpend = sumMeasured(registrationPaid.map((row) => row.spend_eur));
    const inventory = sumMeasured(list.map((row) => userValue(row, "credit_used")));
    const purchasers = sumMeasured(list.map((row) => userValue(row, "af_purchase")));
    const revenue = sumMeasured(list.map((row) => row.revenue_eur));
    return {
      label,
      spend,
      installs,
      registrations,
      inventory,
      purchasers,
      revenue,
      cpi: paidInstalls !== null && paidInstalls >= 3 ? div(spend, paidInstalls) : null,
      costPerRegistration: div(registrationSpend, paidRegistrations),
      costPerSignedInventory: div(productCostSpend, signedInventories),
      costPerFirstTimeSignedUser: div(productCostSpend, firstTimeSignedUsers),
      roi: spend && revenue !== null ? roiByPeriod(
        paid, list.filter((row) => row.is_paid || row.channel_display === "Organic"),
        [{key: "total", start: selectedBounds().from, end: selectedBounds().to}],
      ).roi.total : null,
    };
  }

  function sourceCell(label) {
    const wrapper = document.createElement("span");
    wrapper.className = "source-name";
    const swatch = document.createElement("i");
    swatch.style.background = label === "Total" ? "var(--mixed)" : colorOf(label);
    const text = document.createElement("span");
    text.textContent = label;
    wrapper.append(swatch, text);
    return wrapper;
  }

  function summaryTable(list, productRows, allPaidRows) {
    const host = document.getElementById("summary-table-host");
    host.textContent = "";
    if (!list.length) {
      emptyState(host, "No source is active for this slice.");
      return;
    }
    const columns = [
      { label: "Media source", key: "label" },
      { label: "Spend", key: "spend", format: eur },
      { label: "Installs", key: "installs", format: int },
      { label: "Registrations", key: "registrations", format: int },
      { label: "Inventory users", key: "inventory", format: int },
      { label: "Credit purchasers", key: "purchasers", format: int },
      { label: "Revenue", key: "revenue", format: eur },
      { label: "Paid CPI", key: "cpi", format: eur },
      { label: "Cost / registration", key: "costPerRegistration", format: eur },
      { label: "Cost / signed inventory", key: "costPerSignedInventory", format: eur },
      { label: "Cost / first-time signed user", key: "costPerFirstTimeSignedUser", format: eur },
      { label: "ROI (unit)", key: "roi", format: FORMAT_ROI_UNIT.value, mixed: true },
    ];
    const table = document.createElement("table");
    const head = document.createElement("thead");
    const headRow = document.createElement("tr");
    columns.forEach((column) => {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = column.label;
      headRow.appendChild(cell);
    });
    head.appendChild(headRow);

    const body = document.createElement("tbody");
    channelsIn(list).forEach((channel) => {
      const values = sourceSummary(
        list.filter((row) => row.channel_display === channel),
        channel,
      );
      const line = document.createElement("tr");
      columns.forEach((column) => {
        const cell = document.createElement("td");
        if (column.key === "label") cell.appendChild(sourceCell(values.label));
        else cell.textContent = column.format(values[column.key]);
        if (column.mixed) cell.className = "metric-mixed";
        line.appendChild(cell);
      });
      body.appendChild(line);
    });

    const foot = document.createElement("tfoot");
    const totalLine = document.createElement("tr");
    const signedInventories = sumMeasured(
      productRows.map((row) => num(row.inventories_signed)),
    );
    const firstTimeSignedUsers = sumMeasured(
      productRows.map((row) => num(row.first_time_signed_users)),
    );
    const productCostSpend = sumMeasured(
      productCoveredRows(allPaidRows).map((row) => row.spend_eur),
    );
    const totals = sourceSummary(
      list,
      "Total",
      signedInventories,
      firstTimeSignedUsers,
      productCostSpend,
    );
    columns.forEach((column) => {
      const cell = document.createElement("td");
      if (column.key === "label") cell.appendChild(sourceCell(totals.label));
      else cell.textContent = column.format(totals[column.key]);
      if (column.mixed) cell.className = "metric-mixed";
      totalLine.appendChild(cell);
    });
    foot.appendChild(totalLine);
    table.append(head, body, foot);
    host.appendChild(table);
  }

  // Campaign × activity-day rows from BigQuery AppsFlyer attribution, summed over the
  // selected range clipped to the attribution window. Ratios use only rows whose native
  // spend is measured, so numerator and denominator cover the same days.
  function campaignInventoryView(rows, summary, bounds, platform) {
    const start = summary.attribution_start || null;
    if (summary.status !== "available" || !summary.window) {
      return { status: "not_available", reason: summary.reason || "not_available", start };
    }
    const from = later(bounds.from || summary.window[0], summary.window[0]);
    const to = earlier(bounds.to || summary.window[1], summary.window[1]);
    if (from > to) {
      return { status: "not_available", reason: "range_outside_attribution_window", start };
    }
    const inRange = rows.filter((row) => row.date >= from && row.date <= to);
    const aggregate = (list) => {
      const groups = new Map();
      list.forEach((row) => {
        const id = row.kind + "|" + row.campaign_key;
        if (!groups.has(id)) groups.set(id, []);
        groups.get(id).push(row);
      });
      return [...groups.values()].map((group) => {
        const covered = group.filter((row) => num(row.spend_eur) !== null);
        const coveredSpend = sumMeasured(covered.map((row) => row.spend_eur));
        const first = group[0];
        return {
          kind: first.kind,
          key: first.campaign_key,
          name: first.campaign_name,
          channel: first.channel_display,
          platform: first.platform,
          spend: coveredSpend,
          users: sumMeasured(group.map((row) => row.attributed_users)),
          created: sumMeasured(group.map((row) => row.inventories_created)),
          signed: sumMeasured(group.map((row) => row.inventories_signed)),
          costPerCreated: div(coveredSpend, sumMeasured(covered.map((row) => row.inventories_created))),
          costPerSigned: div(coveredSpend, sumMeasured(covered.map((row) => row.inventories_signed))),
          partialSpend: covered.length > 0 && covered.length < group.length,
          flags: [...new Set(group.flatMap((row) => row.flags || []))].sort(),
        };
      });
    };
    const campaigns = aggregate(inRange.filter((row) => row.kind === "campaign"
      && (platform === "all" || row.platform === platform)))
      .sort((a, b) => (b.spend || 0) - (a.spend || 0) || String(a.name).localeCompare(String(b.name)));
    const order = { organic: 0, unattributed: 1, unmatched: 2 };
    const other = aggregate(inRange.filter((row) => row.kind !== "campaign"))
      .sort((a, b) => order[a.kind] - order[b.kind] || String(a.name).localeCompare(String(b.name)));
    const coverageRows = (summary.coverage_rows || []).filter((row) => row.date >= from && row.date <= to);
    const newUsers = sumMeasured(coverageRows.map((row) => row.new_users));
    const withId = sumMeasured(coverageRows.map((row) => row.new_users_with_af_id));
    const share = div(withId === null ? null : withId * 100, newUsers);
    return {
      status: "available",
      start,
      from,
      to,
      clipped: Boolean(bounds.from && bounds.from < from),
      campaigns,
      other,
      coverage: { newUsers, withId, pct: share, warn: share !== null && share < 80 },
    };
  }
  // end campaignInventoryView

  const CAMPAIGN_REASON = {
    users_export_without_appsflyer_columns:
      "Not available: the BigQuery users export in this run has no AppsFlyer columns (af_status, af_campaign…).",
    product_users_or_inventories_not_available:
      "Not available: this run has no BigQuery users or inventory export.",
    no_days_since_attribution_start:
      "Not available: the data in this run ends before campaign attribution starts",
    range_outside_attribution_window:
      "Not available for this range: campaign attribution is measured only from",
  };

  function campaignInventoryTable(view) {
    const host = document.getElementById("campaign-inventory-host");
    host.textContent = "";
    if (view.status !== "available") {
      const message = CAMPAIGN_REASON[view.reason] || "Not available.";
      emptyState(host, view.reason === "range_outside_attribution_window"
        || view.reason === "no_days_since_attribution_start"
        ? `${message} ${view.start}. Earlier days are not available, not zero.` : message);
      return;
    }
    const badge = document.createElement("p");
    badge.className = "coverage-badge" + (view.coverage.warn ? " warn" : "");
    badge.textContent = view.coverage.pct === null
      ? `af_id coverage: no new users between ${view.from} and ${view.to}.`
      : `af_id coverage: ${pct(view.coverage.pct)} of ${int(view.coverage.newUsers)} new users `
        + `(${view.from} → ${view.to}, product-wide)`
        + (view.coverage.warn ? " · below 80%: campaign counts are understated." : ".");
    host.appendChild(badge);
    if (view.clipped) {
      const note = document.createElement("p");
      note.className = "sub";
      note.textContent = `Range clipped to ${view.from} → ${view.to}: days before ${view.start} are not available.`;
      host.appendChild(note);
    }
    const columns = [
      { label: "Campaign", key: "name" },
      { label: "Platform", key: "platform", format: (value) => (value && value !== "unknown" ? value : "—") },
      { label: "Spend", key: "spend", format: eur },
      { label: "Attributed users", key: "users", format: int },
      { label: "Inventory created", key: "created", format: int },
      { label: "Inventory signed", key: "signed", format: int },
      { label: "Cost / created", key: "costPerCreated", format: eur },
      { label: "Cost / signed", key: "costPerSigned", format: eur },
      { label: "Flags", key: "flags", format: (value) => (value.length ? value.join(", ") : "—") },
    ];
    const table = (title, list, emptyMessage) => {
      const wrap = document.createElement("div");
      wrap.className = "table-scroll";
      const heading = document.createElement("h3");
      heading.textContent = title;
      host.appendChild(heading);
      if (!list.length) {
        emptyState(wrap, emptyMessage);
        host.appendChild(wrap);
        return;
      }
      const element = document.createElement("table");
      const head = document.createElement("thead");
      const headRow = document.createElement("tr");
      columns.forEach((column) => {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.textContent = column.label;
        headRow.appendChild(cell);
      });
      head.appendChild(headRow);
      const body = document.createElement("tbody");
      list.forEach((item) => {
        const line = document.createElement("tr");
        columns.forEach((column) => {
          const cell = document.createElement("td");
          if (column.key === "name") {
            const wrapper = document.createElement("span");
            wrapper.className = "source-name";
            const swatch = document.createElement("i");
            swatch.style.background = colorOf(item.channel);
            const text = document.createElement("span");
            text.textContent = item.name || item.key;
            wrapper.append(swatch, text);
            cell.appendChild(wrapper);
          } else {
            cell.textContent = column.format(item[column.key]);
          }
          if (column.key === "spend" && item.partialSpend) cell.textContent += " *";
          line.appendChild(cell);
        });
        body.appendChild(line);
      });
      element.append(head, body);
      wrap.appendChild(element);
      host.appendChild(wrap);
    };
    table("Paid campaigns", view.campaigns,
      "No paid campaign with spend or attributed inventory in this range and platform.");
    table("Without cost · Organic, no AppsFlyer attribution, unmatched campaigns", view.other,
      "No organic, unattributed or unmatched inventory in this range.");
    const foot = document.createElement("p");
    foot.className = "sub";
    foot.textContent = "Cost columns use only days where the campaign's native spend is measured (* = some days without spend). "
      + "Google Android spend is the platform total, valid only while the campaign report shows a single campaign with spend. "
      + "The second table ignores the Platform filter: these rows carry no platform. Activity date, not install cohort.";
    host.appendChild(foot);
  }

  function render() {
    const list = filtered();
    const dateRows = dateFiltered();
    const paidRowsAllSources = dateRows.filter((row) => row.is_paid);
    const productBounds = selectedBounds();
    const visibleProductInventories = productInventoryRows.filter((row) => (
      (!productBounds.from || row.date >= productBounds.from)
      && (!productBounds.to || row.date <= productBounds.to)
    ));
    const periods = periodsIn([...list, ...visibleProductInventories]);
    const channels = channelsIn(list);
    const paidRows = list.filter((row) => row.is_paid);
    const organicRows = list.filter((row) => row.channel_display === "Organic");
    panelTitles();
    kpis(list);

    const installSeries = channels.map((channel) => ({
      key: "inst:" + channel,
      label: channel,
      color: colorOf(channel),
      byPeriod: byPeriodFor(
        list.filter((row) => row.channel_display === channel),
        periods,
        (row) => num(row.installs),
      ),
    }));
    drawPanel("chart-installs", periods, installSeries, FORMAT_INT, "stacked");

    const spendSeries = channels.filter((channel) => channel !== "Organic").map((channel) => ({
      key: "spend:" + channel,
      label: channel,
      color: colorOf(channel),
      byPeriod: byPeriodFor(
        list.filter((row) => row.channel_display === channel),
        periods,
        (row) => num(row.spend_eur),
      ),
    }));
    drawPanel("chart-spend", periods, spendSeries, FORMAT_EUR, "stacked");

    const impressionSeries = channels.filter((channel) => channel !== "Organic").map((channel) => ({
      key: "impressions:" + channel,
      label: channel,
      color: colorOf(channel),
      byPeriod: byPeriodFor(
        list.filter((row) => row.channel_display === channel),
        periods,
        (row) => num(row.impressions),
      ),
    }));
    const bounds = selectedBounds();
    const visibleStoreImpressions = storeImpressionRows.filter((row) => (
      (state.platform === "all" || row.platform === state.platform)
      && (!bounds.from || (row.date >= bounds.from && row.date <= bounds.to))
    ));
    [...new Set(visibleStoreImpressions.map((row) => row.source_display))].forEach((source) => {
      impressionSeries.push({
        key: "impressions:" + source,
        label: source,
        color: colorOf(source),
        byPeriod: byPeriodFor(
          visibleStoreImpressions.filter((row) => row.source_display === source),
          periods,
          (row) => num(row.impressions),
        ),
      });
    });
    drawPanel("chart-impressions", periods, impressionSeries, FORMAT_INT, "line");

    const visiblePlayDevices = playDeviceRows.filter((row) => (
      (state.platform === "all" || row.platform === state.platform)
      && (!bounds.from || (row.date >= bounds.from && row.date <= bounds.to))
    ));
    const deviceSeries = [...new Set(visiblePlayDevices.map((row) => row.traffic_source))].sort().map((source, index) => ({
      key: "play-devices:" + source,
      label: source,
      color: index === 0 ? "var(--store-play)" : "var(--store-app)",
      byPeriod: byPeriodFor(
        visiblePlayDevices.filter((row) => row.traffic_source === source),
        periods, (row) => num(row.device_impressions),
      ),
    }));
    drawPanel("chart-play-devices", periods, deviceSeries, FORMAT_INT, "line");

    moneyPanel(periods, paidRows, organicRows);

    const native = byPeriodFor(paidRows, periods, (row) => num(row.installs_native));
    const attributed = byPeriodFor(paidRows, periods, (row) => num(row.installs_af));
    const nativeDays = new Set(paidRows.filter((row) => num(row.installs_native) !== null)
      .map((row) => `${row.date}|${row.platform}|${row.channel_display}`));
    const comparableAttributed = byPeriodFor(paidRows.filter((row) => nativeDays.has(
      `${row.date}|${row.platform}|${row.channel_display}`,
    )), periods, (row) => num(row.installs_af));
    const coverage = ratioMap(comparableAttributed, native, periods, 100);
    const coverageBars = [
      {
        key: "coverage:native", label: "native paid installs", color: "var(--event-install)",
        byPeriod: native, format: FORMAT_INT,
      },
      {
        key: "coverage:af-count", label: "AppsFlyer attributed installs", color: "var(--event-registration)",
        byPeriod: attributed, format: FORMAT_INT,
      },
    ];
    const coverageLine = {
      key: "coverage:af",
      label: "AppsFlyer coverage",
      tooltipLabel: () => "AppsFlyer coverage · source-days with native measurement",
      color: "var(--mixed)",
      byPeriod: coverage,
      format: FORMAT_PCT,
      width: 2.5,
    };
    drawComboPanel(
      "chart-gap",
      periods,
      coverageBars,
      coverageLine,
      FORMAT_INT,
      FORMAT_PCT,
    );

    const cpiSeries = channels.filter((channel) => channel !== "Organic").map((channel) => {
      const channelRows = list.filter((row) => row.channel_display === channel);
      const spend = byPeriodFor(channelRows, periods, (row) => num(row.spend_eur));
      const installs = byPeriodFor(channelRows, periods, (row) => num(row.installs));
      return {
        key: "cpi:" + channel,
        label: channel,
        color: colorOf(channel),
        byPeriod: ratioMap(spend, installs, periods),
      };
    });
    drawPanel("chart-cpi", periods, cpiSeries, FORMAT_EUR, "line");

    const registrationCostSeries = channels.filter((channel) => paidSources.has(channel)).map((channel) => {
      const channelRows = registrationCoveredRows(
        paidRows.filter((row) => row.channel_display === channel),
      );
      const spend = byPeriodFor(channelRows, periods, (row) => num(row.spend_eur));
      const registrations = byPeriodFor(
        channelRows,
        periods,
        (row) => userValue(row, "af_complete_registration"),
      );
      return {
        key: "registration-cost:" + channel,
        label: channel,
        color: colorOf(channel),
        byPeriod: ratioMap(spend, registrations, periods),
        tooltipLabel: () => `${channel} · cost per registration`,
      };
    });
    drawPanel(
      "chart-registration-cost",
      periods,
      registrationCostSeries,
      FORMAT_EUR,
      "line",
    );

    const funnelStages = [
      { key: "install", label: "AppsFlyer installs", pick: (row) => num(row.installs_af) },
      {
        key: "af_complete_registration",
        label: EVENT_LABEL.af_complete_registration,
        pick: (row) => userValue(row, "af_complete_registration"),
      },
      {
        key: "credit_used",
        label: EVENT_LABEL.credit_used,
        pick: (row) => userValue(row, "credit_used"),
      },
      {
        key: "af_purchase",
        label: EVENT_LABEL.af_purchase,
        pick: (row) => userValue(row, "af_purchase"),
      },
    ];
    const funnelTotals = Object.create(null);
    const eventSeries = funnelStages.map((stage) => {
      const total = sumDailyByPeriod(
        list, periods, stage.pick,
        eventCoverage(list, stage.key === "install" ? "installs_af" : stage.key),
      );
      funnelTotals[stage.key] = total;
      return {
        key: "ev:" + stage.key,
        label: stage.label,
        color: FUNNEL_COLOR[stage.key],
        byPeriod: total.values,
        format: FORMAT_INT,
        tooltipLabel: (key) => state.grain === "day"
          ? stage.label
          : `${stage.label} · sum · ${total.measuredDays[key]}d measured`,
      };
    });
    [
      {
        key: "inventory_created",
        label: "inventories created",
        field: "inventories_created",
      },
      {
        key: "inventory_signed",
        label: "inventories signed",
        field: "inventories_signed",
      },
    ].forEach((stage) => {
      const total = sumDailyByPeriod(
        visibleProductInventories,
        periods,
        (row) => num(row[stage.field]),
      );
      eventSeries.push({
        key: "ev:" + stage.key,
        label: stage.label,
        color: FUNNEL_COLOR[stage.key],
        byPeriod: total.values,
        format: FORMAT_INT,
        tooltipLabel: (key) => state.grain === "day"
          ? stage.label
          : `${stage.label} · sum · ${total.measuredDays[key]}d measured`,
      });
    });
    drawPanel(
      "chart-events",
      periods,
      eventSeries,
      FORMAT_INT,
      "grouped",
    );

    const conversionByPeriod = ratioMap(
      funnelTotals.credit_used.values,
      funnelTotals.install.values,
      periods,
      100,
    );
    const conversionSeries = [{
      key: "funnel:conversion",
      label: "inventory / AppsFlyer installs",
      color: "var(--mixed)",
      byPeriod: conversionByPeriod,
      format: FORMAT_PCT,
      width: 2.6,
    }];
    drawPanel("chart-funnel-drop", periods, conversionSeries, FORMAT_PCT, "line", {
      tooltipSeries: [
        {
          key: "funnel:install",
          label: state.grain === "day" ? "AppsFlyer installs" : "AppsFlyer installs · sum",
          color: FUNNEL_COLOR.install,
          byPeriod: funnelTotals.install.values,
          format: FORMAT_INT,
        },
        {
          key: "funnel:inventory",
          label: state.grain === "day" ? "inventory unique users" : "inventory users · sum",
          color: FUNNEL_COLOR.credit_used,
          byPeriod: funnelTotals.credit_used.values,
          format: FORMAT_INT,
        },
        ...conversionSeries,
      ],
    });

    const signedInventories = byPeriodFor(
      visibleProductInventories,
      periods,
      (row) => num(row.inventories_signed),
    );
    const firstTimeSignedUsers = byPeriodFor(
      visibleProductInventories,
      periods,
      (row) => num(row.first_time_signed_users),
    );

    const estimateWindow = estimatedCreditSummary.window || [];
    const estimateFrom = estimateWindow[0];
    const estimateTo = estimateWindow[1];
    const visibleEstimatedCredits = estimatedCreditRows.filter((row) => (
      (!productBounds.from || row.date >= productBounds.from)
      && (!productBounds.to || row.date <= productBounds.to)
      && (state.platform === "all" || row.platform === state.platform)
      && state.sources.has(row.channel_display)
      && paidSources.has(row.channel_display)
    ));
    const estimatedCoveredSpendRows = paidRows.filter((row) => (
      estimateFrom && estimateTo && row.date >= estimateFrom && row.date <= estimateTo
    ));
    const estimatedSpend = byPeriodFor(
      estimatedCoveredSpendRows, periods, (row) => num(row.spend_eur),
    );
    const allocationInstalls = byPeriodFor(
      visibleEstimatedCredits, periods, (row) => num(row.allocation_installs),
    );
    const estimatedCredits = byPeriodFor(
      visibleEstimatedCredits, periods, (row) => num(row.credit_used_estimated),
    );
    const costPerEstimatedCredit = ratioMap(estimatedSpend, estimatedCredits, periods);
    const estimatedCostSeries = [{
      key: "estimated-credit:cost",
      label: "cost per modeled credit used",
      color: "var(--mixed)",
      byPeriod: costPerEstimatedCredit,
      format: FORMAT_EUR,
    }];
    drawPanel("chart-estimated-credit", periods, estimatedCostSeries, FORMAT_EUR, "line", {
      tooltipSeries: [
        {
          key: "estimated-credit:spend", label: "active paid cost", color: "var(--metric-spend)",
          byPeriod: estimatedSpend, format: FORMAT_EUR,
        },
        {
          key: "estimated-credit:installs", label: "install weight · authoritative",
          color: "var(--event-install)", byPeriod: allocationInstalls, format: FORMAT_DECIMAL,
        },
        {
          key: "estimated-credit:total", label: "credit used · modeled from install share",
          color: "var(--product-signed)", byPeriod: estimatedCredits, format: FORMAT_DECIMAL,
        },
        ...estimatedCostSeries,
      ],
    });

    const productSpend = byPeriodFor(
      productCoveredRows(paidRowsAllSources),
      periods,
      (row) => num(row.spend_eur),
    );
    const costPerSignedInventory = ratioMap(productSpend, signedInventories, periods);
    const costPerFirstTimeSignedUser = ratioMap(productSpend, firstTimeSignedUsers, periods);
    const inventorySeries = [
      {
        key: "inventory:cost-unit",
        label: "cost per signed inventory",
        color: "var(--mixed)",
        byPeriod: costPerSignedInventory,
        format: FORMAT_EUR,
      },
      {
        key: "inventory:cost-user",
        label: "cost per first-time signed user",
        color: "var(--event-inventory)",
        byPeriod: costPerFirstTimeSignedUser,
        format: FORMAT_EUR,
      },
    ];
    const inventoryTooltip = [
      {
        key: "inventory:spend", label: "paid cost inside BigQuery coverage", color: "var(--metric-spend)",
        byPeriod: productSpend, format: FORMAT_EUR,
      },
      {
        key: "inventory:units", label: "signed inventories", color: "var(--mixed)",
        byPeriod: signedInventories, format: FORMAT_INT,
      },
      {
        key: "inventory:users", label: "first-time signed users", color: "var(--event-inventory)",
        byPeriod: firstTimeSignedUsers, format: FORMAT_INT,
      },
      ...inventorySeries,
    ];
    drawPanel("chart-credit", periods, inventorySeries, FORMAT_EUR, "line", {
      tooltipSeries: inventoryTooltip,
    });

    campaignInventoryTable(campaignInventoryView(
      campaignInventoryRows, campaignInventorySummary, selectedBounds(), state.platform,
    ));
    summaryTable(list, visibleProductInventories, paidRowsAllSources);
  }

  /* ------------------------------------------------------------------ controls */

  const fromInput = document.getElementById("date-from");
  const toInput = document.getElementById("date-to");
  const dateError = document.getElementById("date-error");
  [fromInput, toInput].forEach((input) => {
    input.min = dataMin;
    input.max = dataMax;
  });

  function clearDateError() {
    dateError.textContent = "";
    fromInput.removeAttribute("aria-invalid");
    toInput.removeAttribute("aria-invalid");
  }

  function updateCustomRange() {
    clearDateError();
    if (!fromInput.value || !toInput.value) return;
    if (fromInput.value > toInput.value) {
      dateError.textContent = "From must be before To.";
      fromInput.setAttribute("aria-invalid", "true");
      toInput.setAttribute("aria-invalid", "true");
      return;
    }
    state.from = fromInput.value;
    state.to = toInput.value;
    state.days = null;
    document.querySelectorAll("[data-range]").forEach((button) => button.classList.remove("on"));
    render();
  }

  fromInput.addEventListener("change", updateCustomRange);
  toInput.addEventListener("change", updateCustomRange);

  document.querySelectorAll("[data-range]").forEach((button) => {
    button.addEventListener("click", () => {
      state.days = Number(button.dataset.range);
      state.from = null;
      state.to = null;
      fromInput.value = "";
      toInput.value = "";
      clearDateError();
      document.querySelectorAll("[data-range]").forEach((other) => (
        other.classList.toggle("on", other === button)
      ));
      render();
    });
  });

  document.querySelectorAll("[data-grain]").forEach((button) => {
    button.addEventListener("click", () => {
      state.grain = button.dataset.grain;
      document.querySelectorAll("[data-grain]").forEach((other) => (
        other.classList.toggle("on", other === button)
      ));
      render();
    });
  });

  document.querySelectorAll("[data-platform]").forEach((button) => {
    button.addEventListener("click", () => {
      state.platform = button.dataset.platform;
      document.querySelectorAll("[data-platform]").forEach((other) => (
        other.classList.toggle("on", other === button)
      ));
      render();
    });
  });

  const sourceFilters = document.getElementById("source-filters");
  availableSources.forEach((source) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "source-toggle on";
    button.dataset.source = source;
    button.setAttribute("aria-pressed", "true");
    button.title = "From All, click to isolate; then click sources to add or remove them";
    const swatch = document.createElement("i");
    swatch.style.background = colorOf(source);
    const label = document.createElement("span");
    label.textContent = source;
    button.append(swatch, label);
    button.addEventListener("click", () => {
      const allActive = state.sources.size === availableSources.length;
      const active = state.sources.has(source);
      if (allActive) {
        state.sources.clear();
        state.sources.add(source);
      } else if (active && state.sources.size === 1) {
        availableSources.forEach((item) => state.sources.add(item));
      } else if (active) {
        state.sources.delete(source);
      } else {
        state.sources.add(source);
      }
      sourceFilters.querySelectorAll("[data-source]").forEach((item) => {
        const active = state.sources.has(item.dataset.source);
        item.classList.toggle("on", active);
        item.setAttribute("aria-pressed", String(active));
      });
      render();
    });
    sourceFilters.appendChild(button);
  });

  let resizeTimer = null;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(render, 120);
  });

  render();
})();
