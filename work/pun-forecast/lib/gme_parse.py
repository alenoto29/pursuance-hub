from lxml import etree

PUN_TAGS = {"PUN", "PUNINDEX"}


def _localname(tag):
    return tag.rsplit("}", 1)[-1]


def _to_float(text):
    return float(text.strip().replace(".", "").replace(",", "."))


def parse_mgp_xml(xml_bytes):
    """Parse one GME MGP price XML into hourly PUN rows.

    Returns list of {"date": "YYYY-MM-DD", "hour": int, "pun": float}.
    Rows without a PUN/PUNINDEX value are skipped.
    """
    root = etree.fromstring(xml_bytes)
    rows = []
    for prezzi in root.iter():
        if _localname(prezzi.tag) != "Prezzi":
            continue
        fields = {_localname(c.tag): c.text for c in prezzi}
        pun_text = next((fields[t] for t in PUN_TAGS if fields.get(t)), None)
        if pun_text is None:
            continue
        if not fields.get("Data") or not fields.get("Ora"):
            continue
        d = fields["Data"].strip()
        rows.append({
            "date": f"{d[0:4]}-{d[4:6]}-{d[6:8]}",
            "hour": int(fields["Ora"]),
            "pun": _to_float(pun_text),
        })
    return rows
