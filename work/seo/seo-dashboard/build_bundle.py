#!/usr/bin/env python3
"""Build distribuzioni portabili della dashboard (per colleghi senza repo/server).

  python3 build_bundle.py                  -> dist/seo-dashboard/ + dist/seo-dashboard.zip
  python3 build_bundle.py --single-file    -> dist/seo-dashboard.html (no iframe tab)

Zip: index.html + assets + dati convertiti in .js (window.__DATA — fetch() non
funziona su file://, <script src> si) + copie locali dei tab iframe.
Single-file: tutto inline in un solo HTML; Knowledge Graph / Transcript / Internal
Linking (iframe) sostituiti da un avviso.

NB: i grafici dentro gli iframe caricano lib da CDN — il bundle zip aperto
OFFLINE mostra quei tab vuoti; con rete funzionano.

Solo stdlib. Output in dist/ (gitignored).
"""

import json
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent          # repo root (per i target iframe /work/seo/...)
DIST = HERE / "dist"
SIZE_WARN_MB = 15


def data_files():
    return sorted(p for p in (HERE / "data").rglob("*.json"))


def data_js(rel, obj):
    return f"window.__DATA[{json.dumps(rel)}]={json.dumps(obj, ensure_ascii=False, separators=(',', ':'))};\n"


def load_manifest():
    return json.loads((HERE / "data" / "manifest.json").read_text())


def build_zip():
    out = DIST / "seo-dashboard"
    if out.exists():
        shutil.rmtree(out)
    (out / "data").mkdir(parents=True)
    (out / "frames").mkdir()

    shutil.copytree(HERE / "assets", out / "assets")

    manifest = load_manifest()

    # iframe target -> copie locali relative
    for key, src in list(manifest["frames"].items()):
        src_path = ROOT / src.lstrip("/")
        if src_path.exists():
            dst = out / "frames" / f"{key}.html"
            shutil.copy2(src_path, dst)
            manifest["frames"][key] = f"frames/{key}.html"
        else:
            print(f"  ! frame mancante, tab vuoto nel bundle: {src}")
            manifest["frames"][key] = None

    # dati -> .js (manifest con frames riscritti)
    loader_tags = []
    for p in data_files():
        rel = p.relative_to(HERE).as_posix()           # es. data/gsc/28d_pages.json
        obj = manifest if rel == "data/manifest.json" else json.loads(p.read_text())
        js_rel = rel[:-5] + ".js"
        dst = out / js_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(data_js(rel, obj))
        loader_tags.append(f'<script src="{js_rel}"></script>')

    html = (HERE / "index.html").read_text()
    inject = "<script>window.__DATA={};</script>\n" + "\n".join(loader_tags) + "\n<script src=\"assets/app.js\"></script>"
    html = html.replace('<script src="assets/app.js"></script>', inject)
    (out / "index.html").write_text(html)

    zip_path = DIST / "seo-dashboard.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(DIST))
    mb = zip_path.stat().st_size / 1e6
    print(f"-> {zip_path.relative_to(HERE)} ({mb:.1f} MB) — unzip e doppio click su index.html")


def build_single_file():
    manifest = load_manifest()
    manifest["frames"] = {k: None for k in manifest["frames"]}  # iframe impossibili inline

    blobs = ["window.__DATA={};"]
    for p in data_files():
        rel = p.relative_to(HERE).as_posix()
        obj = manifest if rel == "data/manifest.json" else json.loads(p.read_text())
        blobs.append(data_js(rel, obj).rstrip())

    css = (HERE / "assets" / "style.css").read_text()
    js = (HERE / "assets" / "app.js").read_text()
    html = (HERE / "index.html").read_text()
    html = html.replace('<link rel="stylesheet" href="assets/style.css">',
                        f"<style>\n{css}\n</style>")
    html = html.replace('<script src="assets/app.js"></script>',
                        "<script>\n" + "\n".join(blobs) + "\n</script>\n"
                        + f"<script>\n{js}\n</script>")

    DIST.mkdir(exist_ok=True)
    out = DIST / "seo-dashboard.html"
    out.write_text(html)
    mb = out.stat().st_size / 1e6
    flag = f"  ⚠ sopra {SIZE_WARN_MB} MB: valuta di togliere i blocchi GSC 16mo" if mb > SIZE_WARN_MB else ""
    print(f"-> {out.relative_to(HERE)} ({mb:.1f} MB){flag} — file unico, doppio click")


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    if "--single-file" in sys.argv:
        build_single_file()
    else:
        build_zip()
        build_single_file()
