# dias-habiles-fiscales

Plazos fiscales de México en días hábiles conforme al artículo 12 del Código Fiscal de la Federación, con los días
inhábiles y las vacaciones del SAT de la regla 2.1.6 de la RMF (2022 a 2026, cada uno con su DOF). Dice qué días no
contó y por qué. Sólo la biblioteca estándar; Python 3.10 o posterior.

```python
from dias_habiles_fiscales import plazo_desde_notificacion, es_dia_habil, vencimiento_en_fecha

plazo_desde_notificacion("2026-03-26", 30)["vence"]               # '2026-05-14'
es_dia_habil("2026-04-02")["motivos"][0]["descripcion"]           # 'Días inhábiles para el SAT: 2 y 3 de abril de 2026'
vencimiento_en_fecha("2026-01-17", modo="declaracion")["vence"]   # '2026-01-19'
```

```sh
dias-habiles-fiscales notificacion 2026-03-26 30
python -m dias_habiles_fiscales inhabiles 2026
```

Los años o periodos sin datos publicados se avisan; nunca se inventan. Documentación, fundamento y límites:
[github.com/Cumplida/dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales). Demostración:
[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/). Licencia MIT. Hecho por
[Cumplida](https://cumplida.com).
