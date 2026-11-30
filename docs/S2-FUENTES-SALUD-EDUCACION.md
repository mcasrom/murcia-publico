# S2 · Fichas de fuente: salud y educación

**Fecha:** 30-nov-2026  
**Estado:** interno, sin datos publicados.  
**Objetivo:** fijar la fuente y la tabla antes de ingerir cifras.

## Fichas

### Salud

| Indicador | Organismo | Operación / tabla | Estado | Límite |
|---|---|---|---|---|
| Esperanza de vida al nacer | INE | **Tabla 67234** · [HTML](https://www.ine.es/jaxiT3/Tabla.htm?t=67234) · [JSON](https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/67234?nult=1) | **Fuente validada 3/3** | 10.032 registros; Murcia y “Esperanza de vida” presentes; falta ficha de definición e ingesta |
| Médicos por 1.000 | INE / SNS | Estadística de Profesionales Sanitarios Colegiados (operación 148); tabla pendiente | **Fuente localizada; tabla pendiente** | Separar atención primaria/especializada |
| Camas por 1.000 | INE / SNS | Encuesta de Morbilidad Hospitalaria (operación 147); tabla pendiente | **Fuente localizada; tabla pendiente** | No confundir camas instaladas y funcionantes |
| Gasto sanitario por habitante | MSCBS | Estadísticas de gasto sanitario público; serie pendiente | **Fuente localizada; serie pendiente** | Deflactar y declarar base |

### Educación

| Indicador | Organismo | Operación / tabla | Estado | Límite |
|---|---|---|---|---|
| Abandono educativo temprano | INE | EPA (operación 293); tabla exacta pendiente | **Fuente localizada; tabla pendiente** | Misma definición EPA |
| Gasto público por alumno | MEFP | Estadística de financiación educativa; serie pendiente | **Fuente localizada; serie pendiente** | Definir etapa y conciertos |
| Escolarización 0–3 | MEFP / INE | Estadística de alumnado y población 0–3; tabla pendiente | **Fuente localizada; tabla pendiente** | Revisar denominador y titularidad |

## Pruebas de acceso

- INE: web y API `wstempus` **200**.
- `educacionyfp.gob.es`: **200**.
- `sanidad.gob.es`: **200**.
- No se han usado datos de prensa ni cifras provisionales.

## Estado S2

- **1 de 7** fuentes validada: esperanza de vida (tabla 67234).
- **6 pendientes**: médicos, camas, gasto sanitario, abandono educativo, gasto por alumno y escolarización 0–3.
- No se inventan IDs de tabla ni se usan cifras de prensa.
- No hay ningún dato publicable todavía.

## Validación completa

- **Esperanza de vida:** 3 descargas correctas de la tabla 67234; 10.032 registros; contiene Murcia y la función “Esperanza de vida”; SHA-256 `592a50a3b2eaac9f7789d6e94cd31b3249479644c74e5aad299b9a2abea1e287`. No se publica todavía: falta definir edad/sexo y periodo.

## Gate

Ninguna ficha pasa aún a `publicable`. Falta:

1. URL exacta de la tabla/serie.
2. Descarga reproducible.
3. Definición y unidad.
4. Serie de cinco años.
5. Comparación con CCAA.
6. Hash del archivo.
7. Revisión humana.

## Siguiente

Elegir la tabla exacta de cada ficha, descargarla tres veces, guardar hash y comprobar que la serie tiene Murcia y comparación autonómica.
