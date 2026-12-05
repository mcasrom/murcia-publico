# murcia-publico · MVP B

Observatorio Público de la Región de Murcia. **Beta pública noindex del S1**, sin distribución y con datos en revisión. URL: `https://murcia.pruebapublica.com/`.

## Tesis

Los servicios públicos, los recursos y las desigualdades. Lo que funciona, lo que falla y lo que sigue pendiente.

## Alcance

- **Salud**
- **Educación**
- **Protección social**
- **Cuentas públicas** como dimensión explicativa
- **Contratos** dentro de cuentas, no como módulo de bienestar
- **Asamblea** fuera del MVP automático; seguimiento manual de decisiones, gastos, comisiones y asistencia (`/asamblea.html`)
- **Sin índice global de Murcia**
- **Sin encuestas propias**
- **Sin atribución política automática**

## Estado

- S0 cerrado: CKAN y recursos concretos accesibles; CARM/Transparencia/MurciaSalud con Radware; Asamblea pública 200, sin API estable.
- S1: inventario de **24 indicadores candidatos**.
- S1.1: **12 seleccionados** para el MVP; 12 descartados o en fase 2 (`docs/S1-VALIDACION-INDICADORES.md`).
- **15 indicadores publicables** de 24; **9 en revisión** (8 candidatos y 1 bloqueado). Solo los 15 publicables aparecen en los módulos y en el registro público; los 9 restantes no se muestran como datos.
- Los 7 con dato 2025 son esperanza de vida, abandono educativo, AROPE, carencia, baja intensidad de trabajo, renta por hogar y S80/S20; el resto usa el último año disponible (2020, 2023 o 2023-24) y no se presenta como 2025.
- **S2 añadió 1 fuente nueva validada**; eso no cambia los 15 del modelo S1. La etiqueta pública es “publicable”, no “verdad definitiva”.
- `scripts/build_model.py` genera `data/indicadores_model.json`; `build_site.py` consume ese modelo. `scripts/validate.py` comprueba inventario, modelo, totales de la Asamblea y `noindex`. `scripts/validate_asamblea.py` valida el contrato; hay **5 acuerdos oficiales** cargados a mano. La web pública responde 200, pero no hay API estable; hay **2 comisiones con acta oficial** cargadas. Decisiones extraídas y **22 registros de asistencia** documentados; costes siguen sin datos.
- La web se publica como **beta noindex** en `https://murcia.pruebapublica.com/`; no se enlaza desde la landing, no tiene sitemap y no se distribuye.

## Estructura

```text
data/indicadores.csv      inventario y estado
scripts/build_site.py     generador estático
web/                      salida generada
web/asamblea.html        seguimiento parlamentario manual
```

## Generar

```bash
python3 scripts/build_site.py
```

Salida en `web/`. Para verla en local:

```bash
python3 -m http.server 8080 -d web
```

## Regla de publicación

Un indicador solo pasa a público si supera:

1. fuente oficial identificable;
2. definición estable;
3. serie histórica;
4. comparación autonómica válida;
5. unidad y denominador;
6. administración competente;
7. licencia y fecha de captura;
8. revisión humana.

`bloqueado` no es un dato: es una fuente pendiente.

## Siguiente

S1.1: validar los 24 candidatos y quedarse con 8–12 publicables.  
S2: salud y educación.  
S3: pobreza y dependencia.  
S4: cuentas y contratos.  
S5: una investigación profunda y dos notas.  
S6: QA y lanzamiento en abril de 2027.

## Aviso

Beta pública **noindex** en `https://murcia.pruebapublica.com/`. No está enlazada desde la landing ni en sitemap/social. No es un lanzamiento oficial: los datos siguen en revisión.

## Revisión de datos

- `data/datos_2025_conciliados.json` separa los valores 2025 verificados de los pendientes.
- `docs/REVISION-DATOS-20261201.md` documenta por qué no se carga el bloque con 38.994 €, 25,7 %, 8,1 % ni 4,5.


## Mapa municipal y actualización

- `municipios.html` muestra los 45 municipios con población 2025, variación 2016–2025, top 10 de crecimiento y municipios que decrecen.
- Actualizar datos y regenerar: `python3 scripts/refresh_municipios.py`.
- Si la descarga falla, se conserva el JSON anterior; no se vacían los datos.
- La fuente operativa es la explotación pública del padrón usada por elecciones29n. Límites: SpainLayers.
