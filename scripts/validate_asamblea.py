#!/usr/bin/env python3
"""Valida el contrato de iniciativas parlamentarias. Read-only."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
schema=json.loads((DATA/'asamblea_schema.json').read_text(encoding='utf-8'))
path=DATA/'asamblea_iniciativas.csv'
if not path.exists(): sys.exit('falta asamblea_iniciativas.csv')
rows=list(csv.DictReader(path.open(encoding='utf-8')))
header=set(rows[0].keys()) if rows else set(next(csv.reader(path.open(encoding='utf-8'))))
missing=[f for f in schema['required'] if f not in header]
errors=[f'falta columna {f}' for f in missing]
seen=set()
for i,r in enumerate(rows,2):
    rid=(r.get('id') or '').strip()
    if not rid: errors.append(f'fila {i}: id vacío')
    if rid in seen: errors.append(f'fila {i}: id duplicado {rid}')
    seen.add(rid)
    for f in schema['required']:
        if not (r.get(f) or '').strip(): errors.append(f'fila {i}: {f} vacío')
    if (r.get('estado') or '') not in schema['states']:
        errors.append(f'fila {i}: estado no reconocido {r.get("estado")!r}')
    if r.get('fuente_url') and not r.get('capturado_at'):
        errors.append(f'fila {i}: fuente_url sin capturado_at')
if errors:
    print(f'asamblea: {len(errors)} error(es), {len(rows)} filas')
    for e in errors: print(' -',e)
    raise SystemExit(1)
print(f'asamblea: ok · {len(rows)} iniciativas · contrato {schema["version"]}')
