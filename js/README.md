# dias-habiles-fiscales

Plazos fiscales de México en días hábiles conforme al artículo 12 del Código Fiscal de la Federación, con los días
inhábiles y las vacaciones del SAT de la regla 2.1.6 de la RMF (2022 a 2026, cada uno con su DOF). Dice qué días no
contó y por qué. Sin dependencias; ESM con tipos de TypeScript; Node 18 o posterior y navegadores.

```js
import { plazoDesdeNotificacion, esDiaHabil, vencimientoEnFecha } from 'dias-habiles-fiscales';

plazoDesdeNotificacion('2026-03-26', 30).vence;                  // '2026-05-14'
esDiaHabil('2026-04-02').motivos[0].descripcion;                // 'Días inhábiles para el SAT: 2 y 3 de abril de 2026'
vencimientoEnFecha('2026-01-17', { modo: 'declaracion' }).vence; // '2026-01-19'
```

```sh
npx dias-habiles-fiscales notificacion 2026-03-26 30
```

Los años o periodos sin datos publicados se avisan; nunca se inventan. Documentación, fundamento y límites:
[github.com/Cumplida/dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales). Demostración:
[cumplida.github.io/dias-habiles-fiscales](https://cumplida.github.io/dias-habiles-fiscales/). Licencia MIT. Hecho por
[Cumplida](https://cumplida.com).
