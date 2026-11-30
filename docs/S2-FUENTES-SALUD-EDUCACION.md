# S2 · Fichas de fuente: salud y educación

**Fecha:** 30-nov-2026  
**Estado:** interno, sin datos publicados.  
**Objetivo:** fijar la fuente y la tabla antes de ingerir cifras.

## Fichas

### Salud

| Indicador | Organismo | Operación / tabla | Estado | Límite |
|---|---|---|---|---|
| Esperanza de vida al nacer | INE | Tablas de Mortalidad (operación 197); tabla exacta pendiente | **Fuente localizada; tabla pendiente** | Revisar desagregación por CCAA y año |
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
