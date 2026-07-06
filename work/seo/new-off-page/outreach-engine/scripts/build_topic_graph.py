"""
Costruisce il topic_graph.json iniziale dal DB giornalisti italiano.

Nodi:
  - topic: argomento (Energy, Gas, Economy, ...)
  - publisher: testata (La Repubblica, Il Sole 24 Ore, ...)
  - lead: giornalista (nome, cognome, email, DR, ...)

Relazioni:
  - covers_topic: lead → topic (peso = quante volte ha scritto/inviato su quel topic)
  - works_at: lead → publisher
  - published_at: publisher → topic (quanti giornalisti di quella testata coprono quel topic)
  - correlated: topic → topic (co-occorrenza: se un lead copre topic A e B, sono correlati)

Output: work/seo/outreach-engine/data/topic_graph.json
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

INPUT_CSV = Path(__file__).parent.parent.parent / "outreach-publishers/input/DB Journalists - 🇮🇹 General DB.csv"
OUTPUT_JSON = Path(__file__).parent.parent / "data/topic_graph.json"


def normalize_topic(raw: str) -> str:
    """Normalizza topic: lowercase, strip, unifica varianti."""
    t = raw.strip().lower()
    # Unifica varianti note
    aliases = {
        "bill": "bollette",
        "bills": "bollette",
        "current events": "attualità",
        "domestic consumption": "consumi domestici",
        "electricity": "energia elettrica",
        "energy": "energia",
        "environment": "ambiente",
        "europe": "europa",
        "fuel": "carburanti",
        "gas": "gas",
        "inflation": "inflazione",
        "politics": "politica",
        "renewable energy": "rinnovabili",
        "risparmio energetico": "risparmio energetico",
        "smart working": "smart working",
        "society": "società",
        "sostenibilità": "sostenibilità",
        "tech": "tecnologia",
        "ai": "ai",
        "arera": "arera",
        "bonus": "bonus",
        "cee": "cee",
        "economy": "economia",
        "pun": "pun",
    }
    return aliases.get(t, t)


def build_graph():
    rows = []
    with open(INPUT_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # ── Strutture dati ──
    topics = {}        # topic_id → {name, leads[], publishers[]}
    publishers = {}    # publisher_id → {name, domain, dr, leads[], topics[]}
    leads = {}         # lead_id → {name, surname, email, ...}

    # Relazioni
    covers_topic = []  # {lead_id, topic_id, weight}
    works_at = []      # {lead_id, publisher_id}

    # Co-occorrenza topic
    topic_cooccurrence = defaultdict(int)  # (topic_a, topic_b) → count

    lead_counter = 0

    for row in rows:
        name = (row.get("Name") or "").strip()
        surname = (row.get("Surname") or "").strip()
        email = (row.get("Email") or "").strip()

        if not name and not email:
            continue

        # ── Lead node ──
        lead_id = f"lead_{lead_counter:03d}"
        lead_counter += 1

        # Parse topics
        raw_topics = (row.get("Topics they talk about") or "").strip()
        lead_topics = []
        if raw_topics:
            for t in raw_topics.split(","):
                nt = normalize_topic(t)
                if nt:
                    lead_topics.append(nt)

        # Parse reports sent (as additional topic signal)
        raw_reports = (row.get("Reports Sent") or "").strip()
        report_topics = []
        if raw_reports:
            for t in raw_reports.split(","):
                nt = normalize_topic(t)
                if nt:
                    report_topics.append(nt)

        # Merge topics (talk about + reports sent)
        all_topics = list(set(lead_topics + report_topics))

        # Parse publisher
        giornale = (row.get("Giornale") or "").strip()
        dominio = (row.get("Dominio") or "").strip()
        dr = (row.get("DR") or "").strip()

        # Email status & history
        email_status = (row.get("Email Status") or "").strip()
        qty_sent = (row.get("Quantity of reports sent") or "0").strip()
        last_contacted = (row.get("Last day contacted") or "").strip()
        linkedin = (row.get("LinkedIn") or "").strip()
        author_page = (row.get("Author page") or "").strip()
        email_type = (row.get("Email Type") or "").strip()
        telephone = (row.get("Telephone") or "").strip()
        region = (row.get("Region") or "").strip()
        note = (row.get("Note Giornalista") or "").strip()

        try:
            dr_int = int(float(dr)) if dr else None
        except (ValueError, TypeError):
            dr_int = None

        try:
            qty_int = int(float(qty_sent)) if qty_sent else 0
        except (ValueError, TypeError):
            qty_int = 0

        # ── Registra lead ──
        leads[lead_id] = {
            "id": lead_id,
            "type": "lead",
            "name": name,
            "surname": surname,
            "full_name": f"{name} {surname}".strip(),
            "email": email,
            "email_type": email_type,
            "email_status": email_status,
            "telephone": telephone,
            "linkedin": linkedin,
            "author_page": author_page,
            "region": region,
            "note": note,
            "reports_sent_count": qty_int,
            "last_contacted": last_contacted,
            "topics": all_topics,
            "publisher_id": None,  # set below
            "enrichment_status": "seed",  # seed | partial | complete
            "enrichment_gaps": [],  # what's missing
        }

        # Track enrichment gaps
        gaps = []
        if not linkedin:
            gaps.append("linkedin")
        if not author_page:
            gaps.append("author_page")
        if not telephone:
            gaps.append("telephone")
        if not region:
            gaps.append("region")
        if not all_topics:
            gaps.append("topics")
        leads[lead_id]["enrichment_gaps"] = gaps
        if len(gaps) <= 1:
            leads[lead_id]["enrichment_status"] = "complete"
        elif len(gaps) <= 3:
            leads[lead_id]["enrichment_status"] = "partial"

        # ── Registra publisher ──
        publisher_id = None
        if giornale:
            # Normalize publisher ID
            publisher_id = "pub_" + giornale.lower().replace(" ", "_").replace("'", "")[:30]
            if publisher_id not in publishers:
                publishers[publisher_id] = {
                    "id": publisher_id,
                    "type": "publisher",
                    "name": giornale,
                    "domain": dominio,
                    "dr": dr_int,
                    "leads": [],
                    "topics": set(),
                }
            publishers[publisher_id]["leads"].append(lead_id)
            for t in all_topics:
                publishers[publisher_id]["topics"].add(t)

            leads[lead_id]["publisher_id"] = publisher_id
            works_at.append({"lead_id": lead_id, "publisher_id": publisher_id})

        # ── Registra topics ──
        for t in all_topics:
            topic_id = "topic_" + t.replace(" ", "_")[:30]
            if topic_id not in topics:
                topics[topic_id] = {
                    "id": topic_id,
                    "type": "topic",
                    "name": t,
                    "leads": [],
                    "publishers": set(),
                }
            topics[topic_id]["leads"].append(lead_id)
            if publisher_id:
                topics[topic_id]["publishers"].add(publisher_id)

            # Weight = reports sent on this topic (min 1 if they cover it)
            weight = max(1, qty_int)
            covers_topic.append({
                "lead_id": lead_id,
                "topic_id": topic_id,
                "weight": weight,
            })

        # ── Co-occorrenza topic ──
        for i, t1 in enumerate(all_topics):
            for t2 in all_topics[i+1:]:
                pair = tuple(sorted([t1, t2]))
                topic_cooccurrence[pair] += 1

    # ── Build correlations ──
    correlations = []
    for (t1, t2), count in topic_cooccurrence.items():
        if count >= 2:  # almeno 2 lead coprono entrambi
            correlations.append({
                "topic_a": "topic_" + t1.replace(" ", "_")[:30],
                "topic_b": "topic_" + t2.replace(" ", "_")[:30],
                "co_occurrence": count,
                "strength": "strong" if count >= 10 else "medium" if count >= 5 else "weak",
            })
    correlations.sort(key=lambda x: -x["co_occurrence"])

    # ── Serialize (convert sets to lists) ──
    for p in publishers.values():
        p["topics"] = sorted(p["topics"])
        p["lead_count"] = len(p["leads"])

    for t in topics.values():
        t["publishers"] = sorted(t["publishers"])
        t["lead_count"] = len(t["leads"])

    # ── Assemble graph ──
    graph = {
        "_meta": {
            "version": "0.1.0",
            "created": "2026-03-30",
            "source": "DB Journalists - IT General DB.csv",
            "description": "Knowledge graph: topic ↔ publisher ↔ lead. Ispirato a MiroFish GraphRAG.",
            "stats": {
                "total_leads": len(leads),
                "total_publishers": len(publishers),
                "total_topics": len(topics),
                "total_relations_covers": len(covers_topic),
                "total_relations_works_at": len(works_at),
                "total_correlations": len(correlations),
                "enrichment_complete": sum(1 for l in leads.values() if l["enrichment_status"] == "complete"),
                "enrichment_partial": sum(1 for l in leads.values() if l["enrichment_status"] == "partial"),
                "enrichment_seed": sum(1 for l in leads.values() if l["enrichment_status"] == "seed"),
            },
        },
        "nodes": {
            "topics": topics,
            "publishers": publishers,
            "leads": leads,
        },
        "relations": {
            "covers_topic": covers_topic,
            "works_at": works_at,
            "correlated": correlations,
        },
    }

    # ── Write ──
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)

    # ── Report ──
    stats = graph["_meta"]["stats"]
    print(f"✅ Topic graph generato: {OUTPUT_JSON}")
    print(f"   Lead:         {stats['total_leads']}")
    print(f"   Publisher:    {stats['total_publishers']}")
    print(f"   Topic:        {stats['total_topics']}")
    print(f"   Relazioni covers_topic: {stats['total_relations_covers']}")
    print(f"   Relazioni works_at:     {stats['total_relations_works_at']}")
    print(f"   Correlazioni topic:     {stats['total_correlations']}")
    print(f"   Enrichment: {stats['enrichment_complete']} complete | {stats['enrichment_partial']} partial | {stats['enrichment_seed']} seed")

    # Top topics by lead count
    print(f"\n   Top 10 topic per numero lead:")
    sorted_topics = sorted(topics.values(), key=lambda x: -x["lead_count"])
    for t in sorted_topics[:10]:
        print(f"     {t['name']:25s} → {t['lead_count']} lead, {len(t['publishers'])} testate")

    # Top correlations
    print(f"\n   Top 10 correlazioni topic:")
    for c in correlations[:10]:
        print(f"     {c['topic_a'].replace('topic_',''):20s} ↔ {c['topic_b'].replace('topic_',''):20s} (co-occurrence: {c['co_occurrence']}, {c['strength']})")


if __name__ == "__main__":
    build_graph()
