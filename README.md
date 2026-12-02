# dias-habiles-fiscales

Cuenta plazos fiscales de México en días hábiles conforme al artículo 12 del Código Fiscal de la Federación, con los
días inhábiles y las vacaciones del SAT que publica cada año la Resolución Miscelánea Fiscal, y dice qué días no contó
y por qué. Para el fiscalista o el despacho que necesita saber cuándo vence un requerimiento o un recurso, y para quien
programa un sistema que lleva esos plazos.

**Demostración en línea, sin instalar nada:**
[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/). Todo corre en su
navegador.

## Uso

```js
import { plazoDesdeNotificacion } from 'dias-habiles-fiscales';

const r = plazoDesdeNotificacion('2026-03-26', 30);   // recurso de revocación, CFF 121
r.surteEfectos;   // '2026-03-27'
r.vence;          // '2026-05-14'
r.inhabilesSaltados;  // cada día que no contó, con su motivo y su fundamento
```

```python
from dias_habiles_fiscales import es_dia_habil, sumar_dias_habiles

es_dia_habil("2026-04-02")["motivos"][0]["descripcion"]   # 'Días inhábiles para el SAT: 2 y 3 de abril de 2026'
sumar_dias_habiles("2026-07-15", 5)["vence"]              # '2026-08-05' (cruza las vacaciones de julio)
```

```sh
npx dias-habiles-fiscales notificacion 2026-03-26 30
npx dias-habiles-fiscales vence 2026-01-17 --declaracion    # día 17 en sábado: lunes 19
python -m dias_habiles_fiscales inhabiles 2026
```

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

## Fundamento

Textos leídos el 1 de diciembre de 2026 en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp)
(edición abierta, `https://mcp.cumplida.com/mcp`, herramientas `leer_disposicion` y `que_cambio_en_la_norma`):

- **Código Fiscal de la Federación, artículo 12**, texto vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre
  de 2021). Primer párrafo: no se cuentan sábados, domingos, el 1 de enero, el primer lunes de febrero, el tercer
  lunes de marzo, el 1 y el 5 de mayo, el 16 de septiembre, el tercer lunes de noviembre, el 1 de diciembre de cada
  seis años cuando corresponde a la transmisión del Poder Ejecutivo y el 25 de diciembre. Segundo párrafo: tampoco los
  días de vacaciones generales de las autoridades fiscales, salvo en plazos para presentar declaraciones y pagar
  contribuciones. Cuarto párrafo: plazos por mes o año. Sexto párrafo: si el último día es inhábil, se prorroga al
  siguiente día hábil; y si es viernes y el pago se hace en una institución de crédito, también.
- **Código Fiscal de la Federación, artículo 135**: las notificaciones surten efectos al día hábil siguiente.
- **Resolución Miscelánea Fiscal, regla 2.1.6**, cada versión de 2022 a 2026 (la biblioteca registra 28 versiones
  desde 2016). Los registros, con su DOF y su liga, están en [`datos/inhabiles-sat.json`](datos/inhabiles-sat.json).
  La versión más reciente leída es la de la Cuarta Resolución de Modificaciones a la RMF para 2026 (DOF del 30 de
  octubre de 2026), que agregó el 2 de noviembre de 2026.

Sobre el 1 de diciembre: hubo transmisión del Poder Ejecutivo ese día hasta 2018. En 2024 la transmisión fue el 1 de
octubre, y la RMF para 2024 declaró inhábil ese día «en sustitución del 1o. de diciembre de 2024»; así está en los datos.

## Límites (qué no hace)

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

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Detalles en [`CONTRIBUTING.md`](CONTRIBUTING.md).
Licencia [MIT](LICENSE).

---

**Hecho por [Cumplida](https://cumplida.com).** Cumplida es software de auditoría y cumplimiento fiscal para despachos
contables de México: con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los
días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

---

### English summary

`dias-habiles-fiscales` computes Mexican tax deadlines in business days under article 12 of the Federal Tax Code (CFF):
weekends, the statutory holidays with their movable Mondays, and SAT's non-working days and general vacation periods
published each year in rule 2.1.6 of the Miscelánea Fiscal (2022–2026, each with its official gazette reference). It
adds N business days, counts days between dates, handles deadlines running from a notice (CFF 135), fixed-date and
monthly deadlines, and tells you which days were skipped and why. Years without published data are flagged, never
guessed. Zero dependencies; npm package (ESM + types), Python package (standard library), CLI and an in-browser demo at
[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/). MIT licensed. Made by
[Cumplida](https://cumplida.com).
