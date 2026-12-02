"""Línea de comandos de dias-habiles-fiscales."""

from __future__ import annotations

import json
import re
import sys
from typing import List

from . import (
    contar_dias_habiles,
    dias_inhabiles,
    es_dia_habil,
    plazo_desde_notificacion,
    sumar_dias_habiles,
    vencimiento_en_fecha,
    vencimiento_por_meses,
)

AYUDA = """dias-habiles-fiscales — plazos fiscales en días hábiles (artículo 12 del CFF).

Uso:
  dias-habiles-fiscales habil <AAAA-MM-DD>                  ¿es día hábil? y por qué no
  dias-habiles-fiscales sumar <AAAA-MM-DD> <días>           vence tras N días hábiles (el inicio no cuenta)
  dias-habiles-fiscales notificacion <AAAA-MM-DD> <días>    plazo desde una notificación (CFF 135)
  dias-habiles-fiscales contar <desde> <hasta>              días hábiles después de «desde» y hasta «hasta»
  dias-habiles-fiscales vence <AAAA-MM-DD>                  si la fecha es inhábil, el siguiente hábil
  dias-habiles-fiscales meses <AAAA-MM-DD> <meses>          plazo fijado por meses
  dias-habiles-fiscales inhabiles <año>                     lunes a viernes que no se cuentan

Opciones:
  --declaracion   plazo para presentar declaraciones o pagar: las vacaciones del SAT sí son hábiles
  --banco         con «vence»: pago en institución de crédito (si es viernes, pasa al siguiente hábil)
  --json          salida en JSON
  --ayuda         esta ayuda"""


def _lista(saltados) -> List[str]:
    return [f"  {s['fecha']}: {'; '.join(m['descripcion'] for m in s['motivos'])}" for s in saltados
            if not all(m["tipo"] in ("sabado", "domingo") for m in s["motivos"])]


def _entero(x) -> int:
    if not re.fullmatch(r"-?\d+", str(x)):
        raise ValueError(f"Se esperaba un número entero; se recibió «{x}».")
    return int(x)


def principal(argv: List[str]) -> int:
    args = argv[1:]
    if not args or any(a in ("--ayuda", "-h", "--help") for a in args):
        print(AYUDA)
        return 2 if not args else 0
    como_json = "--json" in args
    modo = "declaracion" if "--declaracion" in args else "tramite"
    banco = "--banco" in args
    pos = [x for x in args if not x.startswith("--")] + [None, None, None]
    comando, a, b = (pos[0] or "").lower(), pos[1], pos[2]
    if comando == "habil":
        r = es_dia_habil(a, modo)
        texto = [f"{r['fecha']} ({r['dia_de_la_semana']}) es día hábil." if r["habil"]
                 else f"{r['fecha']} ({r['dia_de_la_semana']}) no es día hábil:"]
        texto += [f"  {m['descripcion']} — {m['fundamento']}" for m in r["motivos"]]
    elif comando == "sumar":
        r = sumar_dias_habiles(a, _entero(b), modo)
        texto = [f"{r['dias']} días hábiles después del {r['desde']}: vence el {r['vence']} ({r['dia_de_la_semana']})."]
        if _lista(r["inhabiles_saltados"]):
            texto += ["Días entre semana que no se contaron:"] + _lista(r["inhabiles_saltados"])
    elif comando == "notificacion":
        r = plazo_desde_notificacion(a, _entero(b), modo)
        texto = [f"Notificación del {r['notificacion']}; surte efectos el {r['surte_efectos']}.",
                 f"Plazo de {r['dias']} días hábiles: vence el {r['vence']} ({r['dia_de_la_semana']})."]
        if _lista(r["inhabiles_saltados"]):
            texto += ["Días entre semana que no se contaron:"] + _lista(r["inhabiles_saltados"])
    elif comando == "contar":
        r = contar_dias_habiles(a, b, modo)
        texto = [f"Del {r['desde']} (sin contarlo) al {r['hasta']}: {r['dias']} días hábiles."]
    elif comando == "vence":
        r = vencimiento_en_fecha(a, modo, banco)
        texto = [f"El {r['fecha']} no es hábil: el plazo se prorroga al {r['vence']} ({r['dia_de_la_semana']})."
                 if r["prorrogado"] else f"El {r['fecha']} es hábil: vence ese día."] + _lista(r["inhabiles_saltados"])
    elif comando == "meses":
        r = vencimiento_por_meses(a, _entero(b), modo)
        texto = [f"{r['meses']} mes(es) desde el {r['desde']}: vence el {r['vence']} ({r['dia_de_la_semana']})."]
    elif comando == "inhabiles":
        r = dias_inhabiles(_entero(a), modo)
        texto = [f"Lunes a viernes que no se cuentan en {r['anio']}:"]
        texto += [f"  {d['fecha']} {d['dia_de_la_semana']}: {'; '.join(m['descripcion'] for m in d['motivos'])}"
                  for d in r["dias"]]
    else:
        print(f"Comando desconocido: «{pos[0]}». Use «dias-habiles-fiscales --ayuda».", file=sys.stderr)
        return 2
    if como_json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print("\n".join(texto))
        for av in r["avisos"]:
            print(f"Aviso: {av}")
    return 0


def main() -> None:
    try:
        sys.exit(principal(sys.argv))
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
