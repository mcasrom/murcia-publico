# murcia-publico · MVP B

Observatorio Público de la Región de Murcia. **Beta pública noindex del S1**, sin distribución y con datos en revisión. URL: `https://www.pruebapublica.com/murcia/`.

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

- S0 cerrado: CKAN y recursos concretos accesibles; CARM/Transparencia/MurciaSalud con Radware; Asamblea 400.
- S1: inventario de **24 indicadores candidatos**.
- S1.1: **12 seleccionados** para el MVP; 12 descartados o en fase 2 (`docs/S1-VALIDACION-INDICADORES.md`).
- **5 indicadores con dato 2025 validado** ya visibles en los módulos: esperanza de vida, AROPE, carencia, renta y S80/S20. El resto sigue como “sin dato”.
- **5 indicadores tienen dato 2025 validado** en local; el resto sigue como `candidato` o `bloqueado`.
- La web se publica como **beta noindex** en `/murcia/`; no se enlaza desde la landing, no tiene sitemap y no se distribuye.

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

Beta pública **noindex** en `https://www.pruebapublica.com/murcia/`. No está enlazada desde la landing ni en sitemap/social. No es un lanzamiento oficial: los datos siguen en revisión.

## Revisión de datos

- `data/datos_2025_conciliados.json` separa los valores 2025 verificados de los pendientes.
- `docs/REVISION-DATOS-20261201.md` documenta por qué no se carga el bloque con 38.994 €, 25,7 %, 8,1 % ni 4,5.


## Mapa municipal y actualización

- `municipios.html` muestra los 45 municipios con población 2025, variación 2016–2025, top 10 de crecimiento y municipios que decrecen.
- Actualizar datos y regenerar: `python3 scripts/refresh_municipios.py`.
- Si la descarga falla, se conserva el JSON anterior; no se vacían los datos.
- La fuente operativa es la explotación pública del padrón usada por elecciones29n. Límites: SpainLayers.
