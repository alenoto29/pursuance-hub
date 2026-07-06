(() => {
  'use strict';

  const root = document.querySelector('.dt-widget-root');
  const search = root.querySelector('.dt-search');
  const input = root.querySelector('#dt-location');
  const clearButton = root.querySelector('.dt-clear');
  const suggestions = root.querySelector('#dt-suggestions');
  const results = root.querySelector('#dt-results');
  const status = root.querySelector('#dt-status');
  let matches = [];
  let activeIndex = -1;
  let requestId = 0;
  let debounceId = 0;

  const icons = {
    location: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
    electricity: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="m13 2-9 12h8l-1 8 9-12h-8l1-8Z"/></svg>',
    gas: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 22c4 0 7-3 7-7 0-3-1.5-5.5-4.5-8.5 0 2-1 3.5-2.5 4.5.5-4-1.5-7-4-9 0 4-3 6-3 11 0 5 3 9 7 9Z"/><path d="M9.5 18.5c0-2 1-3.5 2.5-5 0 2 2.5 2.5 2.5 5a2.5 2.5 0 0 1-5 0Z"/></svg>',
    phone: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.8 2.1Z"/></svg>',
    external: '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>'
  };

  const escapeHtml = (value) => String(value)
    .replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;').replaceAll("'", '&#039;');
  const formatPhone = (phone) => phone.startsWith('800') && phone.length === 9
    ? `${phone.slice(0, 3)} ${phone.slice(3, 6)} ${phone.slice(6)}`
    : phone.startsWith('803') && phone.length === 6
      ? `${phone.slice(0, 3)} ${phone.slice(3)}` : phone;
  const capSummary = (caps) => !caps.length ? 'CAP non disponibile'
    : caps.length === 1 ? `CAP ${caps[0]}`
      : caps.length <= 3 ? `CAP ${caps.join(', ')}` : `${caps[0]} + altri ${caps.length - 1} CAP`;

  const notifyHeight = () => window.parent.postMessage({ type: 'dt-resize', height: document.documentElement.scrollHeight }, '*');
  const closeSuggestions = () => {
    suggestions.hidden = true;
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
    activeIndex = -1;
  };
  const setLoading = (loading) => search.classList.toggle('dt-ready', !loading);

  const setActive = (index) => {
    const options = suggestions.querySelectorAll('[role=option]');
    if (!options.length) return;
    activeIndex = (index + options.length) % options.length;
    options.forEach((option, optionIndex) => {
      option.classList.toggle('dt-active', optionIndex === activeIndex);
      option.setAttribute('aria-selected', optionIndex === activeIndex ? 'true' : 'false');
    });
    const active = options[activeIndex];
    input.setAttribute('aria-activedescendant', active.id);
    active.scrollIntoView({ block: 'nearest' });
  };

  const renderSuggestions = (items) => {
    matches = items;
    activeIndex = -1;
    if (!matches.length) {
      suggestions.innerHTML = '<li class="dt-unavailable">Nessuna località trovata. Controlla il nome o il CAP.</li>';
      status.textContent = 'Nessuna località trovata';
    } else {
      suggestions.innerHTML = matches.map((place, index) => `
        <li role="option" id="dt-option-${index}" aria-selected="false">
          <button class="dt-suggestion" type="button" tabindex="-1" data-index="${index}">
            <strong>${escapeHtml(place.municipality)} (${escapeHtml(place.province)})</strong>
            <span>${escapeHtml(place.region)}</span>
            <span class="dt-cap">${escapeHtml(capSummary(place.caps))}</span>
          </button>
        </li>`).join('');
      status.textContent = `${matches.length} località disponibili`;
    }
    suggestions.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    notifyHeight();
  };

  const requestSuggestions = () => {
    const query = input.value.trim();
    if (query.length < 2) {
      setLoading(false);
      closeSuggestions();
      return;
    }
    const currentRequest = ++requestId;
    setLoading(true);
    google.script.run
      .withSuccessHandler((items) => {
        if (currentRequest !== requestId) return;
        setLoading(false);
        renderSuggestions(items);
      })
      .withFailureHandler(() => {
        if (currentRequest !== requestId) return;
        setLoading(false);
        suggestions.innerHTML = '<li class="dt-unavailable"><strong>Ricerca non disponibile.</strong><br>Riprova tra qualche secondo.</li>';
        suggestions.hidden = false;
        input.setAttribute('aria-expanded', 'true');
        status.textContent = 'Errore durante la ricerca';
      })
      .searchLocations(query);
  };

  const operatorMarkup = (operator) => {
    const phones = operator.phones.length
      ? operator.phones.map((phone) => `<a class="dt-action" href="tel:${escapeHtml(phone)}">${icons.phone}<span>Chiama ${escapeHtml(formatPhone(phone))}</span></a>`).join('')
      : '<div class="dt-unavailable"><strong>Numero non disponibile</strong><br>Consulta il sito ufficiale.</div>';
    const website = operator.website
      ? `<a class="dt-action dt-secondary" href="${escapeHtml(operator.website)}" target="_blank" rel="noopener noreferrer">${icons.external}<span>Visita il sito ufficiale</span></a>` : '';
    return `<div class="dt-operator"><p class="dt-operator-label">Distributore locale</p><h4>${escapeHtml(operator.name)}</h4>${operator.gasType ? `<p class="dt-gas-type">${escapeHtml(operator.gasType)}</p>` : ''}<div class="dt-actions">${phones}${website}</div></div>`;
  };

  const serviceMarkup = (type, label, operators) => `<section class="dt-service dt-${type}"><div class="dt-service-head"><span class="dt-service-icon">${icons[type]}</span><div><p>Servizio</p><h3>${label}</h3></div></div>${operators.length ? operators.map(operatorMarkup).join('') : '<div class="dt-unavailable"><strong>Nessun dato disponibile</strong><br>Non risulta un distributore attivo.</div>'}</section>`;

  const selectPlace = (place) => {
    input.value = `${place.municipality} (${place.province})`;
    clearButton.hidden = false;
    closeSuggestions();
    results.innerHTML = `<div class="dt-result-heading"><div><p>Distributori trovati per</p><div class="dt-result-location">${icons.location}<h2>${escapeHtml(place.municipality)} (${escapeHtml(place.province)})</h2></div></div><button class="dt-change" type="button">Cambia</button></div><div class="dt-services">${serviceMarkup('electricity', 'Energia elettrica', place.electricity)}${serviceMarkup('gas', 'Gas', place.gas)}</div><p class="dt-emergency"><strong>Attenzione:</strong> chiama il pronto intervento solo per guasti alla rete, contatori danneggiati, cavi pericolosi o sospette fughe di gas. Per bollette e contratti contatta il tuo fornitore.</p>`;
    results.hidden = false;
    results.querySelector('.dt-change').addEventListener('click', reset);
    status.textContent = `Risultati caricati per ${place.municipality}`;
    window.setTimeout(notifyHeight, 50);
  };

  const reset = () => {
    requestId += 1;
    input.value = '';
    clearButton.hidden = true;
    results.hidden = true;
    closeSuggestions();
    input.focus();
    window.setTimeout(notifyHeight, 50);
  };

  input.addEventListener('input', () => {
    clearButton.hidden = !input.value;
    results.hidden = true;
    window.clearTimeout(debounceId);
    debounceId = window.setTimeout(requestSuggestions, 350);
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowDown') { event.preventDefault(); setActive(activeIndex + 1); }
    else if (event.key === 'ArrowUp') { event.preventDefault(); setActive(activeIndex - 1); }
    else if (event.key === 'Enter' && activeIndex >= 0) { event.preventDefault(); selectPlace(matches[activeIndex]); }
    else if (event.key === 'Escape') closeSuggestions();
  });
  suggestions.addEventListener('click', (event) => {
    const button = event.target.closest('[data-index]');
    if (button) selectPlace(matches[Number(button.dataset.index)]);
  });
  clearButton.addEventListener('click', reset);
  document.addEventListener('click', (event) => { if (!search.contains(event.target)) closeSuggestions(); });

  setLoading(false);
  input.disabled = false;
  status.textContent = 'Ricerca pronta';
  window.addEventListener('load', notifyHeight);
  new ResizeObserver(notifyHeight).observe(document.body);
})();
