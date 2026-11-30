#!/usr/bin/env python3
"""Generador estático del MVP B del Observatorio Público de la Región de Murcia."""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "indicadores.csv"
WEB = ROOT / "web"
SERIES = json.loads((ROOT / "data" / "series_2021_2025.json").read_text(encoding="utf-8"))
ASAMBLEA = {name: ROOT / "data" / ("asamblea_" + name + ".csv") for name in ("iniciativas", "comisiones", "asistencia", "componentes", "inventario", "composicion", "diputados")}
OBS = json.loads((ROOT / "data" / "observatorio_2025.json").read_text(encoding="utf-8"))
BUDGET = json.loads((ROOT / "data" / "presupuesto_2023.json").read_text(encoding="utf-8"))
DEBT = json.loads((ROOT / "data" / "deuda_carm.json").read_text(encoding="utf-8"))

MODULES = {
    "Salud": ("salud.html", "Salud pública", "Atención primaria, espera, recursos y actividad asistencial."),
    "Educación": ("educacion.html", "Educación", "Abandono, inversión, escolarización y resultados comparables."),
    "Protección social": ("proteccion-social.html", "Protección social", "Pobreza, exclusión, dependencia y cobertura."),
    "Cuentas": ("cuentas.html", "Cuentas públicas", "Presupuesto, ejecución y contratación como dimensión explicativa."),
}
STATUS = {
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
"""


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value))


def fmt1(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def fmt2(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def fmt_int(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def fmt1k(value: float) -> str:
    return f"{value:,.1f}".replace(",", "TMP").replace(".", ",").replace("TMP", ".")


def load() -> list[dict]:
    with DATA.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def layout(title: str, description: str, body: str, current: str = "") -> str:
    links = [("index.html", "Inicio", "index.html")]
    links += [(slug, label, slug) for slug, label, _ in MODULES.values()]
    links += [("diagnostico.html", "Diagnóstico", "diagnostico.html"), ("investigacion.html", "Investigación", "investigacion.html"), ("asamblea.html", "Asamblea", "asamblea.html"), ("metodo.html", "Método", "metodo.html"), ("fuentes.html", "Fuentes", "fuentes.html"), ("correcciones.html", "Correcciones", "correcciones.html")]
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if current == key else ""}>{label}</a>'
        for href, label, key in links
    )
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Observatorio Público de la Región de Murcia</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="noindex,nofollow">
<link rel="stylesheet" href="assets/styles.css">
</head>
<body>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header><div class="wrap"><a class="brand" href="index.html">murcia<span>·</span>público</a><nav aria-label="Navegación principal">{nav}</nav></div></header>
<main id="contenido" class="wrap">{body}</main>
<footer><div class="wrap">MVP local en construcción · S1 · No publicado · Datos candidatos, no cifras publicadas.</div></footer>
</body>
</html>"""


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
<section class="hero"><p class="eyebrow">Opción A · test local</p><h1>Murcia: renta baja, pobreza alta.</h1><p class="lead">Lectura descriptiva de 2025 y de la evolución 2021–2025. No es un índice global ni una atribución política.</p></section>
<div class="notice"><strong>Borrador local.</strong> Página de prueba; no publicada. Datos INE de 2025 y presupuesto CARM 2023; fuentes y límites al final.</div>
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
    return layout('Diagnóstico', 'Test local del diagnóstico de servicios públicos y desigualdad en Murcia.', body, 'diagnostico.html')

def home(rows: list[dict]) -> str:
    counts = {key: sum(1 for row in rows if row["ambito"] == key) for key in MODULES}
    cards = "".join(
        f'<div class="card"><h2><a href="{slug}">{label}</a></h2><p>{desc}</p><p class="small">'
        f'{counts[key]} indicadores candidatos</p></div>'
        for key, (slug, label, desc) in MODULES.items()
    )
    body = f"""
<section class="hero"><p class="eyebrow">MVP B · En construcción local</p>
<h1>Los servicios públicos, los recursos y las desigualdades.</h1>
<p class="lead">Observatorio regional para documentar qué falla, qué se mantiene y qué no se publica. Esta versión es un esqueleto de método e indicadores: no hay cifras publicadas.</p></section>
<div class="notice"><strong>Estado:</strong> S1, inventario de indicadores. Los 24 candidatos están pendientes de validación de fuente, serie, comparabilidad y competencia. No se publica ningún dato hasta completar esa puerta.</div>
<div class="grid">{cards}</div>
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
    "pobreza-carencia": "carencia",
    "pobreza-renta-hogar": "renta",
    "pobreza-s80-s20": "s80_s20",
}

def module_page(key: str, rows: list[dict]) -> str:
    slug, label, desc = MODULES[key]
    items = [row for row in rows if row["ambito"] == key]
    table_rows = []
    for row in items:
        status = row["estado"].strip().lower()
        label_status = STATUS.get(status, row["estado"])
        obs = OBS.get("indicators", {}).get(OBS_MAP.get(row["id"]))
        if obs:
            if key == "Salud":
                murcia = fmt2(obs["murcia"]) + " años"
                nacional = fmt2(obs["national"]) + " años"
                diferencia = ("+" if obs["gap_years"] >= 0 else "") + fmt2(obs["gap_years"]) + " años"
            else:
                if obs.get("unit") == "euros":
                    murcia = fmt_int(obs["murcia"]) + " €"
                    nacional = fmt_int(obs["national"]) + " €"
                    gap = obs.get("gap_eur", 0)
                    diferencia = ("+" if gap >= 0 else "−") + fmt_int(abs(gap)) + " €"
                else:
                    murcia = fmt1(obs["murcia"]) + (" %" if obs.get("unit") == "%" else "")
                    nacional = fmt1(obs["national"]) + (" %" if obs.get("unit") == "%" else "")
                    gap = obs.get("gap_pp", obs.get("gap", 0))
                    diferencia = ("+" if gap >= 0 else "−") + fmt1(abs(gap)) + (" pp" if obs.get("unit") == "%" else "")
            estado_dato = "2025 · validado"
        else:
            murcia = nacional = diferencia = "sin dato"
            estado_dato = "pendiente"
        table_rows.append(
            f'<tr><td><strong>{esc(row["indicador"])}</strong><details><summary>Definición y límites</summary>'
            f'<p>{esc(row["definicion"])}</p><p class="small">{esc(row["nota"])}</p></details></td>'
            f'<td>{esc(murcia)}</td><td>{esc(nacional)}</td><td>{esc(diferencia)}</td>'
            f'<td><span class="status {esc(status)}">{esc(label_status)}</span><br><span class="small">{esc(estado_dato)}</span></td></tr>'
        )
    body = f"""
<section class="hero"><p class="eyebrow">Módulo · {esc(label)}</p><h1>{esc(label)}</h1><p class="lead">{esc(desc)}</p></section>
<div class="notice"><strong>Datos 2025 cuando hay fuente validada.</strong> Los indicadores sin dato exacto se muestran como “sin dato”: no se rellenan con prensa ni estimaciones.</div>
<div class="table-wrap"><table><thead><tr><th>Indicador</th><th>Murcia 2025</th><th>España 2025</th><th>Diferencia</th><th>Estado</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table></div>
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
    body = """
<section class="hero"><p class="eyebrow">Fuentes · S0</p><h1>Qué responde y qué bloquea.</h1><p class="lead">Pruebas realizadas desde el servidor el 30-nov-2026. No se usa un bypass de antibot.</p></section>
<div class="table-wrap"><table><thead><tr><th>Fuente</th><th>Estado</th><th>Uso previsto</th></tr></thead><tbody>
<tr><td>datosabiertos.regiondemurcia.es</td><td>200 · CKAN</td><td>Presupuesto, salud y contratos</td></tr>
<tr><td>datosabiertos.carm.es · contratos menores 2023</td><td>200 · CSV 7,6 MB</td><td>Fiscalización histórica</td></tr>
<tr><td>econet.carm.es · consultas por áreas</td><td>200 · XLS</td><td>Actividad sanitaria</td></tr>
<tr><td>www.carm.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>transparencia.carm.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>www.murciasalud.es</td><td>Radware</td><td>No automatizar</td></tr>
<tr><td>www.asambleamurcia.es</td><td>400</td><td>Manual o fase 2</td></tr>
</tbody></table></div>
<p class="small">Un 403 o un captcha no se convierte en “fuente muerta”: se documenta y se busca una vía oficial alternativa.</p>
"""
    return layout("Fuentes", "Fuentes y estado de acceso del observatorio.", body, "fuentes.html")


def corrections_page() -> str:
    body = """
<section class="hero"><p class="eyebrow">Correcciones</p><h1>Si un dato está mal, se corrige y se dice.</h1></section>
<p>Este MVP no publica cifras. Cuando lo haga, cada corrección tendrá fecha, dato anterior, dato nuevo, fuente y explicación.</p>
<div class="card"><h2>Canal</h2><p>Las correcciones se enviarán desde la página de contacto del ecosistema y quedarán registradas aquí.</p></div>
<p class="small">No se borra una corrección: se conserva el rastro.</p>
"""
    return layout("Correcciones", "Política de correcciones del observatorio.", body, "correcciones.html")


def investigacion_page() -> str:
    body = """
<section class="hero"><p class="eyebrow">Opción A · investigación local</p><h1>La brecha de renta que no se cierra.</h1><p class="lead">Murcia no es la comunidad más desigual. Es una de las que tiene la renta media más baja y una pobreza persistente por encima de España. Esa combinación es la historia.</p></section>
<div class="notice"><strong>Borrador local de test.</strong> Sin publicar, sin dominio y sin conclusiones definitivas. Los datos son de 2025; la serie, 2021–2025.</div>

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
<p class="small">Test local. No publicado. <a href="diagnostico.html">Volver al diagnóstico</a> · <a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a></p>
"""
    return layout("Investigación", "La brecha de renta y pobreza en Murcia: lectura descriptiva y límites.", body, "investigacion.html")

def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def table(rows: list[dict], columns: list[tuple[str, str]]) -> str:
    head = "".join(f"<th>{html.escape(label)}</th>" for _, label in columns)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(row.get(key) or '—'))}</td>" for key, _ in columns) + "</tr>" for row in rows)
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
    ini = read_csv(ASAMBLEA["iniciativas"])
    com = read_csv(ASAMBLEA["comisiones"])
    asi = read_csv(ASAMBLEA["asistencia"])
    comp = read_csv(ASAMBLEA["componentes"])
    inv = read_csv(ASAMBLEA["inventario"])
    comp = read_csv(ASAMBLEA["composicion"])
    dip = read_csv(ASAMBLEA["diputados"])
    cost = [row for row in ini if row.get("coste_estado") in {"documentado", "estimado"}]
    comp_html = ('<p class="muted">Sin composición cargada.</p>' if not comp else
        '<p class="small">45 escaños · fuente: <a href="https://www.asambleamurcia.es/diputados?leg=11">Asamblea Regional</a> · 30-nov-2026.</p>'
        '<div class="hemi-wrap">' + hemi_regional_svg(comp) + '</div>' + hemi_legend(comp) + '<p class="small"><strong>Mayoría: 23 de 45 escaños.</strong> No se dibuja una línea de mayoría: en un hemiciclo no funciona como frontera izquierda/derecha. Los bloques van de izquierda a derecha como PSOE · Podemos · Mixto · VOX · PP.</p>' + table(comp, [("grupo","Grupo"),("escaños","Escaños")]))
    body = f"""
<section class="hero"><p class="eyebrow">Asamblea Regional · seguimiento manual</p><h1>Decisiones, comisiones y asistencia.</h1><p class="lead">Registro de actividad parlamentaria y de los gastos que puedan documentarse. Sin automatización de la web de la Asamblea mientras devuelva 400 al servidor.</p></section>
<div class="notice"><strong>Sin datos cargados.</strong> Esta página es el esqueleto de la tabla. Las decisiones y costes se incorporan a mano desde documentos oficiales; no se inventan cifras.</div>
<h2>Composición actual</h2>
{comp_html}
<h2>Diputados por grupo</h2>
{f'<p class="muted">Sin nómina cargada.</p>' if not dip else table(dip, [("nombre","Nombre"),("grupo","Grupo")])}
<h2>Qué hay disponible</h2>
{f'<p class="muted">Sin inventario.</p>' if not inv else table(inv, [("tipo","Tipo"),("elemento","Elemento"),("unidades","Unidades"),("nota","Nota")])}
<h2>Decisiones e iniciativas</h2>
{f'<p class="muted">Aún no hay filas.</p>' if not ini else table(ini, [("fecha","Fecha"),("tipo","Tipo"),("organo","Órgano"),("titulo","Título"),("proponente","Proponente"),("estado","Estado"),("resultado","Resultado")])}
<h2>Gastos de decisiones</h2>
{f'<p class="muted">Aún no hay costes documentados. Una decisión sin documento oficial queda como “sin costear”.</p>' if not cost else table(cost, [("fecha","Fecha"),("titulo","Decisión"),("coste_eur","Coste"),("coste_estado","Estado"),("coste_fuente","Fuente")])}
<h2>Comisiones</h2>
{f'<p class="muted">Aún no hay comisiones cargadas.</p>' if not com else table(com, [("fecha","Fecha"),("comision","Comisión"),("orden","Orden del día"),("decisiones","Decisiones"),("asistentes","Asistentes")])}
<h2>Composición</h2>
{f'<p class="muted">Aún no hay composición cargada.</p>' if not comp else table(comp, [("miembro","Miembro"),("grupo","Grupo"),("cargo","Cargo")])}
<h2>Asistencia</h2>
{f'<p class="muted">Aún no hay asistencia cargada.</p>' if not asi else table(asi, [("fecha","Fecha"),("organo","Órgano"),("miembro","Miembro"),("grupo","Grupo"),("asistencia","Asistencia")])}
<div class="notice"><strong>Límite:</strong> la Asamblea no ofrece hoy una vía automática estable desde el servidor. Esto es un registro manual hasta que exista una fuente oficial descargable.</div>
<p class="small"><a href="metodo.html">Método</a> · <a href="fuentes.html">Fuentes</a> · <a href="diagnostico.html">Diagnóstico</a></p>
"""
    return layout("Asamblea", "Seguimiento manual de decisiones, comisiones, gastos y asistencia de la Asamblea Regional.", body, "asamblea.html")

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
    (WEB / "asamblea.html").write_text(asamblea_page(), encoding="utf-8")
    (WEB / "metodo.html").write_text(method_page(), encoding="utf-8")
    (WEB / "fuentes.html").write_text(sources_page(), encoding="utf-8")
    (WEB / "correcciones.html").write_text(corrections_page(), encoding="utf-8")
    print(f"ok · {len(rows)} indicadores · {len(MODULES)} módulos · web/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
