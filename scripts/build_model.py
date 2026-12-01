#!/usr/bin/env python3
"""Genera el modelo canónico de indicadores desde el CSV y sus valores."""
from __future__ import annotations
import csv, json, importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
# Cargar el módulo solo por su mapa de valores; no ejecuta main().
spec=importlib.util.spec_from_file_location('build_site', ROOT/'scripts'/'build_site.py')
bs=importlib.util.module_from_spec(spec); spec.loader.exec_module(bs)

rows=list(csv.DictReader((DATA/'indicadores.csv').open(encoding='utf-8')))
fuentes={r['id']:r for r in csv.DictReader((DATA/'fuentes_validadas.csv').open(encoding='utf-8'))}
out=[]
for row in rows:
    key=bs.OBS_MAP.get(row['id'])
    obs=bs.OBS.get('indicators',{}).get(key) if key else None
    extra=bs.EXTRA.get(key) if key else None
    value=obs or extra
    src=fuentes.get(row['id'],{})
    url=src.get('url_json') or (extra or {}).get('url')
    if not url and obs and obs.get('table'):
        url=f"https://www.ine.es/jaxiT3/Tabla.htm?t={obs['table']}"
    out.append({
        **row,
        'value_key': key,
        'value_file': 'observatorio_2025.json' if obs else ('indicadores_extra.json' if extra else None),
        'source_url': url,
        'value_year': (value or {}).get('year') or (bs.OBS.get('year') if obs else None),
        'value_unit': (value or {}).get('unit'),
        'validation': 'validado' if row['estado'].strip().lower()=='validado' else 'pendiente',
    })
doc={'version':'0.1','source':'data/indicadores.csv + values','indicators':out}
(DATA/'indicadores_model.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f"modelo: {len(out)} indicadores · {sum(1 for r in out if r['validation']=='validado')} validados")
