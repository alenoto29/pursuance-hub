"""Common utilities per pipeline new-transcript."""
from __future__ import annotations
import hashlib
import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse


# Mapping slug fornitore (estratto da URL) → display name human-readable
FORNITORE_DISPLAY_NAMES: dict[str, str] = {
    "enel": "Enel",
    "a2a": "A2A",
    "edison": "Edison",
    "engie": "Engie",
    "eni": "Eni",
    "italgas": "Italgas",
    "iren": "Iren",
    "e-distribuzione": "E-Distribuzione",
    "e-on": "E.ON",
    "octopus": "Octopus Energy",
    "octopus-energy": "Octopus Energy",
    "nen": "NeN",
    "poste-energia": "Poste Energia",
    "semplice-gas-e-luce": "Semplice Gas e Luce",
    "facile-energy": "Facile Energy",
    "iberdrola": "Iberdrola",
    "wekiwi": "Wekiwi",
    "sorgenia": "Sorgenia",
    "acea": "Acea",
    "hera": "Hera Comm",
    "plenitude": "Plenitude",
    "illumia": "Illumia",
    "axpo": "Axpo",
    "egea": "Egea",
    "estra": "Estra",
    "tate": "Tate",
    "dolomiti-energia": "Dolomiti Energia",
    "eni-plenitude": "Eni Plenitude",
    "simecom-luce-gas": "Simecom Luce Gas",
    "windtre": "WindTre",
    "inrete": "InRete",
    "mercato-energetico": "Mercato Energetico",
    "poste-italiane-energia": "Poste Italiane Energia",
    "bluenergy": "Bluenergy",
    "evolvere": "Evolvere",
    "arera": "ARERA",
    "areti": "Areti",
    "gaxa": "Gaxa",
    "optima": "Optima",
    "2i-rete-gas": "2i Rete Gas",
    "sinergas": "Sinergas",
    "butangas": "Butangas",
    "coop-luce-e-gas": "Coop Luce e Gas",
    "jen-energia": "Jen Energia",
    "enel-energia": "Enel Energia",
    "servizio-elettrico-nazionale": "Servizio Elettrico Nazionale",
    "agsm": "AGSM",
    "unknown": "Sconosciuto",
}


# Token che non sono fornitori — vengono filtrati anche se appaiono come primo segmento
_NON_FORNITORE_TOKENS = frozenset({"contatti", "numero-verde", "area-clienti", "servizio-clienti"})


def parse_fornitore_from_url(url: str) -> str:
    """Estrae slug fornitore da URL Papernest / energia-luce / prontobolletta.

    Pattern noti:
      papernest.it/luce-gas/fornitori-energia-elettrica/{fornitore}/numero-verde...
      papernest.it/luce-gas/distributori/{fornitore}/numero-verde...
      papernest.it/luce-gas/fornitori-gas/{fornitore}/...
      energia-luce.it/{fornitore}/...
      prontobolletta.it/{fornitore}/...

    Ritorna slug lowercase. "unknown" se non parsabile.
    """
    if not url:
        return "unknown"
    try:
        parsed = urlparse(url)
        host = parsed.netloc.lower().lstrip("www.")
        parts = [p for p in parsed.path.split("/") if p]

        # papernest.it: skip primi segmenti noti, prendi fornitore dopo
        if "papernest.it" in host:
            skip_segments = ("luce-gas", "fornitori-energia-elettrica", "fornitori-gas",
                             "distributori", "fornitori-luce", "telco", "internet", "mobile",
                             "business")
            candidate = None
            for skip_segment in skip_segments:
                if skip_segment in parts:
                    idx = parts.index(skip_segment)
                    if idx + 1 < len(parts):
                        next_seg = parts[idx + 1]
                        # se ulteriore skip (es. luce-gas/fornitori-energia-elettrica/X)
                        if next_seg in skip_segments:
                            continue
                        candidate = next_seg
                        break
            if candidate is None:
                return "unknown"
            if candidate in _NON_FORNITORE_TOKENS:
                return "unknown"
            return candidate

        # energia-luce.it / prontobolletta.it: primo segmento = fornitore
        if host in ("energia-luce.it", "prontobolletta.it"):
            if not parts:
                return "unknown"
            candidate = parts[0]
            # prontobolletta usa suffisso "-contatti" sul nome fornitore (es. "enel-energia-contatti")
            if host == "prontobolletta.it" and candidate.endswith("-contatti"):
                candidate = candidate[: -len("-contatti")]
            if candidate in _NON_FORNITORE_TOKENS:
                return "unknown"
            return candidate

        return "unknown"
    except Exception:
        return "unknown"


def make_row_id(transcript: str, url: str) -> str:
    """Hash stabile 12-char per identificare riga dataset."""
    seed = (transcript[:200] + url).encode("utf-8")
    return hashlib.sha1(seed).hexdigest()[:12]


def atomic_write_text(target: Path, content: str) -> None:
    """Scrive `content` su `target` in modo atomico (no half-written file su crash)."""
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=str(target.parent), prefix=".tmp_", suffix=".write")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, target)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def atomic_write_json(target: Path, obj) -> None:
    """Scrive `obj` come JSON su `target` in modo atomico."""
    import json
    atomic_write_text(target, json.dumps(obj, ensure_ascii=False, indent=2))


def log_error(errors_file: Path, step: str, row_id: str, error_class: str, msg: str) -> None:
    """Append jsonl error log."""
    import json
    from datetime import datetime, timezone
    errors_file.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "step": step,
        "row_id": row_id,
        "error_class": error_class,
        "msg": msg[:500],
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    with open(errors_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
