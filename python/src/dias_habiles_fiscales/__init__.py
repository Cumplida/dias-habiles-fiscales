"""dias-habiles-fiscales: plazos fiscales en días hábiles (artículo 12 del CFF), sin dependencias.

Licencia MIT. https://github.com/Cumplida/dias-habiles-fiscales
"""

from __future__ import annotations

import datetime as _dt
import json as _json
import pathlib as _pathlib
import re as _re
from functools import lru_cache as _lru_cache
from typing import Any, Dict, List, Optional

__version__ = "0.1.0"

__all__ = [
    "DATOS",
    "feriados_del_articulo_12",
    "es_dia_habil",
    "sumar_dias_habiles",
    "contar_dias_habiles",
    "plazo_desde_notificacion",
    "vencimiento_en_fecha",
    "vencimiento_por_meses",
    "dias_inhabiles",
    "cobertura_de_datos",
]

DATOS: Dict[str, Any] = _json.loads(
    (_pathlib.Path(__file__).resolve().parent / "datos" / "inhabiles-sat.json").read_text(encoding="utf-8")
)

_FUNDAMENTO_FERIADOS = "Código Fiscal de la Federación, artículo 12, primer párrafo"
_FUNDAMENTO_FINES = "Código Fiscal de la Federación, artículo 12, primer párrafo (sábados y domingos)"
_NOMBRES_DIA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]  # date.weekday()
_TRANSMISIONES_1_DIC = {1982, 1988, 1994, 2000, 2006, 2012, 2018}
_AVISO_VACACIONES_DECLARACION = (
    "Cae en vacaciones generales del SAT, pero para la presentación de declaraciones y el pago de contribuciones "
    "esos días son hábiles (CFF, artículo 12, segundo párrafo)."
)
_UN_DIA = _dt.timedelta(days=1)


def _a_dia(fecha: Any, nombre: str = "fecha") -> _dt.date:
    if not isinstance(fecha, str) or not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        raise ValueError(f"La {nombre} debe ir como AAAA-MM-DD (por ejemplo 2026-03-27); se recibió «{fecha}».")
    try:
        return _dt.date.fromisoformat(fecha)
    except ValueError:
        raise ValueError(f"La {nombre} «{fecha}» no existe en el calendario.") from None


def _enesimo_lunes(anio: int, mes: int, n: int) -> str:
    primero = _dt.date(anio, mes, 1)
    desfase = (7 - primero.weekday()) % 7
    return (primero + _dt.timedelta(days=desfase + 7 * (n - 1))).isoformat()


@_lru_cache(maxsize=None)
def _feriados(anio: int) -> tuple:
    f = [
        (f"{anio}-01-01", "1o. de enero"),
        (_enesimo_lunes(anio, 2, 1), "Primer lunes de febrero, en conmemoración del 5 de febrero"),
        (_enesimo_lunes(anio, 3, 3), "Tercer lunes de marzo, en conmemoración del 21 de marzo"),
        (f"{anio}-05-01", "1o. de mayo"),
        (f"{anio}-05-05", "5 de mayo"),
        (f"{anio}-09-16", "16 de septiembre"),
        (_enesimo_lunes(anio, 11, 3), "Tercer lunes de noviembre, en conmemoración del 20 de noviembre"),
    ]
    if anio in _TRANSMISIONES_1_DIC:
        f.append((f"{anio}-12-01", "1o. de diciembre, por la transmisión del Poder Ejecutivo"))
    f.append((f"{anio}-12-25", "25 de diciembre"))
    return tuple(f)


def feriados_del_articulo_12(anio: int) -> List[Dict[str, str]]:
    """Los días que el artículo 12 del CFF manda no contar, para un año."""
    return [{"fecha": f, "descripcion": d} for f, d in _feriados(anio)]


def _opciones(modo: str = "tramite", dias_inhabiles_adicionales: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
    if modo not in ("tramite", "declaracion"):
        raise ValueError(f"El modo debe ser «tramite» o «declaracion»; se recibió «{modo}».")
    adicionales = []
    for x in dias_inhabiles_adicionales or []:
        adicionales.append({
            "desde": _a_dia(x["desde"], "fecha «desde» del día adicional"),
            "hasta": _a_dia(x.get("hasta") or x["desde"], "fecha «hasta» del día adicional"),
            "descripcion": x.get("descripcion") or "Día inhábil agregado por quien hace el cálculo",
        })
    return {"modo": modo, "adicionales": adicionales}


def _evaluar(dia: _dt.date, op: Dict[str, Any]) -> Dict[str, Any]:
    fecha = dia.isoformat()
    anio = dia.year
    motivos: List[Dict[str, str]] = []
    avisos: List[str] = []
    if dia.weekday() == 5:
        motivos.append({"tipo": "sabado", "descripcion": "Sábado", "fundamento": _FUNDAMENTO_FINES})
    if dia.weekday() == 6:
        motivos.append({"tipo": "domingo", "descripcion": "Domingo", "fundamento": _FUNDAMENTO_FINES})
    for f, d in _feriados(anio):
        if f == fecha:
            motivos.append({"tipo": "feriado", "descripcion": d, "fundamento": _FUNDAMENTO_FERIADOS})
    for r in DATOS["registros"]:
        if r["desde"] <= fecha <= r["hasta"]:
            if r["tipo"] == "vacaciones" and op["modo"] == "declaracion":
                avisos.append(_AVISO_VACACIONES_DECLARACION)
            else:
                motivos.append({
                    "tipo": "vacaciones_sat" if r["tipo"] == "vacaciones" else "inhabil_sat",
                    "descripcion": r["descripcion"],
                    "fundamento": f"{r['fundamento']} (DOF del {r['dof']})",
                    "fuente": r["url"],
                })
    for x in op["adicionales"]:
        if x["desde"] <= dia <= x["hasta"]:
            motivos.append({"tipo": "adicional", "descripcion": x["descripcion"], "fundamento": "Indicado por quien hace el cálculo"})
    if anio not in DATOS["anios_con_datos"]:
        avisos.append(
            f"No hay datos de días inhábiles ni de vacaciones del SAT para {anio} en esta versión "
            f"(corte: {DATOS['fecha_de_corte']}); sólo se descontaron sábados, domingos y los días del artículo 12 del CFF."
        )
    nota = DATOS["notas_por_anio"].get(str(anio))
    if nota:
        avisos.append(nota)
    for s in DATOS["sin_datos_publicados"]:
        if s["desde"] <= fecha <= s["hasta"]:
            avisos.append(s["nota"])
    return {"fecha": fecha, "motivos": motivos, "avisos": avisos}


def _unicos(lista: List[str]) -> List[str]:
    return list(dict.fromkeys(lista))


def es_dia_habil(fecha: str, modo: str = "tramite", dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """¿Es día hábil para efectos fiscales? Si no, dice por qué."""
    op = _opciones(modo, dias_inhabiles_adicionales)
    d = _a_dia(fecha)
    e = _evaluar(d, op)
    return {"fecha": e["fecha"], "dia_de_la_semana": _NOMBRES_DIA[d.weekday()], "habil": not e["motivos"],
            "motivos": e["motivos"], "avisos": _unicos(e["avisos"])}


def _siguiente_habil(dia: _dt.date, op, saltados: list, avisos: list) -> _dt.date:
    d = dia
    for _ in range(3660):
        e = _evaluar(d, op)
        avisos.extend(e["avisos"])
        if not e["motivos"]:
            return d
        saltados.append({"fecha": e["fecha"], "motivos": e["motivos"]})
        d += _UN_DIA
    raise RuntimeError("No se encontró un día hábil en diez años.")


def sumar_dias_habiles(desde: str, dias: int, modo: str = "tramite", dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Suma N días hábiles. La fecha de inicio no se cuenta: el día 1 es el primer día hábil siguiente."""
    op = _opciones(modo, dias_inhabiles_adicionales)
    if not isinstance(dias, int) or isinstance(dias, bool) or dias < 0:
        raise ValueError(f"Los días deben ser un número entero de 0 en adelante; se recibió «{dias}».")
    d = _a_dia(desde, "fecha de inicio")
    saltados: list = []
    avisos: list = []
    for _ in range(dias):
        d = _siguiente_habil(d + _UN_DIA, op, saltados, avisos)
    return {"desde": desde, "dias": dias, "vence": d.isoformat(), "dia_de_la_semana": _NOMBRES_DIA[d.weekday()],
            "inhabiles_saltados": saltados, "avisos": _unicos(avisos)}


def contar_dias_habiles(desde: str, hasta: str, modo: str = "tramite", dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Cuenta los días hábiles después de ``desde`` (que no se cuenta) y hasta ``hasta`` (que sí se cuenta)."""
    op = _opciones(modo, dias_inhabiles_adicionales)
    a = _a_dia(desde, "fecha de inicio")
    b = _a_dia(hasta, "fecha final")
    if b < a:
        raise ValueError("La fecha final es anterior a la de inicio.")
    if (b - a).days > 3660 * 3:
        raise ValueError("El periodo es mayor a treinta años.")
    dias = 0
    inhabiles = []
    avisos: list = []
    d = a + _UN_DIA
    while d <= b:
        e = _evaluar(d, op)
        avisos.extend(e["avisos"])
        if e["motivos"]:
            inhabiles.append({"fecha": e["fecha"], "motivos": e["motivos"]})
        else:
            dias += 1
        d += _UN_DIA
    return {"desde": desde, "hasta": hasta, "dias": dias, "inhabiles": inhabiles, "avisos": _unicos(avisos)}


def plazo_desde_notificacion(fecha_de_notificacion: str, dias: int, modo: str = "tramite",
                             dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Plazo desde una notificación: surte efectos el día hábil siguiente (CFF 135) y se cuenta desde el hábil siguiente."""
    op = _opciones(modo, dias_inhabiles_adicionales)
    n = _a_dia(fecha_de_notificacion, "fecha de notificación")
    saltados: list = []
    avisos: list = []
    surte = _siguiente_habil(n + _UN_DIA, op, saltados, avisos)
    plazo = sumar_dias_habiles(surte.isoformat(), dias, modo, dias_inhabiles_adicionales)
    return {
        "notificacion": fecha_de_notificacion,
        "surte_efectos": surte.isoformat(),
        "dias": dias,
        "vence": plazo["vence"],
        "dia_de_la_semana": plazo["dia_de_la_semana"],
        "inhabiles_saltados": saltados + plazo["inhabiles_saltados"],
        "avisos": _unicos(avisos + plazo["avisos"]),
        "fundamento": "CFF, artículo 135 (surte efectos al día hábil siguiente) y artículo 12 (días que no se cuentan)",
    }


def vencimiento_en_fecha(fecha: str, modo: str = "tramite", pago_en_banco: bool = False,
                         dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Plazo que termina en una fecha determinada: si es inhábil, se prorroga al siguiente hábil (CFF 12, quinto párrafo).

    Con ``pago_en_banco``, también se prorroga cuando es viernes (mismo párrafo).
    """
    op = _opciones(modo, dias_inhabiles_adicionales)
    d = _a_dia(fecha)
    saltados: list = []
    avisos: list = []
    inicio = d
    if pago_en_banco and d.weekday() == 4:
        saltados.append({"fecha": fecha, "motivos": [{
            "tipo": "viernes_pago_en_banco",
            "descripcion": "Viernes, último día para pagar en una institución de crédito autorizada",
            "fundamento": "Código Fiscal de la Federación, artículo 12, quinto párrafo",
        }]})
        inicio = d + _UN_DIA
    v = _siguiente_habil(inicio, op, saltados, avisos)
    return {"fecha": fecha, "vence": v.isoformat(), "dia_de_la_semana": _NOMBRES_DIA[v.weekday()],
            "prorrogado": v != d, "inhabiles_saltados": saltados, "avisos": _unicos(avisos),
            "fundamento": "CFF, artículo 12, quinto párrafo"}


def vencimiento_por_meses(desde: str, meses: int, modo: str = "tramite", dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Plazo fijado por meses (o años: 12, 24… meses), conforme al artículo 12, cuarto y quinto párrafos, del CFF."""
    if not isinstance(meses, int) or isinstance(meses, bool) or meses < 1:
        raise ValueError(f"Los meses deben ser un entero positivo; se recibió «{meses}».")
    inicio = _a_dia(desde, "fecha de inicio")
    total = inicio.year * 12 + (inicio.month - 1) + meses
    anio, mes = total // 12, total % 12 + 1
    siguiente = _dt.date(anio + (mes == 12), mes % 12 + 1, 1)
    ultimo = (siguiente - _UN_DIA).day
    nota = None
    if inicio.day <= ultimo:
        base = _dt.date(anio, mes, inicio.day).isoformat()
    else:
        base = siguiente.isoformat()
        nota = (f"El día {inicio.day} no existe en el mes en que concluiría; el término es el primer día hábil del mes "
                "siguiente (CFF, artículo 12, cuarto párrafo).")
    r = vencimiento_en_fecha(base, modo, False, dias_inhabiles_adicionales)
    r.update({"desde": desde, "meses": meses, "fecha": base,
              "avisos": _unicos([nota] + r["avisos"]) if nota else r["avisos"],
              "fundamento": "CFF, artículo 12, cuarto y quinto párrafos"})
    return r


def dias_inhabiles(anio: int, modo: str = "tramite", dias_inhabiles_adicionales=None) -> Dict[str, Any]:
    """Los días de lunes a viernes que no se cuentan en un año, con su motivo."""
    if not isinstance(anio, int) or not 1900 <= anio <= 2200:
        raise ValueError(f"Año fuera de rango: «{anio}».")
    op = _opciones(modo, dias_inhabiles_adicionales)
    d = _dt.date(anio, 1, 1)
    dias = []
    avisos: list = []
    while d.year == anio:
        if d.weekday() < 5:
            e = _evaluar(d, op)
            avisos.extend(e["avisos"])
            if e["motivos"]:
                dias.append({"fecha": e["fecha"], "dia_de_la_semana": _NOMBRES_DIA[d.weekday()], "motivos": e["motivos"]})
        d += _UN_DIA
    return {"anio": anio, "dias": dias, "avisos": _unicos(avisos)}


def cobertura_de_datos() -> Dict[str, Any]:
    """Qué años tienen datos del SAT y hasta qué fecha se revisaron."""
    return {"anios_con_datos": list(DATOS["anios_con_datos"]), "fecha_de_corte": DATOS["fecha_de_corte"],
            "sin_datos_publicados": [dict(s) for s in DATOS["sin_datos_publicados"]]}
