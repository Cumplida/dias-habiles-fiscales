import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import * as lib from '../src/index.js';

const aqui = dirname(fileURLToPath(import.meta.url));
const casos = JSON.parse(readFileSync(join(aqui, '..', '..', 'casos.json'), 'utf8'));

const aviso = (r, c) => {
  if ('aviso_contiene' in c) assert.ok(r.avisos.some((a) => a.includes(c.aviso_contiene)), `aviso con «${c.aviso_contiene}»`);
};

for (const c of casos.es_dia_habil) {
  test(`¿Hábil? ${c.nombre}`, () => {
    const r = lib.esDiaHabil(c.fecha, { modo: c.modo });
    assert.equal(r.habil, c.habil);
    assert.deepEqual(r.motivos.map((m) => m.tipo), c.motivos);
    for (const m of r.motivos) assert.ok(m.fundamento.length > 10, 'cada motivo trae su fundamento');
    aviso(r, c);
  });
}

for (const c of casos.sumar) {
  test(`Sumar: ${c.nombre}`, () => {
    const r = lib.sumarDiasHabiles(c.desde, c.dias, { modo: c.modo });
    assert.equal(r.vence, c.vence);
    aviso(r, c);
  });
}

for (const c of casos.contar) {
  test(`Contar: ${c.nombre}`, () => {
    assert.equal(lib.contarDiasHabiles(c.desde, c.hasta).dias, c.dias);
  });
}

for (const c of casos.notificacion) {
  test(`Notificación: ${c.nombre}`, () => {
    const r = lib.plazoDesdeNotificacion(c.fecha, c.dias);
    assert.equal(r.surteEfectos, c.surte_efectos);
    assert.equal(r.vence, c.vence);
    if (c.saltados_entre_semana) {
      const entreSemana = r.inhabilesSaltados.filter((s) => !s.motivos.some((m) => m.tipo === 'sabado' || m.tipo === 'domingo')).map((s) => s.fecha);
      assert.deepEqual(entreSemana, c.saltados_entre_semana);
    }
  });
}

for (const c of casos.vencimiento_en_fecha) {
  test(`Vencimiento en fecha: ${c.nombre}`, () => {
    const r = lib.vencimientoEnFecha(c.fecha, { modo: c.modo, pagoEnBanco: c.pago_en_banco });
    assert.equal(r.vence, c.vence);
    assert.equal(r.prorrogado, c.prorrogado);
    if (c.fundamento) assert.equal(r.fundamento, c.fundamento);
    if (c.fundamento_viernes) {
      const viernes = r.inhabilesSaltados.flatMap((s) => s.motivos).find((m) => m.tipo === 'viernes_pago_en_banco');
      assert.equal(viernes.fundamento, c.fundamento_viernes);
    }
  });
}

for (const c of casos.por_meses) {
  test(`Por meses: ${c.nombre}`, () => {
    const r = lib.vencimientoPorMeses(c.desde, c.meses);
    assert.equal(r.vence, c.vence);
    if (c.fundamento) assert.equal(r.fundamento, c.fundamento);
    aviso(r, c);
  });
}

test('Días inhábiles entre semana de 2026', () => {
  const r = lib.diasInhabiles(casos.inhabiles_entre_semana.anio);
  assert.deepEqual(r.dias.map((d) => d.fecha), casos.inhabiles_entre_semana.fechas);
});

const nombresJs = { es_dia_habil: 'esDiaHabil', sumar_dias_habiles: 'sumarDiasHabiles' };
for (const c of casos.errores) {
  test(`Error: ${c.nombre}`, () => {
    assert.throws(() => lib[nombresJs[c.funcion]](...c.args), (e) => e.message.includes(c.contiene));
  });
}

test('Los datos de JavaScript son los de datos/', () => {
  const fuente = JSON.parse(readFileSync(join(aqui, '..', '..', 'datos', 'inhabiles-sat.json'), 'utf8'));
  assert.deepEqual(lib.DATOS, fuente);
});

test('Línea de comandos', () => {
  const cli = join(aqui, '..', 'bin', 'cli.js');
  const s = execFileSync(process.execPath, [cli, 'notificacion', '2026-03-26', '30', '--json'], { encoding: 'utf8' });
  assert.equal(JSON.parse(s).vence, '2026-05-14');
  const t = execFileSync(process.execPath, [cli, 'habil', '2026-04-02'], { encoding: 'utf8' });
  assert.match(t, /no es día hábil/);
  assert.throws(() => execFileSync(process.execPath, [cli, 'sumar', '2026-02-30', '3'], { stdio: 'pipe' }), (e) => e.status === 2);
});
