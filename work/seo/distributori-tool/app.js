(() => {
  "use strict";

  const icons = {
    location: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
    electricity: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="m13 2-9 12h8l-1 8 9-12h-8l1-8Z"/></svg>',
    gas: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 22c4 0 7-3 7-7 0-3-1.5-5.5-4.5-8.5 0 2-1 3.5-2.5 4.5.5-4-1.5-7-4-9 0 4-3 6-3 11 0 5 3 9 7 9Z"/><path d="M9.5 18.5c0-2 1-3.5 2.5-5 0 2 2.5 2.5 2.5 5a2.5 2.5 0 0 1-5 0Z"/></svg>',
    phone: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.8 2.1Z"/></svg>',
    external: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>'
  };

  const root = document.querySelector(".dt-widget-root");
  if (!root) return;

  const search = root.querySelector(".dt-search");
  const input = root.querySelector("#dt-location");
  const clearButton = root.querySelector(".dt-clear");
  const suggestions = root.querySelector("#dt-suggestions");
  const results = root.querySelector("#dt-results");
  const status = root.querySelector("#dt-status");

  let places = [];
  let matches = [];
  let activeIndex = -1;
  let dataReady = false;
  let dataPromise = null;

  const normalize = (value) => value
    .toLocaleLowerCase("it")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

  const escapeHtml = (value) => String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

  const formatPhone = (phone) => {
    if (phone.startsWith("800") && phone.length === 9) {
      return `${phone.slice(0, 3)} ${phone.slice(3, 6)} ${phone.slice(6)}`;
    }
    if (phone.startsWith("803") && phone.length === 6) {
      return `${phone.slice(0, 3)} ${phone.slice(3)}`;
    }
    return phone;
  };

  const capSummary = (caps) => {
    if (!caps.length) return "CAP non disponibile";
    if (caps.length === 1) return `CAP ${caps[0]}`;
    if (caps.length <= 3) return `CAP ${caps.join(", ")}`;
    return `${caps[0]} + altri ${caps.length - 1} CAP`;
  };

  const expandDataset = (data) => {
    if (data.schema !== 2) return data.places;
    const operators = data.operators.map(([name, phones, website, gasType]) => ({
      name,
      phones,
      website,
      ...(gasType ? { gasType } : {})
    }));
    return data.places.map(([municipality, province, region, caps, electricity, gas]) => ({
      municipality,
      province,
      region,
      caps,
      electricity: electricity.map((id) => operators[id]),
      gas: gas.map((id) => operators[id])
    }));
  };

  const closeSuggestions = () => {
    suggestions.hidden = true;
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
    activeIndex = -1;
  };

  const setActive = (index) => {
    const options = suggestions.querySelectorAll("[role=option]");
    if (!options.length) return;
    activeIndex = (index + options.length) % options.length;
    options.forEach((option, optionIndex) => {
      option.classList.toggle("dt-active", optionIndex === activeIndex);
      option.setAttribute("aria-selected", optionIndex === activeIndex ? "true" : "false");
    });
    const activeOption = options[activeIndex];
    input.setAttribute("aria-activedescendant", activeOption.id);
    activeOption.scrollIntoView({ block: "nearest" });
  };

  const scorePlace = (place, query, numeric) => {
    const name = place.searchName;
    if (numeric) {
      if (place.caps.includes(query)) return 0;
      if (place.caps.some((cap) => cap.startsWith(query))) return 1;
      return 99;
    }
    if (name === query) return 0;
    if (name.startsWith(query)) return 1;
    if (name.split(" ").some((word) => word.startsWith(query))) return 2;
    if (name.includes(query)) return 3;
    return 99;
  };

  const findMatches = (rawQuery) => {
    const query = normalize(rawQuery);
    const numeric = /^\d+$/.test(query);
    if ((!numeric && query.length < 2) || (numeric && query.length < 2)) return [];
    return places
      .map((place, index) => ({ place, index, score: scorePlace(place, query, numeric) }))
      .filter((match) => match.score < 99)
      .sort((a, b) => a.score - b.score || a.place.municipality.localeCompare(b.place.municipality, "it"))
      .slice(0, 8);
  };

  const renderSuggestions = () => {
    matches = findMatches(input.value);
    activeIndex = -1;
    if (!matches.length) {
      suggestions.innerHTML = '<li class="dt-unavailable">Nessuna località trovata. Controlla il nome o inserisci almeno due cifre del CAP.</li>';
      suggestions.hidden = false;
      input.setAttribute("aria-expanded", "true");
      status.textContent = "Nessuna località trovata";
      return;
    }
    suggestions.innerHTML = matches.map(({ place }, index) => `
      <li role="option" id="dt-option-${index}" aria-selected="false">
        <button class="dt-suggestion" type="button" tabindex="-1" data-index="${index}">
          <strong>${escapeHtml(place.municipality)} (${escapeHtml(place.province)})</strong>
          <span>${escapeHtml(place.region)}</span>
          <span class="dt-cap">${escapeHtml(capSummary(place.caps))}</span>
        </button>
      </li>
    `).join("");
    suggestions.hidden = false;
    input.setAttribute("aria-expanded", "true");
    status.textContent = `${matches.length} località disponibili`;
  };

  const operatorMarkup = (operator) => {
    const phones = operator.phones.length
      ? operator.phones.map((phone) => `
          <a class="dt-action" href="tel:${escapeHtml(phone)}">
            ${icons.phone}<span>Chiama ${escapeHtml(formatPhone(phone))}</span>
          </a>
        `).join("")
      : '<div class="dt-unavailable"><strong>Numero non disponibile</strong><br>Consulta il sito ufficiale del distributore.</div>';
    const website = operator.website
      ? `<a class="dt-action dt-secondary" href="${escapeHtml(operator.website)}" target="_blank" rel="noopener noreferrer">${icons.external}<span>Visita il sito ufficiale</span></a>`
      : "";
    return `
      <div class="dt-operator">
        <p class="dt-operator-label">Distributore locale</p>
        <h4>${escapeHtml(operator.name)}</h4>
        ${operator.gasType ? `<p class="dt-gas-type">${escapeHtml(operator.gasType)}</p>` : ""}
        <div class="dt-actions">${phones}${website}</div>
      </div>
    `;
  };

  const serviceMarkup = (type, label, operators) => {
    const available = operators.length
      ? operators.map(operatorMarkup).join("")
      : '<div class="dt-unavailable"><strong>Nessun dato disponibile</strong><br>Per questo Comune non risulta un distributore attivo nell’export consultato.</div>';
    return `
      <section class="dt-service dt-${type}">
        <div class="dt-service-head">
          <span class="dt-service-icon">${icons[type]}</span>
          <div><p>Servizio</p><h3>${label}</h3></div>
        </div>
        ${available}
      </section>
    `;
  };

  const selectPlace = (place) => {
    input.value = `${place.municipality} (${place.province})`;
    clearButton.hidden = false;
    closeSuggestions();
    results.innerHTML = `
      <div class="dt-result-heading">
        <div>
          <p>Distributori trovati per</p>
          <div class="dt-result-location">${icons.location}<h2>${escapeHtml(place.municipality)} (${escapeHtml(place.province)})</h2></div>
        </div>
        <button class="dt-change" type="button">Cambia</button>
      </div>
      <div class="dt-services">
        ${serviceMarkup("electricity", "Energia elettrica", place.electricity)}
        ${serviceMarkup("gas", "Gas", place.gas)}
      </div>
      <p class="dt-emergency"><strong>Attenzione:</strong> chiama il pronto intervento solo per guasti alla rete, contatori danneggiati, cavi pericolosi o sospette fughe di gas. Per bollette e contratti contatta il tuo fornitore.</p>
    `;
    results.hidden = false;
    status.textContent = `Risultati caricati per ${place.municipality}`;
    results.querySelector(".dt-change").addEventListener("click", () => {
      input.value = "";
      clearButton.hidden = true;
      results.hidden = true;
      input.focus();
    });
  };

  input.addEventListener("input", () => {
    clearButton.hidden = !input.value;
    results.hidden = true;
    if (!input.value.trim()) {
      closeSuggestions();
      return;
    }
    if (!dataReady) {
      suggestions.innerHTML = '<li class="dt-unavailable">Caricamento dati in corso...</li>';
      suggestions.hidden = false;
      input.setAttribute("aria-expanded", "true");
      return;
    }
    renderSuggestions();
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      if (suggestions.hidden) renderSuggestions();
      setActive(activeIndex + 1);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActive(activeIndex - 1);
    } else if (event.key === "Enter" && activeIndex >= 0) {
      event.preventDefault();
      selectPlace(matches[activeIndex].place);
    } else if (event.key === "Escape") {
      closeSuggestions();
    }
  });

  suggestions.addEventListener("click", (event) => {
    const button = event.target.closest("[data-index]");
    if (button) selectPlace(matches[Number(button.dataset.index)].place);
  });

  clearButton.addEventListener("click", () => {
    input.value = "";
    clearButton.hidden = true;
    results.hidden = true;
    closeSuggestions();
    input.focus();
  });

  document.addEventListener("click", (event) => {
    if (!search.contains(event.target)) closeSuggestions();
  });

  const dataSource = root.dataset.source;
  const loadData = () => {
    try {
      if (window.__DT_DISTRIBUTORI_DATA__) {
        return Promise.resolve(window.__DT_DISTRIBUTORI_DATA__);
      }
      if (!dataSource) {
        return Promise.reject(new Error("Missing data source"));
      }
      if (dataSource.endsWith(".js")) {
        return new Promise((resolve, reject) => {
          const script = document.createElement("script");
          const timeout = window.setTimeout(() => {
            script.remove();
            reject(new Error("Data load timeout"));
          }, 10000);
          script.src = dataSource;
          script.async = true;
          script.onload = () => {
            window.clearTimeout(timeout);
            if (window.__DT_DISTRIBUTORI_DATA__) {
              resolve(window.__DT_DISTRIBUTORI_DATA__);
            } else {
              reject(new Error("Invalid data script"));
            }
          };
          script.onerror = () => {
            window.clearTimeout(timeout);
            reject(new Error("Data script unavailable"));
          };
          document.head.appendChild(script);
        });
      }
      return Promise.race([
        fetch(dataSource).then((response) => {
          if (!response.ok) throw new Error(`HTTP ${response.status}`);
          return response.json();
        }),
        new Promise((_, reject) => window.setTimeout(
          () => reject(new Error("Data load timeout")),
          10000
        ))
      ]);
    } catch (error) {
      return Promise.reject(error);
    }
  };

  const ensureData = () => {
    if (dataReady) return Promise.resolve();
    if (dataPromise) return dataPromise;

    search.classList.remove("dt-ready");
    status.textContent = "Caricamento dati";
    dataPromise = loadData()
      .then((data) => {
        places = expandDataset(data).map((place) => ({
          ...place,
          searchName: normalize(`${place.municipality} ${place.province} ${place.region}`)
        }));
        dataReady = true;
        search.classList.add("dt-ready");
        input.disabled = false;
        status.textContent = "Ricerca pronta";
      })
      .catch(() => {
        search.classList.add("dt-ready");
        input.disabled = true;
        results.hidden = false;
        results.innerHTML = '<div class="dt-error-state" role="alert"><strong>Impossibile caricare i dati.</strong><br>Ricarica la pagina o riprova tra poco.</div>';
        status.textContent = "Errore nel caricamento dei dati";
      });
    return dataPromise;
  };

  input.addEventListener("focus", () => {
    ensureData();
  }, { once: true });

  input.addEventListener("input", () => {
    if (!dataReady) {
      ensureData().then(() => {
        if (input.value.trim()) renderSuggestions();
      });
    }
  });

  search.classList.add("dt-ready");
  input.disabled = false;
})();
