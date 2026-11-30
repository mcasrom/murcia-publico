#!/usr/bin/env python3
"""Extrae series 2021-2025 de las tablas INE validadas. No publica."""
from __future__ import annotations
import json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "series_2021_2025.json"
BASE = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/"
PEERS = ["Andalucía", "Canarias", "Comunitat Valenciana", "Castilla - La Mancha", "Extremadura", "Murcia, Región de"]
SPECS = {
    "arope": (29288, re.compile(r"^(?P<geo>.+?)\. Total\. Tasa de riesgo de pobreza o exclusión social \(indicador AROPE\)")),
    "carencia": (68033, re.compile(r"^Total\. (?P<geo>.+?)\. Carencia material y social\.")),
    "renta": (49145, re.compile(r"^(?P<geo>.+?)\. Renta neta media por persona\. Total\.")),
    "s80_s20": (76846, re.compile(r"^(?P<geo>.+?)\. Desigualdad \(S80/S20\)\. Base 2013\. Total\.")),
    "esperanza_vida": (67234, re.compile(r"^(?P<geo>.+?)\. Total\. 0 años\. Esperanza de vida")),
}

def fetch(tid: int) -> list[dict]:
    req = urllib.request.Request(BASE + str(tid), headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=60))

def series(rows: list[dict], pat: re.Pattern) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    for row in rows:
        m = pat.match(row.get("Nombre", ""))
        if not m:
            continue
        vals = {d["Anyo"]: d["Valor"] for d in row.get("Data", []) if d.get("Anyo") in range(2021, 2026) and d.get("Valor") is not None}
        if vals:
            out[m.group("geo")] = vals
    return out

def main() -> int:
    result = {}
    for key, (tid, pat) in SPECS.items():
        rows = fetch(tid)
        data = series(rows, pat)
        murcia = data.get("Murcia, Región de", {})
        national = data.get("Total Nacional", {})
        peer_series = {peer: data.get(peer, {}) for peer in PEERS if peer != "Murcia, Región de"}
        peer_mean = {}
        for year in range(2021, 2026):
            values = [v[year] for v in peer_series.values() if year in v]
            peer_mean[year] = round(sum(values) / len(values), 2) if values else None
        result[key] = {
            "table": tid,
            "murcia": murcia,
            "national": national,
            "peers": {k: v for k, v in peer_series.items()},
            "peer_mean": peer_mean,
        }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {"murcia": v["murcia"], "national": v["national"], "peer_mean": v["peer_mean"]} for k, v in result.items()}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
