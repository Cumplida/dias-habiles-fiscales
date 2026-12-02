# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## Sin publicar

### Corregido

- La prórroga al día hábil siguiente (también la del viernes con pago en banco) está en el **quinto** párrafo del artículo 12 del CFF, no en el sexto: el artículo vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre de 2021) tiene siete párrafos y ése es el quinto. Se corrige en los fundamentos que devuelven `vencimientoEnFecha` y `vencimientoPorMeses` (y sus equivalentes de Python), en el README y en la página; `casos.json` lo prueba.

## [0.1.0] — 2026-12-01

Primera versión.

- Días inhábiles del artículo 12 del CFF: sábados, domingos, feriados fijos y lunes movibles, y el 1 de diciembre de cada seis años con transmisión del Poder Ejecutivo.
- Días inhábiles y periodos de vacaciones generales del SAT de 2022 a 2026, leídos de cada versión de la regla 2.1.6 de la RMF, con su DOF.
- Aviso cuando la fecha cae en un periodo sin datos publicados (por ejemplo, el segundo periodo de vacaciones de 2026, que no se había publicado al corte).
- Modo para declaraciones y pagos, en el que las vacaciones generales sí son hábiles (artículo 12, segundo párrafo).
- Funciones: es día hábil y por qué no, sumar días hábiles, contar entre dos fechas, plazo desde una notificación (artículo 135), vencimiento en fecha determinada y plazos por meses.
- Paquete de JavaScript (ESM con tipos) y de Python (biblioteca estándar) con la misma batería `casos.json`, línea de comandos y página de demostración en `docs/`.
