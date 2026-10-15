"""Aggregate-only BQ cohorts and activity funnel, generated for one analyzed run.

Integration: build_reports(data, config) returns filename -> HTML and writes nothing.
The caller handles the legacy static fallback when product_users is not supplied.
Inventory/user identifiers stay in local working memory, never in the HTML payload.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import paid_daily as pd


# Trusted exclusions named by Alessandro in the historical funnel computation.
# These values are input filters only; neither addresses nor IDs are rendered.
# Emails are stored as SHA-256 of the exact address so no PII lives in the repo.
TEST_EMAIL_SHA256 = frozenset({"2b5c3a216dea5f6c86cf49d23c936f37d51bbfeb6576838232216831d170bef6"})
TEST_IDS = frozenset({"mock-user-1"})
EXCLUSION_LABELS = {
    "registration_after_cutoff": "Registrazione dopo cutoff",
    "deleted_by_cutoff": "Account cancellato entro cutoff",
    "internal": "Account interni (dominio esatto)",
    "unlimited": "Crediti unlimited",
    "test_domain": "Dominio test storico",
    "test_account": "Account test nominativo storico",
    "mock_account": "Account mock storico",
    "owner_not_in_users": "Owner assente nello storico utenti",
    "eligible": "Popolazione eleggibile",
}
USER_FIELDS = ("id", "email", "created_at", "updated_at", "deleted_at",
               "unlimited", "role", "processingDate")
INVENTORY_FIELDS = ("id", "owner_id", "status", "deleted", "created_at",
                    "updated_at", "processingDate")
EVENT_FIELDS = ("af_complete_registration_users", "credit_used_users", "af_purchase_users")
FUNNEL_FIELDS = ("installs", "installs_native", "installs_af", *EVENT_FIELDS,
                 "revenue_eur", "purchased_credits")


def _timestamp(value, field):
    """Compare source wall-clock timestamps, matching Daily's no-TZ-conversion rule."""
    if not value or not value.strip():
        return None
    try:
        return datetime.fromisoformat(value.strip().replace(" UTC", "+00:00").replace(
            "Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        # Do not include the offending cell: source values may contain PII.
        raise pd.InputError(f"invalid BQ {field}") from None


def _history(source, fields, label):
    if not source or not source.get("path"):
        raise pd.InputError(f"{label}.path is required for generated cohort reports")
    by_id = defaultdict(list)
    count = 0
    latest_processing = None
    with Path(source["path"]).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        pd.require(dict.fromkeys(reader.fieldnames or []), fields, label)
        for row in reader:
            if not any(row.values()):
                continue
            if None in row or any(row.get(field) is None for field in fields):
                raise pd.InputError(f"malformed {label} CSV row")
            if not row["id"].strip():
                raise pd.InputError(f"{label} contains an empty id")
            parsed = {field: (row[field] or "").strip() for field in fields}
            for field in ("created_at", "updated_at", "processingDate"):
                parsed[field] = _timestamp(parsed[field], field)
            if "deleted_at" in parsed:
                parsed["deleted_at"] = _timestamp(parsed["deleted_at"], "deleted_at")
            if parsed["created_at"] is None or parsed["processingDate"] is None:
                raise pd.InputError(f"{label} requires created_at and processingDate")
            by_id[parsed["id"]].append(parsed)
            latest_processing = max(latest_processing or parsed["processingDate"],
                                    parsed["processingDate"])
            count += 1
    return by_id, {**pd.fingerprint(source["path"]), "snapshot_rows": count, "unique_records": len(by_id),
                   "latest_processing": latest_processing.isoformat() if latest_processing else None}


def _state_key(row):
    # Deterministic tie break, including contradictory equal-timestamp snapshots.
    return (row["updated_at"] or row["created_at"], row["processingDate"],
            tuple(str(row[key]) for key in sorted(row)))


def _user_population(history, cutoff):
    users = {}
    exclusions = Counter()
    provenance = Counter()
    for uid, versions in history.items():
        registered = min(row["created_at"] for row in versions)
        past = [row for row in versions if (row["updated_at"] or row["created_at"]) < cutoff
                and row["created_at"] < cutoff]
        state = max(past or versions, key=_state_key)
        basis = "state_at_cutoff" if past else "latest_metadata_after_cutoff"
        email = state["email"].casefold()
        domain = email.rpartition("@")[2]
        if registered >= cutoff:
            reason = "registration_after_cutoff"
        elif state["deleted_at"] is not None and state["deleted_at"] < cutoff:
            reason = "deleted_by_cutoff"
        elif uid in TEST_IDS:
            reason = "mock_account"
        elif domain == "papernest.com":
            reason = "internal"
        elif state["unlimited"].casefold() == "true":
            reason = "unlimited"
        elif domain.startswith("poddany."):
            reason = "test_domain"
        elif hashlib.sha256(email.encode()).hexdigest() in TEST_EMAIL_SHA256:
            reason = "test_account"
        else:
            reason = "eligible"
        users[uid] = {"registered": registered, "role": state["role"] or "unknown",
                      "reason": reason, "state_basis": basis}
        if registered < cutoff:
            provenance[basis] += 1
            if reason == "eligible":
                provenance[f"eligible_{basis}"] += 1
        if reason != "eligible":
            exclusions[reason] += 1
    return users, dict(exclusions), dict(provenance)


def _inventory_events(history, cutoff):
    """Same first-finalized/first-owner semantics as parse_product_inventories."""
    signatures = []
    first_by_owner = {}
    created = after_cutoff = 0
    for versions in history.values():
        created += min(row["created_at"] for row in versions) < cutoff
        finalized = [row for row in versions if row["status"].casefold() == "finalized"
                     and row["updated_at"] is not None]
        if not finalized:
            continue
        owners = {row["owner_id"] for row in versions if row["owner_id"]}
        if len(owners) != 1:
            raise pd.InputError("product_inventories requires one owner per finalized inventory")
        signed = min(row["updated_at"] for row in finalized)
        if signed >= cutoff:
            after_cutoff += 1
            continue
        owner = next(iter(owners))
        signatures.append(owner)
        first_by_owner[owner] = min(signed, first_by_owner.get(owner, signed))
    return created, signatures, first_by_owner, after_cutoff


def _quantile(values, quantile):
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    low, high = math.floor(position), math.ceil(position)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def _cohort_stats(members):
    delays = [member["delay"] for member in members if member["delay"] is not None]
    result = {"registrations": len(members), "signers": len(delays),
              "observed_rate": len(delays) / len(members) if members else None,
              "censored_non_signers": len(members) - len(delays),
              "delay_days_signers": {"mean": sum(delays) / len(delays) if delays else None,
                                     "p50": _quantile(delays, .5),
                                     "p75": _quantile(delays, .75),
                                     "p90": _quantile(delays, .9)}}
    for days in (7, 30):
        mature = [member for member in members if member["age"] >= days]
        converted = sum(member["delay"] is not None and member["delay"] <= days for member in mature)
        result[f"d{days}"] = {"mature_registrations": len(mature), "signers_within_window": converted,
                              "immature_registrations": len(members) - len(mature),
                              "rate": converted / len(mature) if mature else None}
    return result


def _bq_summary(config, cutoff):
    sources = config["sources"]
    user_history, user_source = _history(sources.get("product_users"), USER_FIELDS, "product_users")
    inventory_history, inventory_source = _history(sources.get("product_inventories"),
                                                  INVENTORY_FIELDS, "product_inventories")
    users, exclusions, provenance = _user_population(user_history, cutoff)
    created, signatures, first_by_owner, after_cutoff = _inventory_events(inventory_history, cutoff)
    eligible = {uid: user for uid, user in users.items() if user["reason"] == "eligible"}
    weeks = defaultdict(list)
    roles = defaultdict(list)
    members = []
    negative_lags = 0
    for uid, user in eligible.items():
        signed = first_by_owner.get(uid)
        delay = (signed - user["registered"]).total_seconds() / 86400 if signed else None
        if delay is not None and delay < 0:
            negative_lags += 1
            delay = None
        member = {"delay": delay, "age": (cutoff - user["registered"]).total_seconds() / 86400}
        registered = user["registered"].date()
        week = (registered - timedelta(days=registered.weekday())).isoformat()
        weeks[week].append(member)
        roles[user["role"]].append(member)
        members.append(member)

    def population(owner):
        return users[owner]["reason"] if owner in users else "owner_not_in_users"

    return {
        "sources": {"users": user_source, "inventories": inventory_source},
        "product_wide": {"inventories_created": created, "inventories_signed": len(signatures),
                         "first_time_signed_users": len(first_by_owner),
                         "registered_users_by_cutoff": sum(u["registered"] < cutoff for u in users.values()),
                         "first_signatures_after_cutoff_excluded": after_cutoff},
        "eligible_population": _cohort_stats(members),
        "account_exclusions": exclusions,
        "user_state_provenance": provenance,
        "signed_inventory_reconciliation": dict(Counter(population(owner) for owner in signatures)),
        "signed_owner_reconciliation": dict(Counter(population(owner) for owner in first_by_owner)),
        "negative_lag_owners": negative_lags,
        "registration_window": [min(u["registered"].date().isoformat() for u in eligible.values()),
                                max(u["registered"].date().isoformat() for u in eligible.values())] if eligible else [],
        "weeks": [{"week_start": week, **_cohort_stats(group)} for week, group in sorted(weeks.items())],
        "roles": [{"role": role, **_cohort_stats(group)} for role, group in sorted(roles.items())],
    }


def _days(start, end):
    cursor = datetime.fromisoformat(start).date()
    last = datetime.fromisoformat(end).date()
    while cursor <= last:
        yield cursor.isoformat()
        cursor += timedelta(days=1)


def _date_windows(days):
    """Compress only actually covered days; never bridge a measurement gap."""
    windows = []
    for day in sorted(days):
        if windows and day == (datetime.fromisoformat(windows[-1][1]) + timedelta(days=1)).date().isoformat():
            windows[-1][1] = day
        else:
            windows.append([day, day])
    return windows


def _activity_metrics(rows, requested_days, coverage):
    metrics = {}
    for field in FUNNEL_FIELDS:
        relevant = [row for row in rows if field != "installs_native" or row.get("is_paid")]
        platforms = {row["platform"] for row in relevant}
        expected = {(platform, day) for platform in platforms for day in requested_days}
        metric = ("af_purchase" if field == "purchased_credits" else field.removesuffix("_users"))
        declared, measured_days, bases = set(), set(), set()
        values = []
        unknown_rows = 0
        for platform in sorted(platforms):
            platform_rows = [row for row in relevant if row["platform"] == platform]
            declaration = coverage.get(platform, {}).get(metric)
            value_days = {row["date"] for row in platform_rows if row.get(field) is not None}
            allowed = (set(day for begin, end in declaration.get("windows", [])
                           for day in _days(begin, end)) & requested_days
                       if declaration is not None else value_days)
            declared.update((platform, day) for day in allowed)
            bases.add(declaration.get("basis", "declared") if declaration is not None else "row_values_only")
            measured_days.update((platform, day) for day in value_days)
            for row in platform_rows:
                if row.get(field) is not None:
                    # daily_rows is already analyzed/cut off by the pipeline. Sum that
                    # authoritative payload, rather than silently rewriting its totals.
                    values.append(row[field])
                elif not (field == "installs" and row.get("installs_source") == "native_total_elsewhere"):
                    unknown_rows += 1
        metrics[field] = {
            "value": sum(values) if values else None,
            "windows": _date_windows({day for _, day in declared}),
            "days_in_windows": len({day for _, day in declared}),
            "days_with_values": len({day for _, day in measured_days}),
            "expected_measurement_days": len(expected),
            "measurement_days_in_windows": len(declared),
            "measurement_days_with_values": len(measured_days),
            "unknown_rows": unknown_rows,
            "basis": "; ".join(sorted(bases)) or "row_values_only",
            "status": ("not_available" if not values else "complete" if
                       measured_days == expected == declared and not unknown_rows else "partial"),
        }
    return metrics


def _funnel_summary(data, date_end):
    groups = defaultdict(list)
    for row in data.get("daily_rows", []):
        if row["date"] > date_end or pd.excluded_media_source(row.get("media_source_raw")):
            continue
        # Same shared-site scope as build_dashboard, not a rewritten raw source.
        if str(row.get("channel_display", "")).casefold() == "user_referral":
            continue
        groups[(row["channel_display"], row["platform"])].append(row)
    starts = [row["date"] for group in groups.values() for row in group]
    start = min(starts) if starts else date_end
    requested_days = set(_days(start, date_end))
    coverage = data.get("metric_coverage", {})
    result = []
    for (channel, platform), rows in sorted(groups.items()):
        result.append({"channel": channel, "platform": platform,
                        "is_paid": any(row.get("is_paid") for row in rows),
                        "metrics": _activity_metrics(rows, requested_days, coverage),
                        "install_sources": dict(Counter(row.get("installs_source", "unknown") for row in rows))})
    all_rows = [row for rows in groups.values() for row in rows]
    total_metrics = _activity_metrics(all_rows, requested_days, coverage)
    for field, metric in total_metrics.items():
        # A complete day on another source cannot fill an unmeasured source gap.
        contributors = [source for source in result if field != "installs_native" or source["is_paid"]]
        if metric["status"] == "complete" and any(
                source["metrics"][field]["status"] != "complete" for source in contributors):
            metric["status"] = "partial"
    return {"window": [start, date_end], "calendar_days": len(requested_days), "sources": result,
            "total": {"channel": "Totale globale", "platform": "tutte", "is_paid": True,
                      "metrics": total_metrics}}


def _number(value, decimals=0):
    return "—" if value is None else f"{value:,.{decimals}f}"


def _pct(value):
    return "—" if value is None else f"{value * 100:.1f}%"


def _table(headers, rows, table_id):
    heads = "".join(f'<th scope="col">{html.escape(str(header))}</th>' for header in headers)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row) + "</tr>" for row in rows)
    if not body:
        body = f'<tr><td colspan="{len(headers)}">Nessun dato disponibile</td></tr>'
    return f'<div class="scroll"><table id="{table_id}"><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table></div>'


def _section(number, title, body):
    return f'<section><div class="shead"><span class="num">{number}</span><h2>{title}</h2></div>{body}</section>'


def _kpis(items):
    return '<div class="kpis">' + "".join(
        f'<div class="kpi"><span class="lab">{html.escape(label)}</span>'
        f'<span class="val">{html.escape(value)}</span><span class="sub">{html.escape(note)}</span></div>'
        for label, value, note in items) + "</div>"


def _scope_html(bq):
    product, eligible = bq["product_wide"], bq["eligible_population"]
    body = '<p>Totali product-wide storici e coorte eleggibile sono universi distinti. Le firme di inventory poi cancellate restano nello storico.</p>'
    body += _kpis([
        ("BQ product-wide", _number(product["inventories_signed"]), "Inventory firmate storiche entro cutoff"),
        ("Primi owner product-wide", _number(product["first_time_signed_users"]), "Un owner una sola volta in tutta la storia"),
        ("Registrati product-wide", _number(product["registered_users_by_cutoff"]), "Prima delle esclusioni account"),
        ("Registrati eleggibili", _number(eligible["registrations"]), "Denominatore della coorte BQ"),
    ])
    exclusions = bq["account_exclusions"]
    body += _table(["Riconciliazione utenti", "Account"], [
        ("ID utenti unici nel file", bq["sources"]["users"]["unique_records"]),
        *((EXCLUSION_LABELS[key], exclusions.get(key, 0)) for key in EXCLUSION_LABELS
          if key not in ("owner_not_in_users", "eligible")),
        ("Popolazione eleggibile", eligible["registrations"]),
    ], "account-reconciliation")
    body += '<p class="note">Categorie mutuamente esclusive: ID unici = eleggibili + esclusioni. Il dominio interno è un match esatto, non una ricerca per sottostringa.</p>'
    body += _table(["Popolazione owner", "Inventory firmate", "Primi owner firmatari"], [
        (EXCLUSION_LABELS[key], bq["signed_inventory_reconciliation"].get(key, 0),
         bq["signed_owner_reconciliation"].get(key, 0)) for key in EXCLUSION_LABELS
    ] + [("Totale product-wide", product["inventories_signed"], product["first_time_signed_users"])], "signature-reconciliation")
    body += f'<p class="note">Inventory create storiche: {product["inventories_created"]}. Prime firme inventory successive al cutoff escluse: {product["first_signatures_after_cutoff_excluded"]}. Owner eleggibili con firma precedente alla registrazione: {bq["negative_lag_owners"]}; restano nel denominatore, ma non nei firmatari/tempi di coorte.</p>'
    provenance = bq["user_state_provenance"]
    body += _table(["Provenienza stato utenti registrati entro cutoff", "Account", "Eleggibili"], [
        ("Ultimo updated_at prima del cutoff", provenance.get("state_at_cutoff", 0),
         provenance.get("eligible_state_at_cutoff", 0)),
        ("Solo metadata latest successivi al cutoff", provenance.get("latest_metadata_after_cutoff", 0),
         provenance.get("eligible_latest_metadata_after_cutoff", 0)),
    ], "state-provenance")
    body += '<p class="note">Se esiste uno stato storico, usiamo l’ultimo updated_at prima del cutoff (processingDate rompe i pareggi). Altrimenti conserviamo la registrazione storica e applichiamo le esclusioni ai metadata latest: eleggibilità provvisoria, non stato as-of ricostruito. Una deleted_at successiva al cutoff non esclude l’utente. Ruolo/unlimited/email latest possono non descrivere il passato.</p>'
    return body


def _cohort_html(bq):
    overall = bq["eligible_population"]
    delays = overall["delay_days_signers"]
    body = '<p>Registrazione → prima inventory finalized. Tempi tra i soli firmatari osservati; i non firmatari sono censurati al cutoff, senza proiezione della conversione futura.</p>'
    body += _kpis([
        ("Firmatari osservati", _number(overall["signers"]), f'{_pct(overall["observed_rate"])} degli eleggibili'),
        ("Mediana", _number(delays["p50"], 2) + " gg", "Tra i soli firmatari"),
        ("P75", _number(delays["p75"], 2) + " gg", "Tra i soli firmatari"),
        ("P90", _number(delays["p90"], 2) + " gg", "Tra i soli firmatari"),
    ])
    body += _table(["Finestra", "Registrati maturi", "Firme entro finestra", "Tasso", "Ancora immaturi"], [
        (f"D{days}", overall[f"d{days}"]["mature_registrations"], overall[f"d{days}"]["signers_within_window"],
         _pct(overall[f"d{days}"]["rate"]), overall[f"d{days}"]["immature_registrations"]) for days in (7, 30)
    ], "mature-rates")
    body += '<p class="note">D7/D30: numeratore = prime firme entro 7/30 giorni tra gli utenti maturi; denominatore = soli registrati con almeno 7/30 giorni completi di età al cutoff esclusivo. Le firme precoci degli utenti immaturi non entrano nel numeratore. Tempi in giorni di 24 ore; percentili con interpolazione lineare.</p>'

    def mature_cell(row, days):
        metric = row[f"d{days}"]
        return f'{_pct(metric["rate"])} ({metric["signers_within_window"]}/{metric["mature_registrations"]})'

    body += _table(["Settimana registrazione (lun.)", "Registrati", "Firmatari", "Osservata", "D7 (firme/maturi)",
                    "D30 (firme/maturi)", "Mediana gg", "P90 gg"], [
        (row["week_start"], row["registrations"], row["signers"], _pct(row["observed_rate"]),
         mature_cell(row, 7), mature_cell(row, 30), _number(row["delay_days_signers"]["p50"], 2),
         _number(row["delay_days_signers"]["p90"], 2)) for row in bq["weeks"]
    ], "registration-cohorts")
    body += '<p class="note">Ogni settimana usa le date effettive dei singoli registrati, non l’età del lunedì. Osservata = firmatari / tutti i registrati eleggibili della settimana; le settimane recenti hanno follow-up inferiore. I percentili descrivono soltanto chi ha già firmato.</p>'
    body += _table(["Ruolo Product/BI", "Registrati", "Firmatari", "Osservata"], [
        (row["role"], row["registrations"], row["signers"], _pct(row["observed_rate"])) for row in bq["roles"]
    ], "actual-roles")
    body += '<p class="note">Ruoli letti dal campo Product/BI, mai inferiti; campo vuoto = unknown. Finestra registrazioni eleggibili: ' + (
        " → ".join(bq["registration_window"]) or "nessuna") + '.</p>'
    return body


def _funnel_html(funnel):
    body = '<p>Conteggi dello stesso daily_rows analizzato dalla Daily, per source × piattaforma. Install autorevoli, delivery nativa paid e attribuzione AF sono viste separate e non si sommano.</p>'
    fields = FUNNEL_FIELDS

    def cell(metric, field):
        if metric["value"] is None:
            return "— · non misurato"
        suffix = " · parziale" if metric["status"] == "partial" else ""
        return _number(metric["value"], 2 if field == "revenue_eur" else 0) + suffix

    body += _table(["Source / piattaforma", "Install autorevoli", "Install nativi paid", "Install AF",
                    "Registrazioni (daily-users)", "Credit used (daily-users)", "Acquisti (daily-users)",
                    "Ricavi EUR", "Crediti acquistati noti"], [
        (f'{row["channel"]} / {row["platform"]}', *(cell(row["metrics"][field], field)
           if field != "installs_native" or row["is_paid"] else "— · non paid" for field in fields))
         for row in [*funnel["sources"], funnel["total"]]
    ], "source-funnel")
    body += '<p class="note">La colonna autorevole somma installs così come deciso dalla pipeline, anche nei fallback AF; non ricalcola la delivery e non usa Google Conversions. Registrazioni/credit/acquisti sono somme dei conteggi utenti nelle celle giornaliere AppsFlyer: non utenti unici di periodo né un funnel di coorte deduplicato. Nessuna correzione di maturità su questi contatori di attività.</p>'
    rows = []
    body += '<p class="note">Totale globale = somme note dello stesso daily_rows condiviso dalla dashboard sull’intera finestra pagina, non solo paid e non solo gli ultimi 30 giorni. Un totale parziale non stima la parte mancante. Crediti acquistati: solo quantità ricostruibili dal catalogo; acquisti aggregati o prezzo sconosciuto restano unknown. Ricavi assenti non sono zero e non vengono dedotti dai purchase users.</p>'
    labels = ("Install autorevoli", "Install nativi", "Install AF", "Registrazioni", "Credit used", "Acquisti",
              "Ricavi EUR", "Crediti acquistati")
    for source in [*funnel["sources"], funnel["total"]]:
        for field, label in zip(fields, labels):
            metric = source["metrics"][field]
            windows = "; ".join(f"{start} → {end}" for start, end in metric["windows"]) or "—"
            rows.append((f'{source["channel"]} / {source["platform"]}', label, windows,
                          metric["days_in_windows"], metric["days_with_values"],
                          f'{metric["measurement_days_in_windows"]}/{metric["expected_measurement_days"]}',
                          metric["measurement_days_with_values"], metric["unknown_rows"],
                          metric["basis"], metric["status"]))
    body += _table(["Source / piattaforma", "Metrica", "Finestre conteggio", "Giorni finestra",
                    "Giorni con valori", "Giorni-piattaforma coperti / attesi", "Giorni-piattaforma con valori",
                    "Celle unknown", "Base copertura", "Stato"], rows, "metric-windows")
    body += '<p class="note">Finestra pagina: ' + " → ".join(funnel["window"]) + f' ({funnel["calendar_days"]} giorni). Per gli eventi metric_coverage dichiara le finestre di piattaforma, non una copertura source-specific. Il totale usa giorni-piattaforma: una piattaforma misurata non copre l’altra. I valori sono quelli già analizzati dalla pipeline. None non diventa zero; giorni sparsi senza conteggi pubblicati non aggiungono utenti e non dimostrano completezza della misura users. Senza dichiarazione mostriamo solo i giorni con valori (row_values_only). Parziale indica finestra o conteggi incompleti rispetto all’intervallo pagina.</p>'
    return body


def _page(filename, title, body, payload, config):
    # Extract presentation only; no legacy data, script or snapshot copy enters output.
    template = (Path(__file__).parent / "static" / "funnel-by-source.html").read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", template, re.S).group(1)
    nav = "".join(f'<a href="{url}"' + (' aria-current="page"' if filename == url else '')
                  + f'>{label}</a>' for url, label in (("index.html", "Daily performance"),
                                                      ("cohort.html", "BQ cohort"),
                                                      ("funnel-by-source.html", "Funnel by source")))
    serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False, allow_nan=False).replace(
        "&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    run_date = html.escape(str(payload["run_date"]))
    end = html.escape(config["date_end"])
    confirmed = payload.get("confirmed_purchase_rows", [])
    purchase_note = ""
    if confirmed:
        revenue = sum(row["revenue_eur"] for row in confirmed)
        purchase_note = (
            f'<p class="note">Acquisti app-wide confermati dall’utente: {len(confirmed)} '
            f'per €{revenue:.2f} lordi. Source/piattaforma non assegnate: separati dai '
            'contatori e ricavi attribuiti AppsFlyer, non aggiunti al ROI.</p>'
        )
    caveats = _section("METODO", "Fonti e limiti", f'''
      <p>Data through {end} incluso. Cutoff esclusivo: {payload["cutoff_exclusive"]}.
      Inventory signed = primo updated_at storico con status finalized per inventory;
      first-time signed user = prima firma storica per owner. Cancellazioni successive
      non eliminano gli eventi. updated_at è una proxy del completamento: manca un vero
      finalizedAt/finalized_at. Eventuali signatories.signed_at descrivono firme individuali,
      non il completamento dell’inventory, e non sono usati.</p>
      <p class="note">BQ è product-wide: senza una chiave utente → attribution, i tassi BQ
      veri per source non sono disponibili. Il funnel AF descrive attività, non coorti.
      I timestamp restano nel fuso dichiarato dalla sorgente senza conversioni; il mismatch
      UTC / Europe/Paris limita la comparabilità giornaliera. Gli snapshot possono essere
      processati dopo il cutoff; eventi e età sono tagliati localmente al cutoff del run.
      Account SDK test e user_referral esclusi dalla vista condivisa come nella Daily.
      Gli output contengono solo aggregati, nessun identificativo o dato personale.</p>''')
    source_rows = [(label, details["snapshot_rows"], details["unique_records"], details["latest_processing"] or "—")
                   for label, details in payload["bq"]["sources"].items()]
    caveats += _table(["Fonte BQ", "Righe snapshot", "Record unici", "Processing massimo"], source_rows, "source-provenance")
    return f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><title>EDL · {html.escape(title)}</title>
<style>{style}{pd.REPORT_BRAND_STYLE}</style></head><body><main class="page">
{pd.brand_bar()}
<nav class="page-nav" aria-label="Paid Daily pages">{nav}</nav>
<header><h1>{html.escape(title)}</h1><div class="meta"><span>Last updated {run_date}</span>
<span>Data through {end}</span><span>Aggregate output · same daily run</span></div></header>
{purchase_note}{body}{caveats}</main><script id="report-data" type="application/json">{serialized}</script></body></html>'''


def build_reports(data, config):
    """Return {'cohort.html': str, 'funnel-by-source.html': str}, never write files.

    Requires config.date_end (inclusive), sources.product_users.path and
    sources.product_inventories.path. data is the same stage_analyze result used by
    Daily; metric_coverage[platform][event] uses inclusive [start, end] windows.
    Missing users are a caller-controlled static fallback, not silently accepted here.
    Output HTML carries an aggregate-only report-data JSON for reconciliation.
    """
    if not config.get("date_end"):
        raise pd.InputError("date_end is required for generated cohort reports")
    cutoff = datetime.fromisoformat(config["date_end"]) + timedelta(days=1)
    bq = _bq_summary(config, cutoff)
    payload = {"run_date": data.get("run_date", config.get("run_date")),
                "date_end": config["date_end"], "cutoff_exclusive": cutoff.isoformat(),
                "confirmed_purchase_rows": [row for row in data.get("confirmed_purchase_rows", [])
                                            if row["date"] <= config["date_end"]],
                "bq": bq, "funnel": _funnel_summary(data, config["date_end"])}
    pages = {
        "cohort.html": _page("cohort.html", "Registrazione → prima firma · coorti BQ",
                             _section("01", "Popolazioni e riconciliazione", _scope_html(bq)) +
                             _section("02", "Coorti di registrazione e tempo alla firma", _cohort_html(bq)), payload, config),
        "funnel-by-source.html": _page("funnel-by-source.html", "Funnel attività per source · coorti BQ",
                                       _section("01", "Funnel attività · stesso run Daily", _funnel_html(payload["funnel"])) +
                                       _section("02", "Benchmark BQ product-wide, non attribuito", _cohort_html(bq)) +
                                       _section("03", "Popolazioni e riconciliazione", _scope_html(bq)), payload, config),
    }
    for filename, content in pages.items():
        pd.privacy_scan(content, filename)
    return pages
