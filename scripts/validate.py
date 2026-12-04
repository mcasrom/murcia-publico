#!/usr/bin/env python3
"""Validaciones mínimas del observatorio. Read-only. Sale 1 si hay errores."""
from __future__ import annotations
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WEB = ROOT / "web"
REQUIRED = ("id", "ambito", "indicador", "fuente", "unidad", "periodo", "estado")
VALID_STATES = {"validado", "candidato", "pendiente", "bloqueado", "publicado", "localizado"}
errors: list[str] = []

def read_csv(name: str) -> list[dict]:
    p = DATA / name
    if not p.exists():
        errors.append(f"falta {p}")
        return []
    return list(csv.DictReader(p.open(encoding="utf-8")))

rows = read_csv("indicadores.csv")
if len(rows) != 24:
    errors.append(f"indicadores.csv: se esperaban 24, hay {len(rows)}")
ids = set()
valid = 0
for i, row in enumerate(rows, 2):
    for field in REQUIRED:
        if not (row.get(field) or "").strip():
            errors.append(f"indicadores.csv:{i}: falta {field}")
    if row.get("id") in ids:
        errors.append(f"indicadores.csv:{i}: id duplicado {row.get('id')}")
    ids.add(row.get("id"))
    state = (row.get("estado") or "").strip().lower()
    if state not in VALID_STATES:
        errors.append(f"indicadores.csv:{i}: estado no reconocido {state!r}")
    if state == "validado":
        valid += 1
if valid != 15:
    errors.append(f"indicadores.csv: se esperaban 15 validados, hay {valid}")

# El modelo canónico debe coincidir con el CSV y con los estados.
model_p = DATA / "indicadores_model.json"
if not model_p.exists():
    errors.append("falta data/indicadores_model.json; ejecuta scripts/build_model.py")
else:
    model = json.loads(model_p.read_text(encoding="utf-8"))
    mrows = model.get("indicators", [])
    if len(mrows) != len(rows):
        errors.append(f"modelo: {len(mrows)} indicadores, CSV {len(rows)}")
    by_csv = {r["id"]: r for r in rows}
    by_model = {r["id"]: r for r in mrows}
    if set(by_csv) != set(by_model):
        errors.append("modelo: IDs distintos del CSV")
    for iid, row in by_csv.items():
        mr = by_model.get(iid)
        if mr and mr.get("estado") != row.get("estado"):
            errors.append(f"modelo: estado distinto en {iid}")

inv = read_csv("asamblea_inventario.csv")
def units(tipo: str) -> int:
    return sum(int(r.get("unidades") or 0) for r in inv if r.get("tipo") == tipo)
if units("Actas") != 207:
    errors.append(f"asamblea_inventario: Actas={units('Actas')}, se esperaban 207")
if units("Acuerdos") != 196:
    errors.append(f"asamblea_inventario: Acuerdos={units('Acuerdos')}, se esperaban 196")

# La beta pública no debe listar indicadores en revisión como si fueran datos.
public_pages = ["index.html", "salud.html", "educacion.html", "proteccion-social.html", "cuentas.html", "fuentes.html"]
if model_p.exists():
    for r in mrows:
        if r.get("estado") == "validado":
            continue
        name = r.get("indicador") or ""
        for page_name in public_pages:
            page = WEB / page_name
            if page.exists() and name and name in page.read_text(encoding="utf-8"):
                errors.append(f"{page_name}: muestra indicador en revisión {r.get('id')}")

asm = WEB / "asamblea.html"
asm_rows = read_csv("asamblea_iniciativas.csv")
if asm.exists():
    atext = asm.read_text(encoding="utf-8")
    if asm_rows and "López Miras comparecerá" not in atext:
        errors.append("asamblea.html: no muestra los acuerdos cargados")
    if not asm_rows and "Sin filas cargadas" not in atext:
        errors.append("asamblea.html: falta el estado de 0 filas")
    if "no ofrece una API estable" not in atext:
        errors.append("asamblea.html: falta la explicación de la fuente")

for p in sorted(WEB.glob("*.html")):
    text = p.read_text(encoding="utf-8")
    if 'name="robots" content="noindex,nofollow"' not in text:
        errors.append(f"{p.name}: falta noindex,nofollow")
    if "127.0.0.1" in text or "localhost" in text:
        errors.append(f"{p.name}: enlace local")

if errors:
    print(f"validate: {len(errors)} error(es)")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print(f"validate: ok · {len(rows)} indicadores · {valid} validados · 207 actas · 196 acuerdos · {len(list(WEB.glob('*.html')))} páginas noindex")
