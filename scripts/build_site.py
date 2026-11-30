#!/usr/bin/env python3
"""Generador estático del MVP B del Observatorio Público de la Región de Murcia."""
from __future__ import annotations

import csv
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "indicadores.csv"
WEB = ROOT / "web"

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
"""


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value))


def load() -> list[dict]:
    with DATA.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def layout(title: str, description: str, body: str, current: str = "") -> str:
    links = [("index.html", "Inicio", "index.html")]
    links += [(slug, label, slug) for slug, label, _ in MODULES.values()]
    links += [("metodo.html", "Método", "metodo.html"), ("fuentes.html", "Fuentes", "fuentes.html"), ("correcciones.html", "Correcciones", "correcciones.html")]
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
<p class="small"><a href="metodo.html">Leer el método</a> · <a href="fuentes.html">Ver fuentes y límites</a></p>
"""
    return layout("Inicio", "Observatorio Público de la Región de Murcia: servicios públicos, recursos y desigualdades.", body, "index.html")


def module_page(key: str, rows: list[dict]) -> str:
    slug, label, desc = MODULES[key]
    items = [row for row in rows if row["ambito"] == key]
    table_rows = []
    for row in items:
        status = row["estado"].strip().lower()
        label_status = STATUS.get(status, row["estado"])
        table_rows.append(
            f'<tr><td><strong>{esc(row["indicador"])}</strong><details><summary>Definición y límites</summary>'
            f'<p>{esc(row["definicion"])}</p><p class="small">{esc(row["nota"])}</p></details></td>'
            f'<td>{esc(row["fuente"])}</td><td>{esc(row["periodo"])}</td><td>{esc(row["comparabilidad_ccaa"])}</td>'
            f'<td><span class="status {esc(status)}">{esc(label_status)}</span></td></tr>'
        )
    body = f"""
<section class="hero"><p class="eyebrow">Módulo · {esc(label)}</p><h1>{esc(label)}</h1><p class="lead">{esc(desc)}</p></section>
<div class="notice"><strong>Sin cifras todavía.</strong> Los indicadores están en inventario. Se publicarán solo si pasan fuente oficial, definición estable, serie y comparación.</div>
<div class="table-wrap"><table><thead><tr><th>Indicador</th><th>Fuente</th><th>Periodo</th><th>Comparación CCAA</th><th>Estado</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table></div>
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


def main() -> int:
    rows = load()
    WEB.mkdir(parents=True, exist_ok=True)
    (WEB / "assets").mkdir(parents=True, exist_ok=True)
    (WEB / "assets" / "styles.css").write_text(CSS, encoding="utf-8")
    (WEB / "index.html").write_text(home(rows), encoding="utf-8")
    for key in MODULES:
        slug = MODULES[key][0]
        (WEB / slug).write_text(module_page(key, rows), encoding="utf-8")
    (WEB / "metodo.html").write_text(method_page(), encoding="utf-8")
    (WEB / "fuentes.html").write_text(sources_page(), encoding="utf-8")
    (WEB / "correcciones.html").write_text(corrections_page(), encoding="utf-8")
    print(f"ok · {len(rows)} indicadores · {len(MODULES)} módulos · web/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
