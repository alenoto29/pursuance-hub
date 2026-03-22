(function () {
  "use strict";

  var root = document.querySelector(".hef-shell");
  if (!root) {
    return;
  }

  var state = {
    step1: { fullName: "", email: "", monthlyBill: 0, meterPower: 0, city: "" },
    step2: { people: 0, usage: "", devices: [] },
    estimatedKwhYear: 0,
    estimatedKwhMonth: 0,
    offers: [],
  };

  var usageWeights = { base: 850, smart: 1300, full: 2000 };
  var deviceWeights = {
    clima: 400,
    asciugatrice: 280,
    induzione: 340,
    pompa: 550,
    pc: 180,
    ev: 1400,
  };

  var form1 = document.getElementById("hef-form-1");
  var form2 = document.getElementById("hef-form-2");
  var cityInput = document.getElementById("hef-city-input");
  var cityButtons = [].slice.call(document.querySelectorAll(".hef-city"));
  var cards = [].slice.call(document.querySelectorAll(".hef-card"));
  var steps = [].slice.call(document.querySelectorAll(".hef-step"));

  var error1 = document.getElementById("hef-error-1");
  var error2 = document.getElementById("hef-error-2");
  var estimateBox = document.getElementById("hef-estimate");
  var summaryEl = document.getElementById("hef-summary");
  var offersEl = document.getElementById("hef-offers");

  var back1 = document.getElementById("hef-back-1");
  var back2 = document.getElementById("hef-back-2");
  var restart = document.getElementById("hef-restart");

  var chatMessages = document.getElementById("hef-chat-messages");
  var chatForm = document.getElementById("hef-chat-form");
  var chatInput = document.getElementById("hef-chat-input");

  function toStep(stepNumber) {
    cards.forEach(function (card) {
      var active = Number(card.getAttribute("data-step")) === stepNumber;
      card.classList.toggle("active", active);
    });

    steps.forEach(function (chip) {
      var chipStep = Number(chip.getAttribute("data-step-target"));
      chip.classList.toggle("active", chipStep === stepNumber);
      if (chipStep <= stepNumber) {
        chip.removeAttribute("disabled");
      } else {
        chip.setAttribute("disabled", "disabled");
      }
    });
  }

  function parseForm1() {
    var data = new FormData(form1);
    return {
      fullName: String(data.get("fullName") || "").trim(),
      email: String(data.get("email") || "").trim(),
      monthlyBill: Number(data.get("monthlyBill")),
      meterPower: Number(data.get("meterPower")),
      city: String(data.get("city") || "").trim(),
    };
  }

  function parseForm2() {
    var data = new FormData(form2);
    return {
      people: Number(data.get("people")),
      usage: String(data.get("usage") || ""),
      devices: data.getAll("devices"),
    };
  }

  function validateForm1(data) {
    if (!data.fullName || !data.email || !data.monthlyBill || !data.meterPower) {
      return "Compila tutti i campi del primo form.";
    }
    if (!data.city) {
      return "Seleziona una citta per continuare.";
    }
    if (!/^\S+@\S+\.\S+$/.test(data.email)) {
      return "Inserisci una email valida.";
    }
    return "";
  }

  function validateForm2(data) {
    if (!data.people || !data.usage) {
      return "Completa le scelte principali per stimare i consumi.";
    }
    return "";
  }

  function estimateYear(step2Data) {
    var baseByPeople = 500 + step2Data.people * 380;
    var usageExtra = usageWeights[step2Data.usage] || 0;
    var devicesExtra = step2Data.devices.reduce(function (sum, key) {
      return sum + (deviceWeights[key] || 0);
    }, 0);

    return Math.round(baseByPeople + usageExtra + devicesExtra);
  }

  function buildOffers(kwhYear) {
    var monthlyKwh = Math.max(80, Math.round(kwhYear / 12));
    var templates = [
      {
        name: "Luce Sprint Flex",
        tag: "Prezzo variabile",
        rate: 0.142,
        fixed: 8.9,
        perks: "Sconto digitale e monitoraggio in app",
      },
      {
        name: "Luce Sicura 12",
        tag: "Prezzo bloccato 12 mesi",
        rate: 0.158,
        fixed: 6.5,
        perks: "Prezzo protetto e assistenza prioritaria",
      },
      {
        name: "Green Casa Plus",
        tag: "Energia 100% verde",
        rate: 0.149,
        fixed: 7.8,
        perks: "Report consumi e compensazione CO2",
      },
    ];

    return templates
      .map(function (offer) {
        var monthlyCost = Number((monthlyKwh * offer.rate + offer.fixed).toFixed(2));
        return {
          name: offer.name,
          tag: offer.tag,
          perks: offer.perks,
          monthlyCost: monthlyCost,
          yearlyCost: Number((monthlyCost * 12).toFixed(2)),
        };
      })
      .sort(function (a, b) {
        return a.monthlyCost - b.monthlyCost;
      })
      .map(function (offer, idx) {
        offer.best = idx === 0;
        return offer;
      });
  }

  function formatCurrency(amount) {
    return amount.toLocaleString("it-IT", { style: "currency", currency: "EUR" });
  }

  function renderOffers() {
    summaryEl.textContent =
      state.step1.fullName +
      ", per " +
      state.step1.city +
      " stimiamo " +
      state.estimatedKwhMonth +
      " kWh/mese (" +
      state.estimatedKwhYear +
      " kWh/anno).";

    offersEl.innerHTML = "";

    state.offers.forEach(function (offer) {
      var card = document.createElement("article");
      card.className = "hef-offer" + (offer.best ? " best" : "");
      card.innerHTML =
        '<span class="hef-offer-tag">' +
        offer.tag +
        "</span>" +
        "<h3>" +
        offer.name +
        "</h3>" +
        '<p class="hef-price">' +
        formatCurrency(offer.monthlyCost) +
        '/mese</p>' +
        '<p class="hef-note">' +
        offer.perks +
        "</p>" +
        '<p class="hef-note">Costo annuo stimato: ' +
        formatCurrency(offer.yearlyCost) +
        "</p>";
      offersEl.appendChild(card);
    });
  }

  function addMessage(role, text) {
    var message = document.createElement("div");
    message.className = "hef-msg " + role;
    message.textContent = text;
    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function currentChatContext() {
    var best = state.offers[0] || null;
    return {
      city: state.step1.city || "",
      estimatedKwhYear: state.estimatedKwhYear || 0,
      estimatedKwhMonth: state.estimatedKwhMonth || 0,
      bestOfferName: best ? best.name : "",
      bestOfferPrice: best ? formatCurrency(best.monthlyCost) : "",
    };
  }

  function fallbackReply(text) {
    var normalized = text.toLowerCase();
    if (normalized.indexOf("consumo") !== -1 || normalized.indexOf("kwh") !== -1) {
      if (state.estimatedKwhYear) {
        return (
          "Stima attuale: " +
          state.estimatedKwhMonth +
          " kWh/mese (" +
          state.estimatedKwhYear +
          " kWh/anno)."
        );
      }
      return "Completa il secondo step e ti mostro la stima dei kWh.";
    }
    if (normalized.indexOf("offerta") !== -1 || normalized.indexOf("prezzo") !== -1) {
      if (!state.offers.length) {
        return "Vai allo step 3: ti mostro le 3 offerte fittizie ordinate per costo.";
      }
      return "La piu conveniente al momento e " + state.offers[0].name + ".";
    }
    return "Posso aiutarti su consumi stimati e confronto tra offerte.";
  }

  function sendChat(text) {
    var cfg = window.HighEnergyFunnelConfig || {};
    if (!cfg.chatEndpoint) {
      return Promise.resolve(fallbackReply(text));
    }

    return fetch(cfg.chatEndpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-WP-Nonce": cfg.restNonce || "",
      },
      body: JSON.stringify({
        message: text,
        context: currentChatContext(),
      }),
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("HTTP " + response.status);
        }
        return response.json();
      })
      .then(function (json) {
        if (json && json.reply) {
          return String(json.reply);
        }
        return fallbackReply(text);
      })
      .catch(function () {
        return fallbackReply(text);
      });
  }

  cityButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      cityButtons.forEach(function (b) {
        b.classList.remove("selected");
      });
      btn.classList.add("selected");
      cityInput.value = btn.getAttribute("data-city");
    });
  });

  steps.forEach(function (chip) {
    chip.addEventListener("click", function () {
      if (chip.hasAttribute("disabled")) {
        return;
      }
      toStep(Number(chip.getAttribute("data-step-target")));
    });
  });

  form1.addEventListener("submit", function (event) {
    event.preventDefault();
    var data = parseForm1();
    var err = validateForm1(data);

    if (err) {
      error1.textContent = err;
      return;
    }

    error1.textContent = "";
    state.step1 = data;
    toStep(2);
    addMessage("bot", "Perfetto, passiamo alla stima consumi per " + data.city + ".");
  });

  form2.addEventListener("submit", function (event) {
    event.preventDefault();
    var data = parseForm2();
    var err = validateForm2(data);

    if (err) {
      error2.textContent = err;
      return;
    }

    error2.textContent = "";
    state.step2 = data;
    state.estimatedKwhYear = estimateYear(data);
    state.estimatedKwhMonth = Math.round(state.estimatedKwhYear / 12);
    state.offers = buildOffers(state.estimatedKwhYear);

    estimateBox.textContent =
      "Stima aggiornata: " +
      state.estimatedKwhMonth +
      " kWh/mese (" +
      state.estimatedKwhYear +
      " kWh/anno).";

    renderOffers();
    toStep(3);
    addMessage("bot", "Ho preparato le 3 offerte ordinate dalla piu conveniente.");
  });

  if (back1) {
    back1.addEventListener("click", function () {
      toStep(1);
    });
  }

  if (back2) {
    back2.addEventListener("click", function () {
      toStep(2);
    });
  }

  if (restart) {
    restart.addEventListener("click", function () {
      form1.reset();
      form2.reset();
      cityButtons.forEach(function (b) {
        b.classList.remove("selected");
      });
      cityInput.value = "";

      state.step1 = { fullName: "", email: "", monthlyBill: 0, meterPower: 0, city: "" };
      state.step2 = { people: 0, usage: "", devices: [] };
      state.estimatedKwhYear = 0;
      state.estimatedKwhMonth = 0;
      state.offers = [];

      offersEl.innerHTML = "";
      summaryEl.textContent = "";
      estimateBox.textContent = "Completa le scelte e clicca Avanti.";
      error1.textContent = "";
      error2.textContent = "";

      toStep(1);
      addMessage("bot", "Nuova simulazione avviata. Compila il primo step.");
    });
  }

  chatForm.addEventListener("submit", function (event) {
    event.preventDefault();
    var text = chatInput.value.trim();
    if (!text) {
      return;
    }

    addMessage("user", text);
    chatInput.value = "";

    sendChat(text).then(function (reply) {
      addMessage("bot", reply);
    });
  });

  var hasApi = Boolean(window.HighEnergyFunnelConfig && window.HighEnergyFunnelConfig.chatEnabled);
  if (hasApi) {
    addMessage("bot", "Ciao, sono il tuo assistente energia. Scrivimi pure una domanda.");
  } else {
    addMessage("bot", "Ciao, chatbot attivo in modalita demo. Inserisci API OpenAI per risposte avanzate.");
  }

  toStep(1);
})();
