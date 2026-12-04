# Asamblea Regional · seguimiento manual

**Estado:** 5 acuerdos y 2 comisiones con acta oficial cargados a mano; decisiones de las comparecencias extraídas, sin asistencia ni costes. La web pública responde 200, pero no hay API estable. Sin publicación.

## Qué se quiere medir

- Decisiones e iniciativas: tipo, órgano, fecha, proponente, estado y resultado.
- Gastos asociados a una decisión: solo si hay documento oficial; nunca estimación inventada.
- Comisiones: orden del día, decisiones y asistentes.
- Composición y asistencia: miembros, grupo y presencia documentada.

## Ficheros

- `data/asamblea_iniciativas.csv`
- `data/asamblea_comisiones.csv`
- `data/asamblea_asistencia.csv`
- `data/asamblea_componentes.csv`

## Reglas

- Carga manual; la web pública responde 200, pero el buscador/API/BOE no ofrece una vía automática estable.
- Cada fila necesita `fuente_url`.
- `coste_estado` solo puede ser `documentado`, `estimado` o `sin_costear`; no se rellena por intuición.
- Sin nombres de personas fuera de cargos públicos y actos oficiales.
- Sin atribución política automática.
- Una decisión sin coste oficial se muestra como “sin costear”, no con un número inventado.

## Tabla mínima de decisión

`id, tipo, organo, fecha, titulo, proponente, estado, resultado, coste_eur, coste_estado, coste_fuente, programa, fuente_url, capturado_at, notas`

## Próximo paso

Cargados 5 acuerdos y 2 comisiones con acta. Quedan asistencia, costes y más comisiones si aportan.
