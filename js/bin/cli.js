#!/usr/bin/env node
// dias-habiles-fiscales — línea de comandos.
import * as lib from '../src/index.js';

const AYUDA = `dias-habiles-fiscales — plazos fiscales en días hábiles (artículo 12 del CFF).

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
  --ayuda         esta ayuda`;

function lista(saltados) {
  return saltados
    .filter((s) => !s.motivos.every((m) => m.tipo === 'sabado' || m.tipo === 'domingo'))
    .map((s) => `  ${s.fecha}: ${s.motivos.map((m) => m.descripcion).join('; ')}`);
}

function principal(argv) {
  const args = argv.slice(2);
  if (args.length === 0 || args.some((a) => ['--ayuda', '-h', '--help'].includes(a))) {
    console.log(AYUDA);
    return args.length === 0 ? 2 : 0;
  }
  const json = args.includes('--json');
  const op = { modo: args.includes('--declaracion') ? 'declaracion' : 'tramite', pagoEnBanco: args.includes('--banco') };
  const [comando, a, b] = args.filter((x) => !x.startsWith('--'));
  const entero = (x) => {
    if (!/^-?\d+$/.test(String(x))) throw new Error(`Se esperaba un número entero; se recibió «${x}».`);
    return Number(x);
  };
  let r;
  let texto;
  switch ((comando || '').toLowerCase()) {
    case 'habil':
      r = lib.esDiaHabil(a, op);
      texto = [r.habil ? `${r.fecha} (${r.diaDeLaSemana}) es día hábil.` : `${r.fecha} (${r.diaDeLaSemana}) no es día hábil:`,
        ...r.motivos.map((m) => `  ${m.descripcion} — ${m.fundamento}`)];
      break;
    case 'sumar':
      r = lib.sumarDiasHabiles(a, entero(b), op);
      texto = [`${r.dias} días hábiles después del ${r.desde}: vence el ${r.vence} (${r.diaDeLaSemana}).`, ...(lista(r.inhabilesSaltados).length ? ['Días entre semana que no se contaron:', ...lista(r.inhabilesSaltados)] : [])];
      break;
    case 'notificacion':
      r = lib.plazoDesdeNotificacion(a, entero(b), op);
      texto = [`Notificación del ${r.notificacion}; surte efectos el ${r.surteEfectos}.`, `Plazo de ${r.dias} días hábiles: vence el ${r.vence} (${r.diaDeLaSemana}).`, ...(lista(r.inhabilesSaltados).length ? ['Días entre semana que no se contaron:', ...lista(r.inhabilesSaltados)] : [])];
      break;
    case 'contar':
      r = lib.contarDiasHabiles(a, b, op);
      texto = [`Del ${r.desde} (sin contarlo) al ${r.hasta}: ${r.dias} días hábiles.`];
      break;
    case 'vence':
      r = lib.vencimientoEnFecha(a, op);
      texto = [r.prorrogado ? `El ${r.fecha} no es hábil: el plazo se prorroga al ${r.vence} (${r.diaDeLaSemana}).` : `El ${r.fecha} es hábil: vence ese día.`, ...lista(r.inhabilesSaltados)];
      break;
    case 'meses':
      r = lib.vencimientoPorMeses(a, entero(b), op);
      texto = [`${r.meses} mes(es) desde el ${r.desde}: vence el ${r.vence} (${r.diaDeLaSemana}).`];
      break;
    case 'inhabiles':
      r = lib.diasInhabiles(entero(a), op);
      texto = [`Lunes a viernes que no se cuentan en ${r.anio}:`, ...r.dias.map((d) => `  ${d.fecha} ${d.diaDeLaSemana}: ${d.motivos.map((m) => m.descripcion).join('; ')}`)];
      break;
    default:
      console.error(`Comando desconocido: «${comando}». Use «dias-habiles-fiscales --ayuda».`);
      return 2;
  }
  if (json) console.log(JSON.stringify(r, null, 2));
  else {
    console.log(texto.join('\n'));
    for (const av of r.avisos) console.log(`Aviso: ${av}`);
  }
  return 0;
}

try {
  process.exitCode = principal(process.argv);
} catch (e) {
  console.error(e.message);
  process.exitCode = 2;
}
