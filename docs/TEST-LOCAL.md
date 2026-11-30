# Test local · Opción A

## Arrancar

```bash
cd /home/miguelc/Desktop/murcia-publico
python3 scripts/build_site.py
python3 -m http.server 8765 -d web
```

Abrir `http://127.0.0.1:8765/diagnostico.html`.

## Qué comprobar

- La página carga con `noindex`.
- No hay peticiones externas.
- Aparecen AROPE 32,8 %, renta 12.554 €, carencia 19,1 %, esperanza 83,35 años.
- Los dos gráficos de evolución tienen ejes y series.
- El presupuesto y la deuda tienen fuente y límites.
- Los enlaces a Método, Fuentes y Correcciones funcionan.
- No se afirma “Murcia es la peor” ni se usa un índice global.

## Estado

- Local.
- Sin dominio.
- Sin despliegue.
- Sin publicación.
