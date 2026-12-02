/** Fecha en formato AAAA-MM-DD. */
export type Fecha = string;

export interface Opciones {
  /**
   * «tramite» (por omisión): no cuentan los días inhábiles ni las vacaciones generales del SAT.
   * «declaracion»: plazo para presentar declaraciones o pagar contribuciones; las vacaciones generales sí son
   * hábiles (CFF, artículo 12, segundo párrafo).
   */
  modo?: 'tramite' | 'declaracion';
  /** Días que usted sabe inhábiles y no vienen en los datos (por ejemplo, de una autoridad local). */
  diasInhabilesAdicionales?: { desde: Fecha; hasta?: Fecha; descripcion?: string }[];
}

export interface Motivo {
  tipo: 'sabado' | 'domingo' | 'feriado' | 'inhabil_sat' | 'vacaciones_sat' | 'adicional' | 'viernes_pago_en_banco';
  descripcion: string;
  fundamento: string;
  /** Liga a la publicación oficial, cuando el motivo viene de la RMF. */
  fuente?: string;
}

export interface DiaSaltado { fecha: Fecha; motivos: Motivo[] }

export interface ResultadoDia {
  fecha: Fecha;
  diaDeLaSemana: string;
  habil: boolean;
  motivos: Motivo[];
  /** Lo que conviene saber: años sin datos, periodos aún no publicados, la excepción de las declaraciones. */
  avisos: string[];
}

export interface ResultadoPlazo {
  desde: Fecha;
  dias: number;
  vence: Fecha;
  diaDeLaSemana: string;
  inhabilesSaltados: DiaSaltado[];
  avisos: string[];
}

export interface ResultadoNotificacion {
  notificacion: Fecha;
  surteEfectos: Fecha;
  dias: number;
  vence: Fecha;
  diaDeLaSemana: string;
  inhabilesSaltados: DiaSaltado[];
  avisos: string[];
  fundamento: string;
}

export interface ResultadoVencimiento {
  fecha: Fecha;
  vence: Fecha;
  diaDeLaSemana: string;
  prorrogado: boolean;
  inhabilesSaltados: DiaSaltado[];
  avisos: string[];
  fundamento: string;
}

export declare const DATOS: {
  titulo: string;
  descripcion: string;
  fundamento: string;
  fecha_de_corte: Fecha;
  anios_con_datos: number[];
  registros: { desde: Fecha; hasta: Fecha; tipo: 'inhabil' | 'vacaciones'; descripcion: string; fundamento: string; dof: Fecha; url: string }[];
  sin_datos_publicados: { desde: Fecha; hasta: Fecha; nota: string }[];
  notas_por_anio: Record<string, string>;
};

/** Los días que el artículo 12 del CFF manda no contar, para un año. */
export declare function feriadosDelArticulo12(anio: number): { fecha: Fecha; descripcion: string }[];
/** ¿Es día hábil para efectos fiscales? Si no, dice por qué. */
export declare function esDiaHabil(fecha: Fecha, opciones?: Opciones): ResultadoDia;
/** Suma N días hábiles; la fecha de inicio no se cuenta. */
export declare function sumarDiasHabiles(desde: Fecha, dias: number, opciones?: Opciones): ResultadoPlazo;
/** Días hábiles después de `desde` (sin contarlo) y hasta `hasta` (contándolo). */
export declare function contarDiasHabiles(desde: Fecha, hasta: Fecha, opciones?: Opciones): {
  desde: Fecha; hasta: Fecha; dias: number; inhabiles: DiaSaltado[]; avisos: string[];
};
/** Plazo desde una notificación: surte efectos el día hábil siguiente (CFF 135) y se cuenta desde el hábil siguiente. */
export declare function plazoDesdeNotificacion(fechaDeNotificacion: Fecha, dias: number, opciones?: Opciones): ResultadoNotificacion;
/** Plazo que termina en una fecha determinada: si es inhábil, el siguiente hábil (CFF 12, quinto párrafo). */
export declare function vencimientoEnFecha(fecha: Fecha, opciones?: Opciones & { pagoEnBanco?: boolean }): ResultadoVencimiento;
/** Plazo fijado por meses (o años, en múltiplos de 12) (CFF 12, cuarto y quinto párrafos). */
export declare function vencimientoPorMeses(desde: Fecha, meses: number, opciones?: Opciones): ResultadoVencimiento & { desde: Fecha; meses: number };
/** Los días de lunes a viernes que no se cuentan en un año. */
export declare function diasInhabiles(anio: number, opciones?: Opciones): {
  anio: number; dias: { fecha: Fecha; diaDeLaSemana: string; motivos: Motivo[] }[]; avisos: string[];
};
/** Qué años tienen datos del SAT y hasta qué fecha se revisaron. */
export declare function coberturaDeDatos(): { aniosConDatos: number[]; fechaDeCorte: Fecha; sinDatosPublicados: { desde: Fecha; hasta: Fecha; nota: string }[] };
