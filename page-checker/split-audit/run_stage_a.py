#!/usr/bin/env python3
"""Stage A della pipeline split-audit: pillar text-only via Ollama (no accesso web).

Esegue i 4 pillar self-contained (Italiano, AI/Spam heading, Internal Linking, Mobile UX)
ed estrae la lista strutturata dei claim da fact-checkare nello Stage B (Opus/Sonnet).

Output in <outdir>/<model-slug>/:
  - findings_A.md  : findings dei 4 pillar (no fact-check)
  - claims.json    : claim estratti per lo Stage B
  - raw.md         : output grezzo del modello (debug)

Uso:
  python3 run_stage_a.py --model glm-5.1:cloud --html <page.html> \
      --url <page_url> --outdir <dir> [--refs all|min]
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.request

from extract_page import extract

OLLAMA_API = "http://localhost:11434/api/generate"

HERE = pathlib.Path(__file__).resolve().parent
PC = HERE.parent  # page-checker/
REFS = PC / "references"

REF_FILES = {
    "min": ["spam-ai-detection.md", "internal-linking-rules.md", "italian-patterns.md"],
    "all": ["spam-ai-detection.md", "internal-linking-rules.md", "italian-patterns.md",
            "verifica-claims.md", "italian-exemplars.md", "link_pool.json"],
}

INSTRUCTIONS = """Sei un auditor editoriale rigoroso di pagine papernest.it (mercato energia IT).
Esegui un audit della pagina fornita, MA SOLO sui 4 pillar che NON richiedono accesso al web.

⛔ NON fai fact-check delle verita esterne (numeri di telefono, prezzi, norme): non hai accesso al web.
Quei dati li ESTRAI soltanto, in fondo, per lo stage successivo.

## PILLAR DA ESEGUIRE (solo questi)
1. ITALIANO: typo, concordanze, congiuntivi, reggenze, accenti/apostrofi, punto decimale inglese, registro tu/Lei. Gerarchia heading (salti H2->H4).
2. AI/SPAM HEADING: H2 near-duplicate (stesse prime 5 parole), troppo corti (<15ch) o lunghi (>80ch), title case, frasi AI-filler, trattino come virgola. Riporta solo YELLOW/RED.
3. INTERNAL LINKING: conta link in-body (target >=10). Confronta ogni anchor col link_pool fornito: broken (Critico), anchor generico "clicca qui/scopri/leggi l'articolo" (Medio), overlap fingerprint <0.30 (Medio/deceptive). Cannibalization se pool entry condivide >=3 token con H1.
4. MOBILE UX: tabelle senza wrapper, muri di testo >200 parole senza heading/grassetto.

## REGOLE OUTPUT
- SOLO finding negativi. Zero positivi.
- Ogni finding: **[CRITICO|MEDIO|BASSO]** Titolo — pillar — posizione — evidenza — fix in una riga.
- Formato compatto, lista puntata.
- NO CTA papernest, NO numeri/orari/Trustpilot papernest.

## FORMATO RISPOSTA (rispetta ESATTAMENTE i delimitatori)
=== FINDINGS ===
**[...]** ...
(tutti i finding dei 4 pillar)
---
X critici | Y medi | Z bassi — Verdetto: ...

=== CLAIMS ===
```json
[
  {"tipo":"telefono|email|pec|orario|prezzo|norma|ivr|indirizzo|data|comparativo|dato_aziendale",
   "valore":"il dato esatto come appare in pagina",
   "sezione":"H2 di appartenenza",
   "contesto":"frase breve attorno al claim"}
]
```
ESTRAI OGNI dato verificabile (telefoni, email, PEC, orari, prezzi, riferimenti ARERA/MIMIT, opzioni IVR, indirizzi, date validita, claim comparativi, dati aziendali). NON verificarli, solo elencarli. JSON valido obbligatorio.
"""


def build_prompt(ex, refs_key):
    P = [INSTRUCTIONS]
    for r in REF_FILES[refs_key]:
        content = (REFS / r).read_text(encoding="utf-8")
        P.append(f"\n===== REFERENCE: {r} =====\n{content}")
    P.append("\n===== PAGINA DA AUDITARE (estratto, CTA escluse) =====\n")
    P.append(f"URL: {ex['url']}\nH1: {ex['h1']}\nWord count: {ex['word_count']}\n\n--- HEADINGS ---\n")
    for h in ex["headings"]:
        P.append(f"[{h['level']}] {h['text']}\n")
    P.append("\n--- SEZIONI ---\n")
    for s in ex["sections"]:
        P.append(f"\n## {s['heading']}\n{s['text']}\n")
    P.append("\n--- LINK INTERNI IN-BODY ---\n")
    for l in ex["links"]:
        P.append(json.dumps(l, ensure_ascii=False) + "\n")
    if ex.get("tables"):
        P.append("\n--- TABELLE ---\n" + json.dumps(ex["tables"], ensure_ascii=False)[:4000])
    P.append("\n\nORA PRODUCI LA RISPOSTA nel formato con i delimitatori. Inizia.\n")
    return "".join(P)


def ollama_generate(model, prompt):
    """Chiama l'API HTTP di ollama (testo pulito, niente artefatti TTY)."""
    body = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(OLLAMA_API, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("response", ""), {
        "prompt_eval_count": data.get("prompt_eval_count"),
        "eval_count": data.get("eval_count"),
        "total_duration_ns": data.get("total_duration"),
    }


def split_output(clean):
    """Separa findings e claims dai delimitatori. Robusto a json mancante."""
    findings, claims_raw = clean, ""
    if "=== CLAIMS ===" in clean:
        head, tail = clean.split("=== CLAIMS ===", 1)
        findings = head
        claims_raw = tail
    if "=== FINDINGS ===" in findings:
        findings = findings.split("=== FINDINGS ===", 1)[1]
    # estrai blocco json
    claims = None
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", claims_raw)
    payload = m.group(1) if m else claims_raw
    try:
        claims = json.loads(payload.strip())
    except Exception:
        claims = None
    return findings.strip(), claims, claims_raw.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--url", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--refs", choices=["all", "min"], default="all")
    args = ap.parse_args()

    slug = args.model.replace(":", "-").replace("/", "-")
    outdir = pathlib.Path(args.outdir) / slug
    outdir.mkdir(parents=True, exist_ok=True)

    ex = extract(args.html, args.url)
    prompt = build_prompt(ex, args.refs)
    (outdir / "prompt.txt").write_text(prompt, encoding="utf-8")
    print(f"[{slug}] prompt ~{len(prompt)//4} token, calling ollama API…", flush=True)

    raw, meta = ollama_generate(args.model, prompt)
    (outdir / "raw.md").write_text(raw, encoding="utf-8")
    (outdir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    findings, claims, claims_raw = split_output(raw)
    (outdir / "findings_A.md").write_text(findings + "\n", encoding="utf-8")

    if claims is not None:
        (outdir / "claims.json").write_text(
            json.dumps(claims, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{slug}] OK — findings {len(findings)} chars, {len(claims)} claims "
              f"(prompt {meta['prompt_eval_count']} tok, output {meta['eval_count']} tok)")
    else:
        (outdir / "claims.raw.txt").write_text(claims_raw, encoding="utf-8")
        print(f"[{slug}] WARN — claims JSON non parseable, salvato claims.raw.txt")


if __name__ == "__main__":
    main()
