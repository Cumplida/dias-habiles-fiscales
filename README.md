<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">dias-habiles-fiscales</h1>

<p align="center">Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python.</p>

<p align="center">
  <a href="https://github.com/Cumplida/dias-habiles-fiscales/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/dias-habiles-fiscales/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/dias-habiles-fiscales/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/dias-habiles-fiscales/blob/main/CHANGELOG.md"><img alt="Versión" src="https://img.shields.io/github/package-json/v/Cumplida/dias-habiles-fiscales?filename=js%2Fpackage.json&label=versi%C3%B3n&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/dias-habiles-fiscales/">Demostración en línea</a> ·
  <a href="#fundamento-legal">Fundamento legal</a> ·
  <a href="#cómo-citar">Cómo citar</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Cuenta plazos fiscales de México en días hábiles conforme al artículo 12 del Código Fiscal de la Federación, con los
días inhábiles y las vacaciones del SAT que publica cada año la Resolución Miscelánea Fiscal, y dice qué días no contó
y por qué. Para el fiscalista o el despacho que necesita saber cuándo vence un requerimiento o un recurso, y para quien
programa un sistema que lleva esos plazos.

## Uso en cinco líneas

```js
import { plazoDesdeNotificacion } from 'dias-habiles-fiscales';
const r = plazoDesdeNotificacion('2026-03-26', 30);   // recurso de revocación, CFF 121
r.surteEfectos;       // '2026-03-27'
r.vence;              // '2026-05-14'
r.inhabilesSaltados;  // cada día que no contó, con su motivo y su fundamento
```

### Instalación

Los paquetes todavía no se publican en npm ni en PyPI. Mientras tanto se instalan desde este repositorio:

```sh
git clone https://github.com/Cumplida/dias-habiles-fiscales.git && npm install ./dias-habiles-fiscales/js   # JavaScript
pip install "git+https://github.com/Cumplida/dias-habiles-fiscales.git#subdirectory=python"                 # Python
```

JavaScript corre en Node 18 o posterior y en el navegador, sin dependencias. Python (3.10 o posterior) usa sólo la
biblioteca estándar.

### Python

```python
from dias_habiles_fiscales import es_dia_habil, sumar_dias_habiles

es_dia_habil("2026-04-02")["motivos"][0]["descripcion"]   # 'Días inhábiles para el SAT: 2 y 3 de abril de 2026'
sumar_dias_habiles("2026-07-15", 5)["vence"]              # '2026-08-05' (cruza las vacaciones de julio)
```

### Línea de comandos

```sh
npx dias-habiles-fiscales notificacion 2026-03-26 30
npx dias-habiles-fiscales vence 2026-01-17 --declaracion    # día 17 en sábado: lunes 19
python -m dias_habiles_fiscales inhabiles 2026
```

## Demostración en línea

[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/): elija el cálculo, la
fecha y los días, y vea el vencimiento con cada día que no se contó y su fundamento. Todo corre en su navegador.

## Funciones

| JavaScript | Python | Qué hace |
| --- | --- | --- |
| `esDiaHabil(fecha)` | `es_dia_habil` | Si es hábil y, si no, todos los motivos con su fundamento |
| `sumarDiasHabiles(desde, n)` | `sumar_dias_habiles` | El día en que se cumplen N días hábiles; la fecha de inicio no se cuenta |
| `contarDiasHabiles(desde, hasta)` | `contar_dias_habiles` | Días hábiles después de `desde` y hasta `hasta`, inclusive |
| `plazoDesdeNotificacion(fecha, n)` | `plazo_desde_notificacion` | Surte efectos el día hábil siguiente (CFF 135) y cuenta N días hábiles desde ahí |
| `vencimientoEnFecha(fecha)` | `vencimiento_en_fecha` | Si la fecha límite es inhábil, el siguiente día hábil; con `pagoEnBanco`, también si es viernes |
| `vencimientoPorMeses(desde, meses)` | `vencimiento_por_meses` | Plazos por mes o por año (12, 24… meses) |
| `diasInhabiles(anio)` | `dias_inhabiles` | Los días de lunes a viernes que no se cuentan en el año |
| `coberturaDeDatos()` | `cobertura_de_datos` | Qué años tienen datos del SAT y la fecha de corte |

Todas aceptan `modo`: `'tramite'` (por omisión) o `'declaracion'`. En modo declaración, las vacaciones generales del
SAT cuentan como días hábiles, porque así lo dice el segundo párrafo del artículo 12 para los plazos de presentación de
declaraciones y pago de contribuciones. También aceptan `diasInhabilesAdicionales` para sumar días que usted sabe
inhábiles (por ejemplo, los de una autoridad local). Las fechas van como texto `AAAA-MM-DD`; no hay husos horarios de
por medio.

## Un plazo contado a mano

Notificación de una resolución el jueves 26 de marzo de 2026; el recurso de revocación se presenta «dentro de los
treinta días siguientes a aquél en que haya surtido efectos su notificación» (CFF, artículo 121).

1. La notificación surte efectos el día hábil siguiente (artículo 135): viernes 27 de marzo.
2. Se cuenta desde el lunes 30 de marzo. No cuentan sábados ni domingos, ni el jueves 2 y viernes 3 de abril (días
   inhábiles para el SAT, regla 2.1.6 de la RMF para 2026), ni el 1 de mayo, ni el martes 5 de mayo (artículo 12).
3. Del 30 de marzo al 1 de abril van 3 días; del 6 al 24 de abril, 15 más (18); del 27 al 30 de abril, 4 (22); el 4,
   6, 7 y 8 de mayo, 4 (26); el 11, 12, 13 y 14 de mayo, 4 (30).

Vence el **jueves 14 de mayo de 2026**. Es uno de los casos de [`casos.json`](casos.json).

## Fundamento legal

Textos leídos el 1 de diciembre de 2026 en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp)
(edición abierta, `https://mcp.cumplida.com/mcp`, herramientas `leer_disposicion` y `que_cambio_en_la_norma`):

- **Código Fiscal de la Federación, artículo 12**, texto vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre
  de 2021). Primer párrafo: no se cuentan sábados, domingos, el 1 de enero, el primer lunes de febrero, el tercer
  lunes de marzo, el 1 y el 5 de mayo, el 16 de septiembre, el tercer lunes de noviembre, el 1 de diciembre de cada
  seis años cuando corresponde a la transmisión del Poder Ejecutivo y el 25 de diciembre. Segundo párrafo: tampoco los
  días de vacaciones generales de las autoridades fiscales, salvo en plazos para presentar declaraciones y pagar
  contribuciones. Cuarto párrafo: plazos por mes o año. Quinto párrafo: si el último día es inhábil, se prorroga al
  siguiente día hábil; y si es viernes y el pago se hace en una institución de crédito, también.
- **Código Fiscal de la Federación, artículo 135**: las notificaciones surten efectos al día hábil siguiente.
- **Resolución Miscelánea Fiscal, regla 2.1.6**, cada versión de 2022 a 2026 (la biblioteca registra 28 versiones
  desde 2016). Los registros, con su DOF y su liga, están en [`datos/inhabiles-sat.json`](datos/inhabiles-sat.json).
  La versión más reciente leída es la de la Cuarta Resolución de Modificaciones a la RMF para 2026 (DOF del 30 de
  octubre de 2026), que agregó el 2 de noviembre de 2026.

Sobre el 1 de diciembre: hubo transmisión del Poder Ejecutivo ese día hasta 2018. En 2024 la transmisión fue el 1 de
octubre, y la RMF para 2024 declaró inhábil ese día «en sustitución del 1o. de diciembre de 2024»; así está en los datos.

## Límites

- **Datos del SAT sólo de 2022 a 2026.** Para otro año, la biblioteca descuenta sábados, domingos y los días del
  artículo 12, y lo avisa en `avisos`. No estima ni copia días de un año a otro.
- **Al corte (1 de diciembre de 2026), el SAT no había publicado su segundo periodo de vacaciones de 2026.** Toda fecha
  de diciembre de 2026 sale con un aviso. Cuando se publique, se agrega con su DOF en una versión nueva.
- La regla 2.1.6 para 2023 no enumera periodos de vacaciones generales; se avisa.
- No incluye días inhábiles parciales o locales (por ejemplo, el de algunas oficinas de Oaxaca en 2022 o los días
  distintos de una administración central), ni suspensiones de plazos por caso fortuito o fuerza mayor, ni el
  calendario de tribunales (TFJA, Poder Judicial), que tienen sus propias reglas. Para esos casos use
  `diasInhabilesAdicionales`.
- No decide si un plazo es de días hábiles o naturales, ni cuándo empieza en cada procedimiento: eso lo dice la
  disposición que fija el plazo. Esta biblioteca hace la cuenta.

## Cómo citar

> Cumplida (2026). *dias-habiles-fiscales: plazos fiscales en días hábiles conforme al artículo 12 del CFF* (versión
> 0.1.0). https://github.com/Cumplida/dias-habiles-fiscales

También en [`CITATION.cff`](CITATION.cff).

## Desarrollo

```sh
cd js && node --test
cd python && python -m unittest discover -s tests
python3 herramientas/sincronizar.py   # después de editar datos/: los copia a los paquetes y a docs/lib
```

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Cómo contribuir:
[`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md). Seguridad: [`SECURITY.md`](SECURITY.md).

## English summary

`dias-habiles-fiscales` computes Mexican tax deadlines in business days under article 12 of the Federal Tax Code (CFF):
weekends, the statutory holidays with their movable Mondays, and SAT's non-working days and general vacation periods
published each year in rule 2.1.6 of the Miscelánea Fiscal (2022–2026, each with its official gazette reference). It
adds N business days, counts days between dates, handles deadlines running from a notice (CFF 135), fixed-date and
monthly deadlines, and tells you which days were skipped and why. Years without published data are flagged, never
guessed. Zero dependencies; npm package (ESM + types), Python package (standard library), CLI and an in-browser demo at
[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/). The packages are not yet
on npm or PyPI; install them from this repository. MIT licensed. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Días inhábiles del SAT](https://cumplida.com/plazos/dias-inhabiles) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
