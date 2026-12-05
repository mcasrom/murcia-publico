#!/usr/bin/env python3
"""Generador estático del MVP B del Observatorio Público de la Región de Murcia."""
from __future__ import annotations

import bisect
import csv
import datetime as dt
import html
import json
import math
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "indicadores.csv"
MODEL = ROOT / "data" / "indicadores_model.json"
WEB = ROOT / "web"
SERIES = json.loads((ROOT / "data" / "series_2021_2025.json").read_text(encoding="utf-8"))
ASAMBLEA = {name: ROOT / "data" / ("asamblea_" + name + ".csv") for name in ("iniciativas", "comisiones", "asistencia", "componentes", "inventario", "composicion", "diputados")}
OBS = json.loads((ROOT / "data" / "observatorio_2025.json").read_text(encoding="utf-8"))
BUDGET = json.loads((ROOT / "data" / "presupuesto_2023.json").read_text(encoding="utf-8"))
DEBT = json.loads((ROOT / "data" / "deuda_carm.json").read_text(encoding="utf-8"))
MUNICIPIOS = json.loads((ROOT / "data" / "murcia-municipios.json").read_text(encoding="utf-8"))
MUNI_GEO = json.loads((ROOT / "data" / "murcia-municipios.geojson").read_text(encoding="utf-8"))
CONTRATOS = json.loads((ROOT / "data" / "contratos_menores.json").read_text(encoding="utf-8"))
EXTRA = json.loads((ROOT / "data" / "indicadores_extra.json").read_text(encoding="utf-8"))
ASSETS = ROOT / "assets"
OG_IMAGE = "https://murcia.pruebapublica.com/assets/og-murcia.png"

MODULES = {
    "Salud": ("salud.html", "Salud pública", "Atención primaria, espera, recursos y actividad asistencial."),
    "Educación": ("educacion.html", "Educación", "Abandono, inversión, escolarización y resultados comparables."),
    "Protección social": ("proteccion-social.html", "Protección social", "Pobreza, exclusión, dependencia y cobertura."),
    "Cuentas": ("cuentas.html", "Cuentas públicas", "Presupuesto, ejecución y contratación como dimensión explicativa."),
}
STATUS = {
    "validado": "Validado",
    "candidato": "Por verificar",
    "bloqueado": "Bloqueado",
    "por_verificar": "Por verificar",
}

CSS = """
:root{--ink:#172033;--muted:#64748b;--line:#dbe3ee;--paper:#f8fafc;--blue:#0b5cad;--amber:#b45309;--green:#166534}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:#fff;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
a{color:var(--blue)}.wrap{max-width:1080px;margin:0 auto;padding:0 22px}
header{border-bottom:1px solid var(--line);background:#fff}header .wrap{display:flex;gap:24px;align-items:center;justify-content:space-between;min-height:68px;flex-wrap:wrap}
.brand{font-weight:800;text-decoration:none;color:var(--ink);letter-spacing:-.02em}.brand span{color:var(--blue)}
nav{display:flex;gap:15px;flex-wrap:wrap;font-size:.9rem}nav a{text-decoration:none;color:var(--muted)}nav a[aria-current=page]{color:var(--ink);font-weight:700}
.hero{padding:54px 0 30px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,#f8fbff,#fff)}
.eyebrow{font-size:.76rem;letter-spacing:.12em;text-transform:uppercase;color:var(--blue);font-weight:800}
h1{font-size:clamp(2rem,4vw,3.3rem);line-height:1.03;letter-spacing:-.04em;margin:.4rem 0 1rem;max-width:850px}
.lead{font-size:1.15rem;color:#475569;max-width:780px}.muted{color:var(--muted)}.small{font-size:.85rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin:24px 0}
.card{border:1px solid var(--line);padding:18px;border-radius:2px;background:#fff}.card h2{font-size:1.1rem;margin:0 0 8px}.card p{margin:0;color:var(--muted)}
.notice{border-left:4px solid var(--amber);background:#fffbeb;padding:13px 15px;margin:20px 0;color:#78350f}.notice strong{color:#78350f}
main{padding:34px 0 60px}.section-title{display:flex;align-items:baseline;justify-content:space-between;gap:15px;margin:30px 0 10px}.section-title h2{margin:0;font-size:1.45rem}
.table-wrap{overflow:auto;border:1px solid var(--line)}table{width:100%;border-collapse:collapse;min-width:760px;font-size:.9rem}th,td{text-align:left;padding:10px;border-bottom:1px solid var(--line);vertical-align:top}th{background:var(--paper);font-size:.74rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
.status{display:inline-block;padding:1px 7px;border:1px solid var(--line);border-radius:99px;font-size:.72rem;white-space:nowrap}.status.bloqueado{color:#9f1239;border-color:#fecdd3;background:#fff1f2}.status.candidato{color:#92400e;border-color:#fde68a;background:#fffbeb}
details{margin-top:6px}summary{cursor:pointer;color:var(--blue);font-size:.82rem}footer{border-top:1px solid var(--line);padding:24px 0;color:var(--muted);font-size:.82rem}
.skip{position:absolute;left:-9999px}.skip:focus{left:10px;top:10px;background:#fff;padding:8px;z-index:9}
@media(max-width:650px){header .wrap{align-items:flex-start;padding:12px 0}nav{font-size:.82rem;gap:9px}}

.hemi-wrap{max-width:760px;margin:8px auto 4px;padding:4px 0}.hemi{display:block;width:100%;height:auto}.hemi-legend{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:center;align-items:center;margin:4px 0 16px;color:#334155;font-size:.86rem}.hemi-legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:middle}.hemi-legend b{font-variant-numeric:tabular-nums;color:#0f172a}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0}
.kpi{border:1px solid var(--line);padding:14px;background:#fff}.kpi b{display:block;font-size:1.75rem;line-height:1;font-variant-numeric:tabular-nums}.kpi span{display:block;color:var(--muted);font-size:.78rem;margin-top:6px;text-transform:uppercase;letter-spacing:.05em}
.chip{display:inline-block;padding:2px 8px;border:1px solid var(--line);border-radius:99px;font-size:.75rem;background:var(--paper);color:#334155}.chip.next{background:#ecfdf5;border-color:#a7f3d0;color:#166534}.chip.done{background:#f1f5f9;color:#475569}
.agenda{display:grid;gap:10px;margin:16px 0}.agenda-item{display:flex;gap:14px;align-items:flex-start;border-left:3px solid var(--line);padding:10px 14px;background:#fff}.agenda-item.next{border-left-color:#166534}.agenda-item.done{border-left-color:#94a3b8}.agenda-item b{display:block}.agenda-item time{min-width:108px;color:var(--muted);font-size:.82rem}
.bar{height:8px;background:#e2e8f0;border-radius:99px;overflow:hidden;margin-top:6px}.bar i{display:block;height:100%;background:var(--blue)}
.mapa-wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(240px,.65fr);gap:18px;align-items:start;margin:18px 0}
.mapa{position:relative;border:1px solid var(--line);background:#f8fbfb;padding:8px;overflow:hidden}.mapa svg{display:block;width:100%;height:auto}.mapa path{stroke:#fff;stroke-width:.8;cursor:pointer;transition:filter .15s,opacity .15s}.mapa path:hover{filter:brightness(1.18);stroke:#172033;stroke-width:1.5}.mapa .tooltip{position:absolute;z-index:3;pointer-events:none;background:#0f172a;color:#fff;padding:6px 9px;font-size:.78rem;border-radius:3px;display:none;white-space:nowrap}.legend{display:flex;flex-wrap:wrap;gap:7px 12px;align-items:center;margin:8px 0;color:#475569;font-size:.8rem}.legend i{width:18px;height:10px;display:inline-block;border:1px solid #fff}.municipios-table{max-height:580px;overflow:auto}.municipios-table table{min-width:420px}.municipios-table th{position:sticky;top:0;z-index:1}.municipios-table tr:hover td{background:#f0fdfa}
.gauges{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:18px 0}.gauge{border:1px solid var(--line);padding:10px 10px 6px;background:#fff}.gauge svg{display:block;width:100%;height:auto}.gauge .g-label{font-size:.85rem;font-weight:700;color:#172033}.gauge .g-ref{font-size:.75rem;color:var(--muted);margin-top:2px}.growth-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:18px 0}.growth-card{border:1px solid var(--line);background:#fff;padding:14px}.growth-card h3{font-size:1rem;margin:0 0 10px}.growth svg{display:block;width:100%;height:auto}.growth .note{font-size:.8rem;color:var(--muted);margin:8px 0 0}.badge{display:inline-block;padding:2px 7px;border-radius:99px;background:#ecfdf5;color:#166534;font-size:.75rem;font-weight:700}.down{color:#9f1239}.up{color:#166534}
@media(max-width:760px){.growth-grid{grid-template-columns:1fr}}
@media(max-width:760px){.mapa-wrap{grid-template-columns:1fr}.municipios-table{max-height:none}}
@media(max-width:650px){
.table-wrap{overflow:visible;border:0}
.table-wrap table{display:block;min-width:0}
.table-wrap thead{display:none}
.table-wrap tbody,.table-wrap tr{display:block}
.table-wrap tr{border:1px solid var(--line);border-radius:8px;margin:0 0 12px;padding:3px 0;background:#fff}
.table-wrap td,.table-wrap th{display:block;width:100%;border:0;padding:7px 12px;min-width:0}
.table-wrap td::before{content:attr(data-label);display:block;font:700 .68rem/1.3 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-bottom:2px}
.table-wrap td:first-child{font-weight:700;background:var(--paper);border-radius:6px 6px 0 0}
.table-wrap td:empty{display:none}
}
"""


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value))


def label_tables(body: str) -> str:
    """Añade data-label a las celdas para convertirlas en fichas en móvil."""
    def one_table(match: re.Match) -> str:
        table = match.group(0)
        thead = re.search(r"<thead\b[^>]*>(.*?)</thead>", table, re.S | re.I)
        if not thead:
            return table
        heads = [
            html.unescape(re.sub(r"<[^>]+>", "", h).strip())
            for h in re.findall(r"<th\b[^>]*>(.*?)</th>", thead.group(1), re.S | re.I)
        ]
        tbody = re.search(r"<tbody\b[^>]*>.*?</tbody>", table, re.S | re.I)
        if not tbody or not heads:
            return table
        def one_row(row_match: re.Match) -> str:
            row = row_match.group(0)
            index = [0]
            def one_cell(cell_match: re.Match) -> str:
                if "data-label=" in cell_match.group(0):
                    return cell_match.group(0)
                label = heads[index[0]] if index[0] < len(heads) else ""
                index[0] += 1
                return f'<td{cell_match.group(1)} data-label="{esc(label)}">'
            return re.sub(r"<td\b([^>]*)>", one_cell, row, flags=re.I)
        newer = re.sub(r"<tr\b.*?</tr>", one_row, tbody.group(0), flags=re.S | re.I)
        return table.replace(tbody.group(0), newer, 1)
    return re.sub(r"<table\b.*?</table>", one_table, body, flags=re.S | re.I)


def fmt1(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def fmt2(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def fmt_int(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def fmt1k(value: float) -> str:
    return f"{value:,.1f}".replace(",", "TMP").replace(".", ",").replace("TMP", ".")


def load() -> list[dict]:
    if MODEL.exists():
        doc = json.loads(MODEL.read_text(encoding="utf-8"))
        return doc["indicators"]
    with DATA.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def layout(title: str, description: str, body: str, current: str = "") -> str:
    links = [("index.html", "Inicio", "index.html"), ("monitor.html", "Monitor", "monitor.html"), ("municipios.html", "Territorio", "municipios.html")]
    links += [(slug, label, slug) for slug, label, _ in MODULES.values()]
    links += [("diagnostico.html", "Diagnóstico", "diagnostico.html"), ("investigacion.html", "Investigación", "investigacion.html"), ("asamblea.html", "Vida política", "asamblea.html"), ("metodo.html", "Método", "metodo.html"), ("fuentes.html", "Fuentes", "fuentes.html"), ("correcciones.html", "Correcciones", "correcciones.html")]
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if current == key else ""}>{label}</a>'
        for href, label, key in links
    )
    body = label_tables(body)
    path = "/" if current == "index.html" else "/" + current
    canonical = "https://murcia.pruebapublica.com" + path
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Observatorio Público de la Región de Murcia</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="noindex,nofollow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:site_name" content="Observatorio Público de la Región de Murcia">
<meta property="og:title" content="{esc(title)} · Observatorio Público de la Región de Murcia">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Observatorio Público de la Región de Murcia">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="twitter:image:alt" content="Observatorio Público de la Región de Murcia">
<link rel="stylesheet" href="assets/styles.css">
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header><div class="wrap"><a class="brand" href="index.html">murcia<span>·</span>público</a><nav aria-label="Navegación principal">{nav}</nav></div></header>
<div class="wrap"><p class="small"><strong>Beta pública noindex</strong> · datos en revisión · sin conclusiones cerradas · observación descriptiva, sin atribución política.</p></div>
<main id="contenido" class="wrap">{body}</main>
<footer><div class="wrap">Beta pública noindex · datos en revisión · observación descriptiva, sin atribución política. · <a href="datos.html">Datos abiertos</a></div></footer>
</body>
</html>"""


def gauge_svg(label: str, value: float, minv: float, maxv: float, ref: float | None, unit: str, color: str = "#0b5cad") -> str:
    W, H, cx, cy, r = 240, 150, 120, 112, 86
    pct = max(0.0, min(1.0, (value - minv) / (maxv - minv))) if maxv != minv else 0
    def pt(frac: float, rad: float = r):
        ang = math.pi * (1 - frac)
        return cx + rad * math.cos(ang), cy - rad * math.sin(ang)
    x0, y0 = pt(0); x1, y1 = pt(1)
    path = f"M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}"
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}: {value:g} {esc(unit)}">',
             f'<path d="{path}" fill="none" stroke="#e2e8f0" stroke-width="14" stroke-linecap="round"/>',
             f'<path d="{path}" fill="none" stroke="{color}" stroke-width="14" stroke-linecap="round" pathLength="100" stroke-dasharray="{pct*100:.1f} 100"/>',
             f'<text x="{cx}" y="{cy-8}" text-anchor="middle" font-family="system-ui" font-size="26" font-weight="800" fill="#172033">{esc(fmt1(value))}{(" " + esc(unit)) if unit else ""}</text>',
             f'<text x="{cx}" y="{cy+12}" text-anchor="middle" font-family="system-ui" font-size="10" fill="#64748b">{esc(label)}</text>',
             f'<text x="14" y="{cy+16}" font-family="system-ui" font-size="9" fill="#94a3b8">{esc(fmt1(minv))}</text>',
             f'<text x="{W-14}" y="{cy+16}" text-anchor="end" font-family="system-ui" font-size="9" fill="#94a3b8">{esc(fmt1(maxv))}</text>']
    if ref is not None:
        rf = max(0.0, min(1.0, (ref - minv) / (maxv - minv))) if maxv != minv else 0
        rx, ry = pt(rf, r + 10); rx2, ry2 = pt(rf, r - 10)
        parts.append(f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx2:.1f}" y2="{ry2:.1f}" stroke="#172033" stroke-width="2"/>')
    parts.append('</svg>')
    return ''.join(parts)


def line_svg(title: str, series: dict[str, dict[int, float]], colors: dict[str, str], unit: str) -> str:
    years = list(range(2021, 2026)); W, H = 820, 320; left, right, top, bottom = 62, 20, 42, 52
    series = {label: {int(year): value for year, value in yearmap.items()} for label, yearmap in series.items()}
    vals = [v for yearmap in series.values() for y, v in yearmap.items() if y in years and v is not None]
    lo, hi = min(vals), max(vals); pad = (hi - lo) * .15 or 1; lo -= pad; hi += pad
    x = lambda y: left + (y - 2021) * (W-left-right) / 4
    y = lambda v: top + (hi-v) * (H-top-bottom) / (hi-lo)
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}">', '<rect width="100%" height="100%" fill="#fff"/>', f'<text x="{left}" y="24" font-family="system-ui" font-size="14" font-weight="700" fill="#172033">{html.escape(title)}</text>']
    for i in range(4):
        v = lo + (hi-lo)*i/3; yy = y(v); parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{W-right}" y2="{yy:.1f}" stroke="#e2e8f0"/><text x="{left-8}" y="{yy+4:.1f}" text-anchor="end" font-family="system-ui" font-size="10" fill="#64748b">{v:.0f}</text>')
    for year in years: parts.append(f'<text x="{x(year):.1f}" y="{H-24}" text-anchor="middle" font-family="system-ui" font-size="11" fill="#64748b">{year}</text>')
    for idx,(label,data) in enumerate(series.items()):
        pts = [(x(year), y(data[year])) for year in years if year in data and data[year] is not None]
        if len(pts)>1: parts.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a,b in pts)}" fill="none" stroke="{colors.get(label,"#0b5cad")}" stroke-width="2.5" stroke-linejoin="round"/>')
        for a,b in pts: parts.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="{colors.get(label,"#0b5cad")}"><title>{html.escape(label)}</title></circle>')
        if pts:
            a,b=pts[-1]; parts.append(f'<text x="{a+7:.1f}" y="{b+4:.1f}" font-family="system-ui" font-size="10" fill="{colors.get(label,"#0b5cad")}">{html.escape(label)}</text>')
    parts.append(f'<text x="{left}" y="{H-6}" font-family="system-ui" font-size="10" fill="#64748b">{html.escape(unit)}</text></svg>')
    return ''.join(parts)


def budget_svg() -> str:
    items = [('Sanidad', 2171.8, '#0b5cad'), ('Educación', 1512.2, '#166534'), ('Mayores/discapacidad', 408.6, '#b45309'), ('Universidades', 265.0, '#7c3aed'), ('Pensiones/ayudas', 89.0, '#be123c'), ('Desempleo', 48.8, '#64748b'), ('Vivienda', 46.8, '#0f766e')]
    W, H = 820, 265; left, right, top = 190, 76, 36; row = 28; mx = max(v for _,v,_ in items)
    parts=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Presupuesto de gastos 2023 por programas">', '<rect width="100%" height="100%" fill="#fff"/>', f'<text x="12" y="22" font-family="system-ui" font-size="14" font-weight="700" fill="#172033">Presupuesto 2023 · millones €</text>']
    for i,(label,v,color) in enumerate(items):
        yy=top+i*row; width=(W-left-right)*v/mx
        parts.append(f'<text x="{left-8}" y="{yy+12}" text-anchor="end" font-family="system-ui" font-size="11" fill="#334155">{label}</text><rect x="{left}" y="{yy}" width="{width:.1f}" height="15" fill="{color}"/><text x="{left+width+7:.1f}" y="{yy+12}" font-family="system-ui" font-size="10" fill="#475569">{v:,.1f}</text>'.replace(',', '.'))
    parts.append('</svg>'); return ''.join(parts)


def diagnostico_page() -> str:
    a=OBS['indicators']; ar=SERIES['arope']; ca=SERIES['carencia']; re=SERIES['renta']
    body=f"""
<section class="hero"><p class="eyebrow">Beta pública · test de datos</p><h1>Murcia: renta baja, pobreza alta.</h1><p class="lead">Lectura descriptiva de 2025 y de la evolución 2021–2025. No es un índice global ni una atribución política.</p></section>
<div class="notice"><strong>Beta pública noindex.</strong> Página de prueba en revisión. Datos INE de 2025 y presupuesto CARM 2023; fuentes y límites al final.</div>
<div class="grid">
<div class="card"><h2>Tasa AROPE</h2><p style="font-size:2rem;margin:0"><strong>{fmt1(a['arope']['murcia'])} %</strong></p><p class="small">España {fmt1(a['arope']['national'])} % · +{fmt1(a['arope']['gap_pp'])} pp · 5.ª de 19</p></div>
<div class="card"><h2>Renta media</h2><p style="font-size:2rem;margin:0"><strong>{fmt_int(a['renta']['murcia'])} €</strong></p><p class="small">España {fmt_int(a['renta']['national'])} € · {fmt1(a['renta']['gap_pct'])} % · 19.ª de 19</p></div>
<div class="card"><h2>Carencia material</h2><p style="font-size:2rem;margin:0"><strong>{fmt1(a['carencia']['murcia'])} %</strong></p><p class="small">España {fmt1(a['carencia']['national'])} % · +{fmt1(a['carencia']['gap_pp'])} pp</p></div>
<div class="card"><h2>Esperanza de vida</h2><p style="font-size:2rem;margin:0"><strong>{fmt2(a['esperanza_vida']['murcia'])}</strong></p><p class="small">España {fmt2(a['esperanza_vida']['national'])} años · 15.ª de 19</p></div>
</div>
<p class="small">La combinación relevante no es “ser el peor en todo”: es <strong>renta baja + AROPE alto + carencia alta</strong>. En S80/S20 Murcia está en la media.</p>
<div class="section-title"><h2>Evolución 2021–2025</h2></div>
<div class="grid"><div class="card">{line_svg('Tasa AROPE · %', {'Murcia':ar['murcia'],'España':ar['national'],'Media grupo':ar['peer_mean']}, {'Murcia':'#0b5cad','España':'#be123c','Media grupo':'#64748b'}, '% de población')}</div>
<div class="card">{line_svg('Renta neta media por persona · €', {'Murcia':re['murcia'],'España':re['national'],'Media grupo':re['peer_mean']}, {'Murcia':'#0b5cad','España':'#be123c','Media grupo':'#64748b'}, 'euros corrientes')}</div></div>
<div class="section-title"><h2>Recursos y deuda</h2></div>
<div class="grid"><div class="card">{budget_svg()}<p class="small">Presupuesto inicial 2023, no ejecución. Total: 5.926,4 M€.</p></div>
<div class="card"><h2>Deuda CARM</h2><p><strong>{fmt1k(DEBT['deuda_meur_2026'])} M€</strong> en 2026 · <strong>{fmt_int(DEBT['deuda_por_habitante_2025'])} €/hab.</strong> en 2025 · <strong>{fmt1(DEBT['deuda_pib_2025'])} % del PIB</strong>.</p><p class="small">Deuda anual de la CARM; no consolidada con todas las administraciones.</p></div></div>
<div class="section-title"><h2>Qué no dice</h2></div>
<ul><li>No es un ranking de “mejor” o “peor” comunidad.</li><li>No atribuye la situación a un gobierno concreto.</li><li>No mezcla presupuesto inicial con ejecución.</li><li>No convierte pobreza, renta y esperanza de vida en un índice único.</li></ul>
<p class="small"><a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a> · <a href="correcciones.html">Correcciones</a></p>
"""
    return layout('Diagnóstico', 'Beta pública del diagnóstico de servicios públicos y desigualdad en Murcia.', body, 'diagnostico.html')

def home(rows: list[dict]) -> str:
    counts = {key: sum(1 for row in rows if row["ambito"] == key) for key in MODULES}
    valid = {key: sum(1 for row in rows if row["ambito"] == key and row["estado"].strip().lower() == "validado") for key in MODULES}
    valid_total = sum(valid.values())
    pending_total = len(rows) - valid_total
    cards = "".join(
        f'<div class="card"><h2><a href="{slug}">{label}</a></h2><p>{desc}</p><p class="small">'
        f'{valid[key]}/{counts[key]} publicables · {counts[key] - valid[key]} en revisión</p></div>'
        for key, (slug, label, desc) in MODULES.items()
    )
    body = f"""
<section class="hero"><p class="eyebrow">Beta pública noindex · datos en revisión</p>
<h1>Los servicios públicos, los recursos y las desigualdades.</h1>
<p class="lead">Observatorio regional para documentar qué falla, qué se mantiene y qué no se publica. Esta beta permite consultar el método y los datos disponibles; los huecos se muestran como huecos.</p></section>
<div class="notice"><strong>Estado del inventario:</strong> <strong>{valid_total}</strong> indicadores publicables y <strong>{pending_total}</strong> en revisión de 24. Los indicadores en revisión no se muestran como datos ni como conclusiones.</div>
<div class="grid">{cards}</div>
<div class="section-title"><h2>Monitor de la región</h2></div>
<div class="card"><h2><a href="monitor.html">Cuatro capas, una lectura</a></h2><p>Vida política, condiciones de vida, dinero público y aportaciones. KPIs con fuente, año y estado; sin índice único.</p><p class="small">Aportaciones: en preparación.</p></div>
<div class="card"><h2><a href="municipios.html">Territorio municipal</a></h2><p>Mapa de los 45 municipios de la Región con población y variación 2016–2025. Contexto, no un índice de bienestar.</p><p class="small">Población: INE; límites: SpainLayers.</p></div>
<div class="section-title"><h2>Vida política</h2></div>
<div class="card"><h2><a href="asamblea.html">Asamblea Regional</a></h2><p>Composición, agenda, actas y actividad registrada del Parlamento autonómico. Monitor de observación, no una estimación de voto ni una proyección.</p><p class="small">45 escaños · 5 grupos · 207 actas (144 Pleno + 63 comisiones) · 196 acuerdos (5 Diputación + 102 Junta + 89 Mesa)</p></div>
<div class="section-title"><h2>Qué buscará</h2></div>
<div class="grid">
<div class="card"><h2>Comparación</h2><p>Murcia frente a España y comunidades comparables, con la misma definición.</p></div>
<div class="card"><h2>Evolución</h2><p>Series de cinco años cuando existan; sin extrapolar huecos.</p></div>
<div class="card"><h2>Responsabilidad</h2><p>Qué administración tiene competencia y qué parte depende del Estado o del municipio.</p></div>
</div>
<p class="small"><a href="diagnostico.html">Ver diagnóstico de prueba</a> · <a href="investigacion.html">Leer la investigación</a> · <a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a></p>
"""
    return layout("Inicio", "Observatorio Público de la Región de Murcia: servicios públicos, recursos y desigualdades.", body, "index.html")


OBS_MAP = {
    "salud-esperanza-vida": "esperanza_vida",
    "pobreza-arope": "arope",
    "edu-abandono-temprano": "educacion_abandono",
    "edu-gasto-alumno": "gasto_alumno",
    "edu-idoneidad-15": "idoneidad_15",
    "edu-pisa": "pisa_matematicas",
    "edu-escolarizacion-0-3": "escolarizacion_0_2",
    "pobreza-carencia": "carencia",
    "pobreza-renta-hogar": "renta_hogar",
    "pobreza-baja-intensidad": "baja_intensidad",
    "dependencia-beneficiarios": "dependencia_beneficiarios",
    "dependencia-espera": "dependencia_espera",
    "pobreza-s80-s20": "s80_s20",
    "salud-camas-1000": "camas",
    "salud-medicos-1000": "medicos_hospitalarios",
}

def module_page(key: str, rows: list[dict]) -> str:
    slug, label, desc = MODULES[key]
    items = [row for row in rows if row["ambito"] == key]
    table_rows = []
    pending = []
    for row in items:
        status = row["estado"].strip().lower()
        label_status = STATUS.get(status, row["estado"])
        obs = OBS.get("indicators", {}).get(OBS_MAP.get(row["id"])) or EXTRA.get(OBS_MAP.get(row["id"]))
        if not obs:
            pending.append(row["indicador"])
            continue
        if obs.get("unit") == "años":
            murcia = fmt2(obs["murcia"]) + " años"
            nacional = fmt2(obs["national"]) + " años"
            gap = obs.get("gap_years", 0)
            diferencia = ("+" if gap >= 0 else "−") + fmt2(abs(gap)) + " años"
        elif obs.get("unit") == "euros":
            murcia = fmt_int(obs["murcia"]) + " €"
            nacional = fmt_int(obs["national"]) + " €"
            gap = obs.get("gap_eur", 0)
            diferencia = ("+" if gap >= 0 else "−") + fmt_int(abs(gap)) + " €"
        elif obs.get("unit") == "ratio":
            murcia = fmt2(obs["murcia"])
            nacional = "—" if obs.get("national") is None else fmt2(obs["national"])
            diferencia = "—"
        elif obs.get("unit") == "puntos":
            murcia = fmt1(obs["murcia"]) + " pts"
            nacional = fmt1(obs["national"]) + " pts" + (" (" + obs["national_label"] + ")" if obs.get("national_label") else "")
            gap = obs.get("gap_pp", 0)
            diferencia = ("+" if gap >= 0 else "−") + fmt1(abs(gap)) + " pts"
        elif obs.get("unit") == "personas":
            murcia = fmt_int(obs["murcia"])
            nacional = "—" if obs.get("national") is None else fmt_int(obs["national"])
            diferencia = "—"
        else:
            murcia = fmt1(obs["murcia"]) + (" %" if obs.get("unit") == "%" else "")
            nacional = fmt1(obs["national"]) + (" %" if obs.get("unit") == "%" else "")
            gap = obs.get("gap_pp", obs.get("gap", 0))
            diferencia = ("+" if gap >= 0 else "−") + fmt1(abs(gap)) + (" pp" if obs.get("unit") == "%" else "")
        year = obs.get("year", 2025)
        estado_dato = f"{year} · validado" + (" · último disponible" if obs.get("note") else "")
        table_rows.append(
            f'<tr><td><strong>{esc(row["indicador"])}</strong><details><summary>Definición y límites</summary>'
            f'<p>{esc(row["definicion"])}</p><p class="small">{esc(row["nota"])}</p></details></td>'
            f'<td>{esc(murcia)}</td><td>{esc(nacional)}</td><td>{esc(diferencia)}</td>'
            f'<td><span class="status {esc(status)}">{esc(label_status)}</span><br><span class="small">{esc(estado_dato)}</span></td></tr>'
        )
    cuentas_block = ""
    if key == "Protección social":
        cuentas_block = '<p class="small"><strong>Dependencia:</strong> 53.234 personas con PIA reconocida; 52.829 efectivas; diferencia de 405. No son categorías intercambiables.</p>'
    if key == "Cuentas":
        cuentas_block = '<p class="small"><strong>0 KPI validados, 4 fuentes localizadas:</strong> presupuesto 2023, deuda, contratos 2024 y 2025. Localizado no equivale a validado ni a ejecutado.</p>'
    if key == "Salud":
        cuentas_block = """<div class="kpis">
<div class="kpi"><b>2.585,3 M€</b><span>presupuesto sanitario inicial 2026</span></div>
<div class="kpi"><b>2025</b><span>camas · 2020 médicos</span></div>
</div><p class="small">Presupuesto sanitario inicial de la CARM, no ejecución. Camas: Catálogo Nacional de Hospitales 2025. Médicos: último dato de la CREM, 2020. No se mezclan con 2026.</p>"""
        g = EXTRA["gasto_sanitario_contexto"]
        cuentas_block += f"""<h2>Gasto sanitario público 2022</h2>
<div class="table-wrap"><table><thead><tr><th>Indicador</th><th>Murcia</th><th>España</th><th>Diferencia</th></tr></thead><tbody>
<tr><td>Gasto por habitante</td><td>{fmt_int(g["murcia_eur_hab"])} €</td><td>{fmt_int(g["national_eur_hab"])} €</td><td>+{fmt_int(g["murcia_eur_hab"] - g["national_eur_hab"])} €</td></tr>
<tr><td>Peso sobre el PIB</td><td>{fmt1(g["murcia_pib_pct"])} %</td><td>{fmt1(g["national_pib_pct"])} %</td><td>+{fmt1(g["murcia_pib_pct"] - g["national_pib_pct"])} pp</td></tr>
<tr><td>Gasto consolidado</td><td>{fmt_int(g["murcia_meur"])} M€</td><td>{fmt_int(g["national_meur"])} M€</td><td>—</td></tr>
</tbody></table></div>
<p class="small"><strong>Contexto, no KPI.</strong> Dato {g["year"]} de la EGSP; sector CCAA, no gasto total del SNS ni ejecución de 2025. Fuente: <a href="{esc(g["url"])}" target="_blank" rel="noopener">Informe Anual del SNS 2024, tabla 5-22</a>.</p>"""
    if key == "Cuentas":
        social = BUDGET.get("importes_meur", {})
        social_total = sum(float(social.get(str(p), 0)) for p in (312, 313, 314))
        cuentas_block = '<p class="small"><strong>0 KPI validados, 4 fuentes localizadas:</strong> presupuesto 2023, deuda, contratos 2024 y 2025. Localizado no equivale a validado ni a ejecutado.</p>' + f"""<div class="kpis">
<div class="kpi"><b>{fmt1k(BUDGET['total_meur'])} M€</b><span>presupuesto 2023</span></div>
<div class="kpi"><b>{fmt1(social_total)} M€</b><span>programas sociales 312-314</span></div>
<div class="kpi"><b>{fmt1k(DEBT['deuda_meur_2026'])} M€</b><span>deuda CARM 2026</span></div>
<div class="kpi"><b>{fmt_int(DEBT['deuda_por_habitante_2025'])} €</b><span>deuda/hab. 2025</span></div>
<div class="kpi"><b>{fmt1(DEBT['deuda_pib_2025'])} %</b><span>deuda/PIB 2025</span></div>
</div><p class="small">Presupuesto inicial 2023, no ejecución. Deuda anual de la CARM, no consolidada. Los importes sociales no equivalen a gasto social consolidado.</p>"""
        filas_contratos = []
        for year in ("2023", "2024", "2025"):
            c = CONTRATOS.get(year)
            if not c:
                continue
            filas_contratos.append(
                f'<tr><td>{year}</td><td>{fmt_int(c["rows"])}</td><td>{fmt1k(c["importe_eur"] / 1e6)} M€</td>'
                f'<td>{fmt_int(c["proveedores"])}</td><td>{esc(c["top_proveedor"])}</td>'
                f'<td>{fmt1(c["top_cuota_pct"])} %</td><td><a href="{esc(c["fuente"])}" target="_blank" rel="noopener">CSV</a></td></tr>'
            )
        cuentas_block += f'''<h2 id="contratacion">Contratación menor 2023–2025</h2>
<div class="table-wrap"><table><thead><tr><th>Año</th><th>Contratos</th><th>Importe</th><th>Proveedores</th><th>Principal adjudicatario</th><th>Cuota del primero</th><th>Fuente</th></tr></thead><tbody>{''.join(filas_contratos)}</tbody></table></div>
<p class="small"><strong>Contexto, no indicador de bienestar.</strong> Contratación menor, no el total de contratación. 2023–2025 están completos; 2025 cerrado; 2026 no disponible. La cuota del principal adjudicatario es una alerta descriptiva, no una acusación.</p>'''

    peer_block = ""
    if key == "Protección social":
        peer_names = list(SERIES["arope"]["peers"].keys())
        names = ["Murcia"] + peer_names
        def peer_value(metric: str, name: str):
            if name == "Murcia":
                return SERIES[metric]["murcia"].get("2025")
            return SERIES[metric]["peers"].get(name, {}).get("2025")
        def peer_fmt(metric: str, value):
            if value is None:
                return "—"
            return fmt_int(value) + " €" if metric == "renta" else (fmt1(value) + (" %" if metric in ("arope", "carencia") else ""))
        peer_rows = []
        for name in names:
            cells = "".join(f"<td>{esc(peer_fmt(m, peer_value(m, name)))}</td>" for m in ("arope", "carencia", "renta", "s80_s20"))
            peer_rows.append(f"<tr><td><strong>{esc(name)}</strong></td>{cells}</tr>")
        peer_block = f"""<h2>Comparación con CCAA comparables · 2025</h2>
<div class="table-wrap"><table><thead><tr><th>Territorio</th><th>AROPE</th><th>Carencia material</th><th>Renta por persona</th><th>S80/S20</th></tr></thead><tbody>{''.join(peer_rows)}</tbody></table></div>
<p class="small">Pares elegidos por tamaño y perfil de renta; misma tabla y definición. No es un ranking ni un índice de bienestar.</p>"""

    body = f"""
<section class="hero"><p class="eyebrow">Módulo · {esc(label)}</p><h1>{esc(label)}</h1><p class="lead">{esc(desc)}</p></section>
<div class="notice"><strong>Datos cuando hay fuente validada.</strong> No se muestran filas vacías ni indicadores en revisión: un hueco no se convierte en una cifra.</div>
{cuentas_block}
{peer_block}
<p class="small"><strong>{len(table_rows)} de {len(items)} indicadores con dato validado.</strong></p>
{f'<div class="table-wrap"><table><thead><tr><th>Indicador</th><th>Murcia (último)</th><th>España (último)</th><th>Diferencia</th><th>Estado</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table></div>' if table_rows else '<div class="notice"><strong>Sin datos validados todavía.</strong> No se publica una tabla vacía ni se rellena con estimaciones.</div>'}
{f'<p class="small"><strong>{len(pending)} indicadores en revisión</strong> no se muestran hasta validar fuente, definición y comparabilidad.</p>' if pending else ''}
<p class="small"><a href="index.html">Volver al inicio</a> · <a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a></p>
"""
    return layout(label, desc, body, slug)


def method_page() -> str:
    body = """
<section class="hero"><p class="eyebrow">Método · antes que los datos</p><h1>Qué entra, qué no y cómo se lee.</h1><p class="lead">La credibilidad del observatorio depende de que cada cifra pueda comprobarse y de que los huecos se vean.</p></section>
<div class="notice"><strong>Regla de entrada:</strong> un indicador solo se publica si tiene fuente oficial, definición estable, serie histórica y comparación territorial válida. Si falta uno, queda como “sin datos suficientes”.</div>
<div class="grid">
<div class="card"><h2>1. Fuente</h2><p>Organismo, URL, fecha del dato, fecha de captura y hash del archivo original.</p></div>
<div class="card"><h2>2. Comparación</h2><p>Misma definición, misma unidad y mismo periodo. Murcia frente a España y comunidades comparables.</p></div>
<div class="card"><h2>3. Evolución</h2><p>Serie de cinco años cuando exista. No se extrapolan huecos ni se mezclan ejercicios.</p></div>
<div class="card"><h2>4. Población</h2><p>Cuántas personas afecta y con qué denominador. Una tasa sin denominador no es un dato.</p></div>
<div class="card"><h2>5. Responsabilidad</h2><p>Qué administración tiene competencia. No se atribuye al gobierno de turno lo que depende de otra escala.</p></div>
<div class="card"><h2>6. Límites</h2><p>Dato ausente, retraso, cambio de metodología y cualquier duda quedan visibles.</p></div>
</div>
<h2>Categorías de lectura</h2>
<ul><li><strong>Déficit persistente:</strong> resultado desfavorable mantenido.</li><li><strong>Deterioro:</strong> empeoramiento respecto a la evolución anterior.</li><li><strong>Brecha territorial:</strong> diferencias dentro de Murcia.</li><li><strong>Cobertura insuficiente:</strong> necesidad no atendida.</li><li><strong>Falta de información:</strong> no hay datos suficientes.</li></ul>
<p><strong>No hay índice global de Murcia.</strong> Pobreza, espera sanitaria, abandono educativo y dependencia no son magnitudes intercambiables.</p>
"""
    return layout("Método", "Método y límites del observatorio regional.", body, "metodo.html")


def sources_page() -> str:
    model = json.loads(MODEL.read_text(encoding="utf-8"))["indicators"]
    public_model = [r for r in model if r.get("estado") == "validado"]
    source_rows = "".join(
        f'<tr><td><code>{esc(r["id"])}</code></td><td>{esc(r["indicador"])}</td>'
        f'<td>{esc(r["ambito"])}</td><td>{esc(r["fuente"])}</td><td>{esc(r["unidad"])}</td>'
        f'<td><span class="status validado">Publicable</span></td>'
        f'<td>{f'<a href="{esc(r["source_url"])}" target="_blank" rel="noopener">fuente ↗</a>' if r.get("source_url") else "—"}</td></tr>'
        for r in public_model
    )
    valid = sum(1 for r in model if r.get("estado") == "validado")
    body = f"""
<section class="hero"><p class="eyebrow">Fuentes · S0</p><h1>Qué responde y qué bloquea.</h1><p class="lead">Pruebas realizadas desde el servidor el 30-nov-2026. No se usa un bypass de antibot.</p></section>
<div class="notice"><strong>Registro público:</strong> {valid} indicadores publicables de {len(model)}. Los {len(model)-valid} restantes siguen en revisión y no se publican como datos.</div>
<h2>Estado de acceso</h2>
<div class="table-wrap"><table><thead><tr><th>Fuente</th><th>Estado</th><th>Uso previsto</th></tr></thead><tbody>
<tr><td>datosabiertos.regiondemurcia.es</td><td>200 · CKAN</td><td>Presupuesto, salud y contratos</td></tr>
<tr><td>datosabiertos.carm.es · contratos menores 2023–2025</td><td>200 · CSV</td><td>Contratación menor; 2025 completo</td></tr>
<tr><td>sanidad.gob.es · CNH 2025</td><td>200 · XLSX</td><td>Camas hospitalarias</td></tr>
<tr><td>econet.carm.es · consultas por áreas</td><td>200 · XLS</td><td>Actividad sanitaria</td></tr>
<tr><td>www.carm.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>transparencia.carm.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>www.murciasalud.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>www.asambleamurcia.es</td><td>400</td><td>Manual o fase 2</td></tr>
</tbody></table></div>
<p class="small">Un 403 o un captcha no se convierte en “fuente muerta”: se documenta y se busca una vía oficial alternativa.</p>
<h2>Registro de indicadores</h2>
<div class="table-wrap"><table><thead><tr><th>ID</th><th>Indicador</th><th>Módulo</th><th>Fuente</th><th>Unidad</th><th>Estado</th><th>Enlace</th></tr></thead><tbody>{source_rows}</tbody></table></div>
<p class="small">Modelo: <code>data/indicadores_model.json</code>. El estado del indicador no es el estado de la fuente: una fuente puede responder 200 y el indicador seguir pendiente de definición o comparabilidad.</p>
"""
    return layout("Fuentes", "Fuentes y estado de acceso del observatorio.", body, "fuentes.html")


def corrections_page() -> str:
    body = """
<section class="hero"><p class="eyebrow">Correcciones</p><h1>Si un dato está mal, se corrige y se dice.</h1></section>
<p>Esta beta no presenta cifras cerradas. Cada corrección tendrá fecha, dato anterior, dato nuevo, fuente y explicación.</p>
<div class="card"><h2>Canal</h2><p>Las correcciones se enviarán desde la página de contacto del ecosistema y quedarán registradas aquí.</p></div>
<p class="small">No se borra una corrección: se conserva el rastro.</p>
"""
    return layout("Correcciones", "Política de correcciones del observatorio.", body, "correcciones.html")


def investigacion_page() -> str:
    body = """
<section class="hero"><p class="eyebrow">Beta pública · investigación en revisión</p><h1>La brecha de renta que no se cierra.</h1><p class="lead">Murcia no es la comunidad más desigual. Es una de las que tiene la renta media más baja y una pobreza persistente por encima de España. Esa combinación es la historia.</p></section>
<div class="notice"><strong>Beta pública noindex.</strong> Sin conclusiones definitivas. Los datos son de 2025; la serie, 2021–2025.</div>

<h2>El dato que ordena la historia</h2>
<p>En 2025, la renta neta media por persona en Murcia fue de <strong>12.554 €</strong>. La media española fue de <strong>15.620 €</strong>: <strong>3.066 € menos</strong>, un <strong>19,6 %</strong> por debajo. Entre las 19 comunidades y ciudades autónomas, Murcia ocupa la última posición en este indicador.</p>
<p>No es una foto aislada. En 2021 la renta murciana era de 9.931 € frente a 12.269 € de España. La distancia relativa no se cerró: pasó de unos 2.338 € a 3.066 €. Murcia crece, pero no alcanza.</p>

<h2>La pobreza no es solo una consecuencia mecánica</h2>
<p>La tasa AROPE —riesgo de pobreza o exclusión social— fue del <strong>32,8 %</strong> en Murcia y del <strong>25,5 %</strong> en España. Son <strong>7,3 puntos</strong> de diferencia. La carencia material y social afectó al <strong>19,1 %</strong> de la población murciana, frente al <strong>15,4 %</strong> nacional.</p>
<p>La serie no es lineal. El AROPE bajó de 34,7 % en 2021 a 32,8 % en 2025, pero con subidas y bajadas intermedias. La carencia tuvo un punto anómalo en 2022. No se puede presentar una mejora continua que los datos no muestran.</p>

<h2>Murcia no destaca por desigualdad interna</h2>
<p>El indicador S80/S20 —cuántas veces más renta tiene el quintil superior que el inferior— fue de <strong>5,1</strong> en Murcia y <strong>5,2</strong> en España. Está en la media. La historia no es “Murcia es la más desigual”, sino <strong>renta baja y pobreza alta</strong>.</p>
<p>Esa distinción importa. Permite formular preguntas concretas: qué pasa con los salarios, el empleo, las prestaciones y el coste de la vida; no solo con el reparto interno.</p>

<h2>La salud no cierra la brecha</h2>
<p>La esperanza de vida al nacer fue de <strong>83,35 años</strong> en Murcia y <strong>84,05</strong> en España. Está por debajo de la media nacional y en la parte baja de la tabla, pero no es la peor. La sanidad no compensa por sí sola la pérdida de renta y protección social.</p>

<h2>Qué muestran los recursos</h2>
<p>El presupuesto de gastos de la CARM de 2023 fue de <strong>5.926,4 M€</strong>. Sanidad y educación concentraron el <strong>62,1 %</strong>. Los programas de mayores, discapacidad, pensiones y desempleo sumaron <strong>546,4 M€</strong>, un <strong>9,2 %</strong> del total.</p>
<p>La deuda anual de la CARM fue de <strong>14.168,4 M€</strong> en 2026 y <strong>8.740 € por habitante</strong> en 2025. La deuda/PIB se situó en <strong>31,2 %</strong> en 2025. Son datos de margen fiscal, no de bienestar.</p>
<p>No se puede concluir con esto que “Murcia gasta poco” en política social: falta gasto consolidado, ejecución, población y comparación con comunidades similares. Lo que sí se puede decir es que el problema de renta no se explica solo por el tamaño del presupuesto.</p>

<h2>Tres hipótesis, no tres conclusiones</h2>
<ul>
<li><strong>Mercado laboral y salarios:</strong> una estructura de empleo con salarios bajos y temporalidad puede mantener la renta por debajo de la media. Es una hipótesis; exige datos de salarios, afiliación y composición sectorial.</li>
<li><strong>Cobertura social:</strong> prestaciones, dependencia y servicios sociales pueden no compensar la pérdida de ingresos. Es una hipótesis; exige ejecución y cobertura efectiva.</li>
<li><strong>Coste de vida y vivienda:</strong> una renta baja con costes crecientes deja menos margen. Es una hipótesis; exige comparar precios y esfuerzo de acceso.</li>
</ul>
<p>Ninguna de las tres se puede declarar causa única con los datos de esta página.</p>

<h2>Quién responde</h2>
<p>La renta de los hogares depende de salarios, empleo, prestaciones estatales, servicios autonómicos y mercado de la vivienda. La competencia no está en un solo nivel. Decir “es culpa de la CARM” o “es culpa de Madrid” sin separar competencias es sustituir el análisis por la consigna.</p>
<p>La pregunta correcta es qué parte de la brecha depende de cada administración y qué margen real tiene. Eso exige datos de ejecución y de cobertura que todavía no están cerrados.</p>

<h2>Límites</h2>
<ul>
<li>Datos INE de 2025; no una serie definitiva.</li>
<li>19 unidades incluyen Ceuta y Melilla.</li>
<li>Sin ajuste por inflación ni paridad de poder adquisitivo.</li>
<li>Presupuesto inicial 2023, no ejecución.</li>
<li>Deuda CARM, no consolidada con todas las administraciones.</li>
<li>Comparación descriptiva; no causal ni de atribución política.</li>
</ul>

<h2>Fuentes</h2>
<ul>
<li><a href="https://www.ine.es/jaxiT3/Tabla.htm?t=29288">INE · AROPE, tabla 29288</a></li>
<li><a href="https://www.ine.es/jaxiT3/Tabla.htm?t=68033">INE · Carencia material, tabla 68033</a></li>
<li><a href="https://www.ine.es/jaxiT3/Tabla.htm?t=49145">INE · Renta media, tabla 49145</a></li>
<li><a href="https://www.ine.es/jaxiT3/Tabla.htm?t=76846">INE · S80/S20, tabla 76846</a></li>
<li><a href="https://www.ine.es/jaxiT3/Tabla.htm?t=67234">INE · Esperanza de vida, tabla 67234</a></li>
<li><a href="https://datosabiertos.carm.es/odata/Hacienda/PresupuestoGastos2023.csv">CARM · Presupuesto de gastos 2023</a></li>
<li><a href="https://datosabiertos.carm.es/odata/Economia/be1309_deuda.csv">CARM · Deuda anual</a></li>
<li><a href="https://datosabiertos.carm.es/odata/transparencia/ECONO_DeudaAnual_importe_habitante.csv">CARM · Deuda por habitante</a></li>
</ul>
<p class="small">Beta pública noindex. Datos en revisión. <a href="diagnostico.html">Volver al diagnóstico</a> · <a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a></p>
"""
    return layout("Investigación", "La brecha de renta y pobreza en Murcia: lectura descriptiva y límites.", body, "investigacion.html")

def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def table(rows: list[dict], columns: list[tuple[str, str]]) -> str:
    head = "".join(f"<th>{html.escape(label)}</th>" for _, label in columns)
    def cell(row: dict, key: str) -> str:
        value = row.get(key) or ""
        if key.endswith("_url") and value:
            return f'<a href="{html.escape(value, quote=True)}" target="_blank" rel="noopener">fuente ↗</a>'
        return html.escape(str(value or "—"))
    body = "".join("<tr>" + "".join(f"<td>{cell(row, key)}</td>" for key, _ in columns) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def hemi_legend(rows: list[dict]) -> str:
    order = {"PSOE":0,"Podemos":1,"Mixto":2,"VOX":3,"PP":4}
    ordered = sorted(rows, key=lambda r: order.get(r.get("grupo"), 99))
    parts = []
    for row in ordered:
        label = row.get("grupo") or "?"
        seats = row.get("escaños") or "0"
        color = row.get("color") or "#64748b"
        parts.append(f'<span><i style="background:{html.escape(color)}"></i>{html.escape(label)} <b>{html.escape(str(seats))}</b></span>')
    return '<div class="hemi-legend" aria-label="Composición por grupo">' + ''.join(parts) + '</div>'

def hemi_regional_svg(rows: list[dict]) -> str:
    order = {"PSOE":0,"Podemos":1,"Mixto":2,"VOX":3,"PP":4}
    rows = sorted(rows, key=lambda r: order.get(r.get("grupo"), 99))
    seats = []
    for row in rows:
        for _ in range(int(row.get("escaños") or 0)):
            seats.append((row.get("grupo") or "?", row.get("color") or "#64748b"))
    total = len(seats)
    cx, cy, radius = 180.0, 184.0, 145.0
    parts=[f'<svg class="hemi" viewBox="0 0 360 205" role="img" aria-label="Composición actual de la Asamblea Regional: {total} escaños en bloques contiguos">']
    for i,(party,color) in enumerate(seats):
        ang = 3.141592653589793 - (i + 0.5) * 3.141592653589793 / max(total,1)
        x = cx + radius * __import__("math").cos(ang)
        y = cy - radius * __import__("math").sin(ang)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.1" fill="{color}" stroke="#fff" stroke-width=".7"><title>{html.escape(party)}</title></circle>')
    parts.append('</svg>')
    return ''.join(parts)


def asamblea_page() -> str:
    comp = read_csv(ASAMBLEA["composicion"])
    dip = read_csv(ASAMBLEA["diputados"])
    inv = read_csv(ASAMBLEA["inventario"])
    ini = read_csv(ASAMBLEA["iniciativas"])
    com = read_csv(ASAMBLEA["comisiones"])
    asi = read_csv(ASAMBLEA["asistencia"])
    total = sum(int(row.get("escaños") or 0) for row in comp)
    majority = total // 2 + 1
    groups = []
    for row in sorted(comp, key=lambda r: -int(r.get("escaños") or 0)):
        n = int(row.get("escaños") or 0)
        groups.append({**row, "cuota": f"{(n / total * 100):.1f}".replace(".", ",") + " %", "bar": f"{(n / total * 100):.1f}"})
    def count(tipo, elemento=None):
        return sum(int(row.get("unidades") or 0) for row in inv if row.get("tipo") == tipo and (elemento is None or row.get("elemento") == elemento))
    plenos = next((row for row in inv if row.get("tipo") == "Actas" and row.get("elemento") == "Pleno"), {})
    agenda = [row for row in inv if row.get("tipo") == "Agenda"]
    months = {"ene":1,"feb":2,"mar":3,"abr":4,"may":5,"jun":6,"jul":7,"ago":8,"sep":9,"oct":10,"nov":11,"dic":12}
    today = dt.date.today()
    def agenda_meta(note: str):
        m = re.search(r"(\d{2})-([a-z]{3})-(\d{4})", note or "", re.I)
        if not m:
            return None, "sin fecha"
        try:
            d = dt.date(int(m.group(3)), months[m.group(2).lower()], int(m.group(1)))
        except (KeyError, ValueError):
            return None, "fecha no válida"
        return d, ("celebrada" if d < today else "próxima" if d > today else "hoy")
    agenda_html = ""
    for row in agenda:
        d, status = agenda_meta(row.get("nota", ""))
        cls = "next" if status in ("próxima", "hoy") else "done"
        label = {"próxima": "Próxima", "hoy": "Hoy", "celebrada": "Celebrada"}.get(status, status)
        agenda_html += f'<div class="agenda-item {cls}"><time>{esc(row.get("nota", ""))}</time><div><b>{esc(row.get("elemento", ""))}</b><span class="chip {cls}">{esc(label)}</span></div></div>'
    if not agenda_html:
        agenda_html = '<p class="muted">Sin agenda cargada.</p>'
    comp_html = ('<p class="muted">Sin composición cargada.</p>' if not comp else
        '<p class="small">45 escaños · fuente: <a href="https://www.asambleamurcia.es/diputados?leg=11">Asamblea Regional</a> · 30-nov-2026.</p>'
        '<div class="hemi-wrap">' + hemi_regional_svg(comp) + '</div>' + hemi_legend(comp) +
        f'<div class="kpis"><div class="kpi"><b>{total}</b><span>escaños</span></div><div class="kpi"><b>{majority}</b><span>mayoría</span></div><div class="kpi"><b>{len(comp)}</b><span>grupos</span></div><div class="kpi"><b>{sum(int(r.get("escaños") or 0) for r in comp if r.get("grupo") in ("PP", "VOX"))}</b><span>PP + VOX</span></div></div>' +
        '<p class="small"><strong>Mayoría: 23 de 45 escaños.</strong> No se dibuja una línea de mayoría: en un hemiciclo no funciona como frontera izquierda/derecha. Los bloques van de izquierda a derecha como PSOE · Podemos · Mixto · VOX · PP. La aritmética no es una coalición.</p>' +
        table(groups, [("grupo", "Grupo"), ("escaños", "Escaños"), ("cuota", "Cuota"),]) +
        ''.join(f'<div class="bar" aria-label="{esc(r["grupo"])}: {r["cuota"]}"><i style="width:{r["bar"]}%;background:{esc(r["color"])}"></i></div>' for r in groups))
    activity = [
        {**row, "estado": "actividad registrada"} for row in inv if row.get("tipo") in ("Actas", "Acuerdos")
    ]
    body = f"""
<section class="hero"><p class="eyebrow">Murcia · observación de la vida política</p><h1>La Asamblea, a la vista.</h1><p class="lead">Monitor de la Asamblea Regional: composición, agenda, actas y actividad documentada. No es una encuesta, no es una proyección electoral y no atribuye intenciones.</p></section>
<div class="notice"><strong>Monitor en construcción.</strong> La composición y el inventario están cargados. Hay <strong>5 acuerdos oficiales</strong> cargados a mano; las comisiones, la asistencia y los costes siguen sin datos. La web pública responde, pero no ofrece una API estable; no se rellena con prensa ni estimaciones.</div>
<div class="kpis">
<div class="kpi"><b>{total}</b><span>escaños</span></div>
<div class="kpi"><b>{majority}</b><span>mayoría</span></div>
<div class="kpi"><b>{count("Actas")}</b><span>actas (144 Pleno + 63 comisiones)</span></div>
<div class="kpi"><b>{count("Acuerdos")}</b><span>acuerdos (5 + 102 + 89)</span></div>
<div class="kpi"><b>{len(dip)}</b><span>diputados</span></div>
</div>
<p class="small"><strong>Cómo se construyen:</strong> 207 actas = 144 de Pleno + 63 de comisiones; 196 acuerdos = 5 de Diputación Permanente + 102 de Junta de Portavoces + 89 de Mesa. Son inventarios documentales, no decisiones ejecutadas.</p>
<h2>Próxima actividad</h2>
<div class="agenda">{agenda_html}</div>
<h2>Composición actual</h2>
{comp_html}
<h2>Qué se puede observar</h2>
<div class="grid">
<div class="card"><h2>Actividad</h2><p>Plenos, comisiones, proposiciones y acuerdos. Lo que se debate y lo que se aprueba.</p></div>
<div class="card"><h2>Decisión</h2><p>Quién vota qué, con qué resultado y con qué documento oficial. Sin documento no hay ficha.</p></div>
<div class="card"><h2>Dinero</h2><p>Coste de una decisión cuando exista documento presupuestario. Si no, “sin costear”.</p></div>
<div class="card"><h2>Asistencia</h2><p>Presencia en órganos y sesiones, solo si el acta la documenta. No se deduce del hemiciclo.</p></div>
</div>
<h2>Actividad registrada</h2>
{f'<p class="muted">Sin inventario.</p>' if not activity else table(activity, [("tipo","Tipo"),("elemento","Elemento"),("unidades","Unidades"),("nota","Detalle"),("fuente_url","Fuente")])}
<details><summary>Ver nómina de diputados ({len(dip)})</summary>{f'<p class="muted">Sin nómina cargada.</p>' if not dip else table(dip, [("nombre","Nombre"),("grupo","Grupo"),("fuente_url","Fuente")])}</details>
<h2>Decisiones e iniciativas</h2>
{f'<div class="notice"><strong>Sin filas cargadas.</strong> No hay decisiones, resultados ni costes verificados en esta página. Se incorporarán solo desde actas o documentos oficiales. El contrato está en <code>data/asamblea_schema.json</code>.</div>' if not ini else table(ini, [("fecha","Fecha"),("tipo","Tipo"),("organo","Órgano"),("titulo","Título"),("proponente","Proponente"),("materia","Materia"),("administracion","Administración"),("estado","Estado"),("resultado","Resultado"),("ejecucion","Ejecución")])}
<h2>Comisiones</h2>
{f'<p class="muted">Sin comisiones cargadas.</p>' if not com else table(com, [("fecha","Fecha"),("comision","Comisión"),("orden","Orden del día"),("decisiones","Decisiones"),("asistentes","Asistentes"),("fuente_url","Fuente")])}
<h2>Asistencia</h2>
{f'<p class="muted">Sin asistencia cargada. No se infiere del hemiciclo.</p>' if not asi else table(asi, [("fecha","Fecha"),("organo","Órgano"),("miembro","Miembro"),("grupo","Grupo"),("asistencia","Asistencia"),("fuente_url","Fuente")])}
<div class="notice"><strong>Límite:</strong> la Asamblea no ofrece hoy una vía automática estable desde el servidor. El monitor distingue lo que está cargado de lo que falta y no convierte un hueco en una conclusión.</div>
<p class="small"><a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a> · <a href="diagnostico.html">Diagnóstico</a> · <a href="https://www.asambleamurcia.es/diputados?leg=11">Asamblea Regional</a></p>
"""
    return layout("Vida política", "Monitor de composición, agenda, actas y actividad de la Asamblea Regional de Murcia.", body, "asamblea.html")


def monitor_page() -> str:
    groups = read_csv(ASAMBLEA["composicion"])
    total = sum(int(r.get("escaños") or 0) for r in groups)
    majority = total // 2 + 1
    social = BUDGET.get("importes_meur", {})
    social_total = sum(float(social.get(str(p), 0)) for p in (312, 313, 314))
    a = OBS["indicators"]
    x = EXTRA
    body = f"""
<section class="hero"><p class="eyebrow">Beta pública · monitor en revisión</p><h1>La región en cuatro capas.</h1><p class="lead">Vida política, condiciones de vida, dinero público y aportaciones. Cada dato lleva año, fuente y estado. No hay índice global ni atribución política.</p></section>
<div class="notice"><strong>Beta pública noindex.</strong> Los huecos se muestran como huecos. Las aportaciones están en preparación: no hay cifras hasta fijar la definición y la fuente.</div>

<div class="kpis">
<div class="kpi"><b>{total}</b><span>escaños</span></div>
<div class="kpi"><b>{fmt1(a['arope']['murcia'])} %</b><span>AROPE 2025</span></div>
<div class="kpi"><b>{fmt_int(x['renta_hogar']['murcia'])} €</b><span>renta/hogar 2025</span></div>
<div class="kpi"><b>{fmt1k(BUDGET['total_meur'])} M€</b><span>presupuesto 2023</span></div>
<div class="kpi"><b>{fmt1k(DEBT['deuda_meur_2026'])} M€</b><span>deuda 2026</span></div>
</div>

<h2>Diales de situación</h2>
<div class="gauges">
<div class="gauge"><div class="g-label">AROPE</div>{gauge_svg('Riesgo de pobreza o exclusión', a['arope']['murcia'], 0, 50, a['arope']['national'], '%', '#0b5cad')}<div class="g-ref">Referencia España: {fmt1(a['arope']['national'])} %</div></div>
<div class="gauge"><div class="g-label">Carencia material</div>{gauge_svg('Carencia material y social', a['carencia']['murcia'], 0, 50, a['carencia']['national'], '%', '#0b5cad')}<div class="g-ref">Referencia España: {fmt1(a['carencia']['national'])} %</div></div>
<div class="gauge"><div class="g-label">Abandono educativo</div>{gauge_svg('Abandono temprano', x['educacion_abandono']['murcia'], 0, 50, x['educacion_abandono']['national'], '%', '#b45309')}<div class="g-ref">Referencia España: {fmt1(x['educacion_abandono']['national'])} %</div></div>
<div class="gauge"><div class="g-label">Idoneidad a los 15</div>{gauge_svg('Idoneidad a los 15 años', x['idoneidad_15']['murcia'], 0, 100, x['idoneidad_15']['national'], '%', '#166534')}<div class="g-ref">Referencia España: {fmt1(x['idoneidad_15']['national'])} %</div></div>
<div class="gauge"><div class="g-label">PISA · Matemáticas</div>{gauge_svg('PISA matemáticas', x['pisa_matematicas']['murcia'], 300, 600, x['pisa_matematicas']['national'], 'pts', '#7c3aed')}<div class="g-ref">Referencia UE: {fmt1(x['pisa_matematicas']['national'])} pts</div></div>
<div class="gauge"><div class="g-label">Esperanza de vida</div>{gauge_svg('Esperanza de vida al nacer', a['esperanza_vida']['murcia'], 75, 90, a['esperanza_vida']['national'], 'años', '#0f766e')}<div class="g-ref">Referencia España: {fmt2(a['esperanza_vida']['national'])} años</div></div>
<div class="gauge"><div class="g-label">Deuda / PIB</div>{gauge_svg('Deuda CARM sobre PIB', DEBT['deuda_pib_2025'], 0, 60, None, '%', '#be123c')}<div class="g-ref">Sin objetivo: escala fija 0–60.</div></div>
</div>
<p class="small">Los diales usan escalas fijas y una marca de referencia. No son objetivos políticos ni notas: solo ayudan a leer la distancia. La deuda/PIB no tiene un umbral de “bueno” o “malo” implícito.</p>

<h2 id="politica">1. Vida política</h2>
<div class="grid">
<div class="card"><h2>Asamblea Regional</h2><p>{total} escaños · mayoría {majority} · {len(groups)} grupos.</p><div class="hemi-wrap">{hemi_regional_svg(groups)}</div>{hemi_legend(groups)}<p class="small"><a href="asamblea.html">Abrir monitor de vida política →</a></p></div>
<div class="card"><h2>Actividad registrada</h2><p><strong>207</strong> actas (144 Pleno + 63 comisiones) · <strong>196</strong> acuerdos (5 Diputación + 102 Junta + 89 Mesa).</p><p class="small">Decisiones, costes y asistencia: pendientes de acta. Acuerdos cargados a mano; la web no ofrece una API estable.</p><p class="small"><a href="asamblea.html">Ver agenda y composición →</a></p></div>
</div>

<h2 id="ciudadania">2. Vida de los ciudadanos</h2>
<div class="kpis">
<div class="kpi"><b>{fmt1(a['arope']['murcia'])} %</b><span>AROPE · España {fmt1(a['arope']['national'])} %</span></div>
<div class="kpi"><b>{fmt1(a['carencia']['murcia'])} %</b><span>carencia · España {fmt1(a['carencia']['national'])} %</span></div>
<div class="kpi"><b>{fmt_int(x['renta_hogar']['murcia'])} €</b><span>renta/hogar · España {fmt_int(x['renta_hogar']['national'])} €</span></div>
<div class="kpi"><b>{fmt1(x['educacion_abandono']['murcia'])} %</b><span>abandono · España {fmt1(x['educacion_abandono']['national'])} %</span></div>
<div class="kpi"><b>{fmt2(a['esperanza_vida']['murcia'])}</b><span>esperanza de vida · España {fmt2(a['esperanza_vida']['national'])}</span></div>
</div>
<div class="grid">
<div class="card"><h2>AROPE 2021–2025</h2>{line_svg('Riesgo de pobreza o exclusión · %', {'Murcia':SERIES['arope']['murcia'],'España':SERIES['arope']['national']}, {'Murcia':'#0b5cad','España':'#be123c'}, '% de población')}</div>
<div class="card"><h2>Renta por persona 2021–2025</h2>{line_svg('Renta neta media por persona · €', {'Murcia':SERIES['renta']['murcia'],'España':SERIES['renta']['national']}, {'Murcia':'#0b5cad','España':'#be123c'}, 'euros corrientes')}</div>
</div>
<p class="small">La renta del KPI es <strong>por hogar</strong>; la serie es <strong>por persona</strong>. No se mezclan. <a href="proteccion-social.html">Ver tabla completa →</a></p>
<p class="small"><a href="municipios.html"><strong>Ver el mapa municipal de población →</strong></a></p>

<h2 id="dinero">3. Dinero público</h2>
<div class="kpis">
<div class="kpi"><b>{fmt1k(BUDGET['total_meur'])} M€</b><span>presupuesto inicial 2023</span></div>
<div class="kpi"><b>{fmt1(social_total)} M€</b><span>programas sociales 312–314</span></div>
<div class="kpi"><b>{fmt1k(DEBT['deuda_meur_2026'])} M€</b><span>deuda CARM 2026</span></div>
<div class="kpi"><b>{fmt_int(DEBT['deuda_por_habitante_2025'])} €</b><span>deuda/habitante 2025</span></div>
<div class="kpi"><b>{fmt1(DEBT['deuda_pib_2025'])} %</b><span>deuda/PIB 2025</span></div>
</div>
<div class="grid"><div class="card"><h2>Presupuesto por programas</h2>{budget_svg()}<p class="small">Presupuesto inicial 2023, no ejecución. Total {fmt1k(BUDGET['total_meur'])} M€.</p></div>
<div class="card"><h2>Cómo leerlo</h2><p>Presupuesto y deuda son capas distintas. Los programas sociales no equivalen a gasto social consolidado. La ejecución y los contratos siguen pendientes.</p><p class="small"><a href="cuentas.html">Abrir módulo de cuentas →</a></p></div></div>

<h2 id="aportaciones">4. Aportaciones que llegan a la región</h2>
<div class="notice"><strong>En preparación.</strong> No se publica una cifra hasta separar financiación autonómica del Estado, fondos europeos, inversión estatal directa y transferencias finalistas. “Aportación” no es lo mismo que “balance fiscal”.</div>
<div class="grid">
<div class="card"><h2>Qué mediremos</h2><p>Entregas a cuenta y liquidación; fondos UE comprometidos y ejecutados; inversión estatal directa; peso sobre ingresos y por habitante.</p></div>
<div class="card"><h2>Fuente localizada</h2><p><a href="https://datosabiertos.carm.es/odata/Hacienda/PresupuestoIngresos2023.csv">Presupuesto de ingresos 2023 de la CARM</a>: permite separar capítulos 4 y 7, pero es presupuesto inicial, no dinero ejecutado.</p><p class="small">Falta normalizar conceptos, evitar dobles conteos y separar Estado, UE y transferencias finalistas.</p></div>
<div class="card"><h2>Qué no haremos</h2><p>Un “balance fiscal” sin metodología, ni sumar comprometido con pagado, ni atribuir intención política.</p></div>
</div>

<h2>Límites del monitor</h2>
<ul><li>No es un índice de bienestar ni un ranking de gobiernos.</li><li>Los años y definiciones no se mezclan.</li><li>Los datos bloqueados se marcan; no se rellenan con prensa.</li><li>La vida política se documenta con actas; no se infiere del hemiciclo.</li></ul>
<p class="small">Fuentes y método: <a href="fuentes.html">Fuentes</a> · <a href="metodo.html">Método</a> · <a href="correcciones.html">Correcciones</a></p>
"""
    return layout("Monitor", "Monitor de vida política, condiciones de vida, dinero público y aportaciones de la Región de Murcia.", body, "monitor.html")

def _rdp(points: list[tuple[float, float]], eps: float) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    x1, y1 = points[0]; x2, y2 = points[-1]
    dx, dy = x2 - x1, y2 - y1
    den = math.hypot(dx, dy)
    best = 0.0; idx = 0
    for i in range(1, len(points) - 1):
        x0, y0 = points[i]
        d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / den if den else math.hypot(x0 - x1, y0 - y1)
        if d > best:
            best, idx = d, i
    if best > eps:
        return _rdp(points[:idx + 1], eps)[:-1] + _rdp(points[idx:], eps)
    return [points[0], points[-1]]


def _geo_parts(geom: dict) -> list[list[list[tuple[float, float]]]]:
    if geom.get("type") == "Polygon":
        return [geom.get("coordinates", [])]
    if geom.get("type") == "MultiPolygon":
        return geom.get("coordinates", [])
    return []


def _municipios_svg() -> tuple[str, list[tuple[int, int, int, int, int]]]:
    geoms = [p for f in MUNI_GEO.get("features", []) for p in _geo_parts(f.get("geometry") or {})]
    coords = [pt for poly in geoms for ring in poly[:1] for pt in ring]
    parts = []
    lons = [p[0] for p in coords]; lats = [p[1] for p in coords]
    minx, maxx, miny, maxy = min(lons), max(lons), min(lats), max(lats)
    W, H, pad = 800, 520, 24
    sx = (W - 2 * pad) / (maxx - minx or 1); sy = (H - 2 * pad) / (maxy - miny or 1)
    s = min(sx, sy)
    ox = (W - (maxx - minx) * s) / 2; oy = (H - (maxy - miny) * s) / 2
    def xy(lon, lat):
        return (ox + (lon - minx) * s, oy + (maxy - lat) * s)
    values = sorted(row["pob_2025"] for row in MUNICIPIOS if row.get("pob_2025") is not None)
    cuts = [values[int(len(values) * q)] for q in (0.2, 0.4, 0.6, 0.8)] if values else [0, 0, 0, 0]
    colors = ["#dff5f2", "#a9ded7", "#69c1b9", "#2d9b94", "#0b5cad"]
    info = {}
    for f in MUNI_GEO.get("features", []):
        props = f.get("properties") or {}; code = str(props.get("id") or ""); name = props.get("name") or ""
        row = next((r for r in MUNICIPIOS if r.get("code") == code), None)
        pob = row.get("pob_2025") if row else None
        bucket = bisect.bisect_right(cuts, pob) if pob is not None else -1
        color = colors[max(0, min(4, bucket))] if bucket >= 0 else "#e2e8f0"
        info[code] = (name, pob, color)
        paths = []
        for poly in _geo_parts(f.get("geometry") or {}):
            for ring in poly[:1]:
                pts = _rdp([xy(*pt[:2]) for pt in ring], 1.4)
                if len(pts) < 3: continue
                paths.append("M" + "L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + "Z")
        if paths:
            title = f"{name} · {pob:,} hab. (2025)".replace(",", ".")
            parts.append(f'<path data-code="{esc(code)}" d="{" ".join(paths)}" fill="{color}"><title>{esc(title)}</title></path>')
    legend = ''.join(f'<span><i style="background:{c}"></i>{lab}</span>' for c, lab in zip(colors, ["< %s" % f"{cuts[0]:,}".replace(",", "."), f"{cuts[0]:,}–{cuts[1]:,}".replace(",", "."), f"{cuts[1]:,}–{cuts[2]:,}".replace(",", "."), f"{cuts[2]:,}–{cuts[3]:,}".replace(",", "."), "≥ %s" % f"{cuts[3]:,}".replace(",", ".")]))
    svg = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Mapa municipal de la Región de Murcia por población"><rect width="100%" height="100%" fill="#f8fbfb"/>{"".join(parts)}</svg>'
    return svg, legend


def growth_svg(rows: list[dict], title: str, color: str, negative: bool = False) -> str:
    rows = rows[:10]
    W, H = 760, 38 + 30 * len(rows)
    left, right, top, row = 214, 78, 34, 30
    mx = max((abs(r["var"] or 0) for r in rows), default=1) or 1
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}"><rect width="100%" height="100%" fill="#fff"/>',
             f'<text x="12" y="22" font-family="system-ui" font-size="14" font-weight="700" fill="#172033">{esc(title)}</text>']
    for i, r in enumerate(rows):
        y = top + i * row; val = r.get("var") or 0; width = (W-left-right) * abs(val) / mx
        x = left
        width = max(3, width)
        parts.append(f'<text x="{left-9}" y="{y+14}" text-anchor="end" font-family="system-ui" font-size="11" fill="#334155">{esc(r["name"])}</text>')
        parts.append(f'<rect x="{x}" y="{y}" width="{width:.1f}" height="16" fill="{color}" rx="2"/>')
        label = ("+" if val >= 0 else "−") + f"{abs(val):.1f} %".replace(".", ",")
        parts.append(f'<text x="{x+width+6:.1f}" y="{y+13}" font-family="system-ui" font-size="10" font-weight="700" fill="{color}">{esc(label)}</text>')
    parts.append('</svg>')
    return ''.join(parts)


def municipios_page() -> str:
    svg, legend = _municipios_svg()
    rows = sorted([r for r in MUNICIPIOS if r.get("pob_2025") is not None], key=lambda r: -r["pob_2025"])
    top_growth = sorted([r for r in MUNICIPIOS if r.get("var") is not None], key=lambda r: -r["var"])[:10]
    bottom_growth = sorted([r for r in MUNICIPIOS if r.get("var") is not None], key=lambda r: r["var"])[:3]
    body_rows = []
    for i, r in enumerate(rows, 1):
        var = r.get("var")
        var_txt = ("—" if var is None else ("+" if var >= 0 else "−") + f"{abs(var):.1f} %".replace(".", ","))
        body_rows.append(f'<tr data-code="{esc(r["code"])}"><td>{i}</td><td>{esc(r["name"])}</td><td>{fmt_int(r["pob_2025"])}</td><td>{esc(var_txt)}</td></tr>')
    body = f"""
<section class="hero"><p class="eyebrow">Territorio · 45 municipios</p><h1>La región, municipio a municipio.</h1><p class="lead">Mapa de población municipal y variación 2016–2025. Es contexto territorial, no un índice de bienestar ni una atribución política.</p></section>
<div class="notice"><strong>Un solo indicador.</strong> Este mapa no pinta pobreza, esperanza de vida ni abandono por municipio porque no tenemos esos datos con la misma definición. Se incorporarán solo si existe fuente municipal validada.</div>
<div class="mapa-wrap"><div class="mapa" id="mapa">{svg}<div class="tooltip" id="tooltip"></div></div>
<div class="card"><h2>Población 2025</h2><p>Total regional: <strong>{fmt_int(sum(r['pob_2025'] for r in rows))}</strong> habitantes en {len(rows)} municipios.</p><p class="small">El color representa población, no renta ni servicios. Los municipios pequeños no son “peores” por tener menos población.</p>{legend}<p class="small">Fuente: INE, Padrón municipal; explotación de datos de elecciones29n-osint. Límites: SpainLayers. Periodo: 2025.</p></div></div>
<div class="municipios-table table-wrap"><table id="tabla-municipios"><thead><tr><th>#</th><th>Municipio</th><th>Población 2025</th><th>Var. 2016–2025</th></tr></thead><tbody>{''.join(body_rows)}</tbody></table></div>
<h2>Crecen y decrecen</h2>
<div class="growth-grid">
<div class="growth-card"><h3>Crecimiento 2016–2025 · top 10</h3><div class="growth">{growth_svg(top_growth, "Variación relativa de población · %", "#0b5cad")}</div><p class="note"><strong>Villanueva del Río Segura</strong> supera el 60 %: pasa de <strong>2.560</strong> a <strong>4.111</strong> habitantes (<strong>+1.551</strong>). Es relevante, pero su base es pequeña: un porcentaje alto no equivale a un crecimiento absoluto alto.</p></div>
<div class="growth-card"><h3>Decrecimiento 2016–2025</h3><div class="growth">{growth_svg(bottom_growth, "Variación relativa de población · %", "#be123c", negative=True)}</div><p class="note">Solo tres municipios pierden población en el periodo: Ricote, Moratalla y Cehegín. La caída es moderada y no se extrapola.</p></div>
</div>
<p class="small">La variación es relativa al padrón de 2016. No mide bienestar, vivienda ni servicios. <a href="monitor.html">Volver al monitor</a> · <a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a></p>
<script>
const tip=document.getElementById('tooltip'); const map=document.getElementById('mapa');
document.querySelectorAll('#mapa path[data-code]').forEach(p=>{{
  p.addEventListener('mousemove',e=>{{ const row=[...document.querySelectorAll('#tabla-municipios tr')]; tip.textContent=p.querySelector('title')?.textContent||''; tip.style.display='block'; const r=map.getBoundingClientRect(); tip.style.left=Math.min(e.clientX-r.left+12,r.width-180)+'px'; tip.style.top=(e.clientY-r.top+12)+'px'; }});
  p.addEventListener('mouseleave',()=>{{ tip.style.display='none'; }});
  p.addEventListener('click',()=>{{ const row=document.querySelector('#tabla-municipios tr[data-code="'+p.dataset.code+'"]'); if(row) row.scrollIntoView({{behavior:'smooth',block:'center'}}); }});
}});
</script>
"""
    return layout("Territorio", "Mapa de población municipal de la Región de Murcia.", body, "municipios.html")


def indicator_value(row: dict) -> dict:
    key = OBS_MAP.get(row["id"])
    obs = OBS.get("indicators", {}).get(key) if key else None
    extra = EXTRA.get(key) if key else None
    value = obs or extra
    if not value:
        return {}
    return {
        "anio": value.get("year") or (OBS.get("year") if obs else None),
        "valor": value.get("murcia"),
        "nacional": value.get("national"),
        "unidad": value.get("unit") or row.get("unidad"),
        "nota": value.get("note", ""),
    }


def write_exports(rows: list[dict]) -> None:
    """Genera datos abiertos solo para indicadores validados."""
    out = WEB / "datos"
    out.mkdir(parents=True, exist_ok=True)
    public = [r for r in rows if r.get("estado") == "validado"]
    records = []
    for row in public:
        v = indicator_value(row)
        records.append({
            "id": row["id"],
            "ambito": row["ambito"],
            "indicador": row["indicador"],
            "definicion": row["definicion"],
            "fuente": row["fuente"],
            "unidad": v.get("unidad") or row["unidad"],
            "periodo": row["periodo"],
            "anio": v.get("anio", ""),
            "valor": v.get("valor", ""),
            "nacional": v.get("nacional", ""),
            "estado": row["estado"],
            "source_url": row.get("source_url", ""),
            "nota": v.get("nota", ""),
        })
    fields = ["id", "ambito", "indicador", "definicion", "fuente", "unidad", "periodo", "anio", "valor", "nacional", "estado", "source_url", "nota"]
    with (out / "indicadores.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    payload = {
        "territory": "Región de Murcia",
        "generated_at": dt.date.today().isoformat(),
        "count": len(records),
        "note": "Solo indicadores validados; consultar source_url y nota de cada indicador.",
        "indicators": records,
    }
    (out / "indicadores.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for rec in records:
        (out / f"{rec['id']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with (out / f"{rec['id']}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerow(rec)
    rows_html = "".join(
        f'<tr><td><code>{esc(r["id"])}</code></td><td>{esc(r["indicador"])}</td><td>{esc(r["unidad"])}</td>'
        f'<td>{esc(str(r["anio"]))}</td><td>{esc(str(r["valor"]))}</td>'
        f'<td><a href="datos/{esc(r["id"])}.csv">CSV</a> · <a href="datos/{esc(r["id"])}.json">JSON</a></td></tr>'
        for r in records
    )
    body = f"""
<section class="hero"><p class="eyebrow">Datos abiertos · beta</p><h1>Descargar los datos.</h1><p class="lead">Solo indicadores validados. Cada descarga conserva fuente, año, unidad y enlace de origen. Los indicadores en revisión no se exportan como datos.</p></section>
<div class="notice"><strong>{len(records)} indicadores validados.</strong> Descarga completa: <a href="datos/indicadores.csv">CSV</a> · <a href="datos/indicadores.json">JSON</a>. Los ficheros individuales mantienen el mismo esquema.</div>
<div class="table-wrap"><table><thead><tr><th>ID</th><th>Indicador</th><th>Unidad</th><th>Año</th><th>Valor Murcia</th><th>Descarga</th></tr></thead><tbody>{rows_html}</tbody></table></div>
<p class="small">Los valores son los publicados en la web; no se añaden estimaciones. Consulta <a href="fuentes.html">Fuentes</a> y <a href="metodo.html">Método</a>.</p>
"""
    (WEB / "datos.html").write_text(layout("Datos abiertos", "Descarga CSV y JSON de los indicadores validados de Murcia Público.", body, "datos.html"), encoding="utf-8")


def main() -> int:
    rows = load()
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "assets").mkdir(parents=True, exist_ok=True)
    (WEB / "assets" / "styles.css").write_text(CSS, encoding="utf-8")
    (WEB / "index.html").write_text(home(rows), encoding="utf-8")
    for key in MODULES:
        slug = MODULES[key][0]
        (WEB / slug).write_text(module_page(key, rows), encoding="utf-8")
    (WEB / "diagnostico.html").write_text(diagnostico_page(), encoding="utf-8")
    (WEB / "investigacion.html").write_text(investigacion_page(), encoding="utf-8")
    (WEB / "monitor.html").write_text(monitor_page(), encoding="utf-8")
    (WEB / "municipios.html").write_text(municipios_page(), encoding="utf-8")
    (WEB / "asamblea.html").write_text(asamblea_page(), encoding="utf-8")
    (WEB / "metodo.html").write_text(method_page(), encoding="utf-8")
    (WEB / "fuentes.html").write_text(sources_page(), encoding="utf-8")
    (WEB / "correcciones.html").write_text(corrections_page(), encoding="utf-8")
    if (ASSETS / "og-murcia.png").exists():
        shutil.copy2(ASSETS / "og-murcia.png", WEB / "assets" / "og-murcia.png")
    write_exports(rows)
    print(f"ok · {len(rows)} indicadores · {len(MODULES)} módulos · web/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
