#!/usr/bin/env python3
"""Actualiza población municipal y regenera el monitor.

Fuente operativa: explotación pública del padrón usada por elecciones29n.
Si la descarga falla, conserva el JSON anterior; no vacía datos.
"""
from __future__ import annotations
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "murcia-municipios.json"
NAMES = "https://elecciones29n.pruebapublica.com/data/municipios.json"
POB = "https://elecciones29n.pruebapublica.com/data/municipios-poblacion.json"
UA = "Mozilla/5.0 (compatible; murcia-publico-refresh/1.0)"


def get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def build() -> list[dict]:
    names = get_json(NAMES)
    pob = get_json(POB)
    rows = []
    for m in names:
        if str(m.get("province")) != "30":
            continue
        p = pob.get(m.get("code"), {})
        rows.append({
            "code": m["code"],
            "name": m["name"],
            "pob_2016": p.get("pob_2016"),
            "pob_2025": p.get("pob_2025"),
            "var": p.get("var_2016_2025"),
        })
    if len(rows) != 45 or sum(1 for r in rows if r.get("pob_2025") is None):
        raise SystemExit(f"datos incompletos: {len(rows)} municipios, {sum(1 for r in rows if r.get('pob_2025') is None)} sin población")
    return sorted(rows, key=lambda r: r["code"])


def main() -> int:
    old = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
    rows = build()
    new = json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
    changed = old.strip() != new.strip()
    if changed:
        TARGET.write_text(new, encoding="utf-8")
        print("población actualizada")
    else:
        print("sin cambios de población")
    if "--check" in sys.argv:
        return 0
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], cwd=ROOT, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
