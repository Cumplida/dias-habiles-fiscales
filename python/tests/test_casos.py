import json
import pathlib
import subprocess
import sys
import unittest

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

import dias_habiles_fiscales as lib  # noqa: E402

CASOS = json.loads((AQUI.parent.parent / "casos.json").read_text(encoding="utf-8"))


class Pruebas(unittest.TestCase):
    def aviso(self, r, c):
        if "aviso_contiene" in c:
            self.assertTrue(any(c["aviso_contiene"] in a for a in r["avisos"]), c["aviso_contiene"])

    def test_es_dia_habil(self):
        for c in CASOS["es_dia_habil"]:
            with self.subTest(c["nombre"]):
                r = lib.es_dia_habil(c["fecha"], modo=c.get("modo", "tramite"))
                self.assertEqual(r["habil"], c["habil"])
                self.assertEqual([m["tipo"] for m in r["motivos"]], c["motivos"])
                for m in r["motivos"]:
                    self.assertGreater(len(m["fundamento"]), 10)
                self.aviso(r, c)

    def test_sumar(self):
        for c in CASOS["sumar"]:
            with self.subTest(c["nombre"]):
                r = lib.sumar_dias_habiles(c["desde"], c["dias"], modo=c.get("modo", "tramite"))
                self.assertEqual(r["vence"], c["vence"])
                self.aviso(r, c)

    def test_contar(self):
        for c in CASOS["contar"]:
            with self.subTest(c["nombre"]):
                self.assertEqual(lib.contar_dias_habiles(c["desde"], c["hasta"])["dias"], c["dias"])

    def test_notificacion(self):
        for c in CASOS["notificacion"]:
            with self.subTest(c["nombre"]):
                r = lib.plazo_desde_notificacion(c["fecha"], c["dias"])
                self.assertEqual(r["surte_efectos"], c["surte_efectos"])
                self.assertEqual(r["vence"], c["vence"])
                if "saltados_entre_semana" in c:
                    entre = [s["fecha"] for s in r["inhabiles_saltados"]
                             if not any(m["tipo"] in ("sabado", "domingo") for m in s["motivos"])]
                    self.assertEqual(entre, c["saltados_entre_semana"])

    def test_vencimiento_en_fecha(self):
        for c in CASOS["vencimiento_en_fecha"]:
            with self.subTest(c["nombre"]):
                r = lib.vencimiento_en_fecha(c["fecha"], modo=c["modo"], pago_en_banco=c["pago_en_banco"])
                self.assertEqual(r["vence"], c["vence"])
                self.assertEqual(r["prorrogado"], c["prorrogado"])
                if "fundamento" in c:
                    self.assertEqual(r["fundamento"], c["fundamento"])
                if "fundamento_viernes" in c:
                    viernes = [m for s in r["inhabiles_saltados"] for m in s["motivos"] if m["tipo"] == "viernes_pago_en_banco"]
                    self.assertEqual(viernes[0]["fundamento"], c["fundamento_viernes"])

    def test_por_meses(self):
        for c in CASOS["por_meses"]:
            with self.subTest(c["nombre"]):
                r = lib.vencimiento_por_meses(c["desde"], c["meses"])
                self.assertEqual(r["vence"], c["vence"])
                if "fundamento" in c:
                    self.assertEqual(r["fundamento"], c["fundamento"])
                self.aviso(r, c)

    def test_inhabiles_entre_semana(self):
        c = CASOS["inhabiles_entre_semana"]
        self.assertEqual([d["fecha"] for d in lib.dias_inhabiles(c["anio"])["dias"]], c["fechas"])

    def test_errores(self):
        for c in CASOS["errores"]:
            with self.subTest(c["nombre"]):
                with self.assertRaises(ValueError) as e:
                    getattr(lib, c["funcion"])(*c["args"])
                self.assertIn(c["contiene"], str(e.exception))

    def test_datos_iguales_a_la_fuente(self):
        fuente = json.loads((AQUI.parent.parent / "datos" / "inhabiles-sat.json").read_text(encoding="utf-8"))
        self.assertEqual(lib.DATOS, fuente)

    def test_linea_de_comandos(self):
        entorno = {"PYTHONPATH": str(AQUI.parent / "src"), "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run([sys.executable, "-m", "dias_habiles_fiscales", "notificacion", "2026-03-26", "30", "--json"],
                           capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertEqual(json.loads(r.stdout)["vence"], "2026-05-14")
        t = subprocess.run([sys.executable, "-m", "dias_habiles_fiscales", "habil", "2026-04-02"],
                           capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertIn("no es día hábil", t.stdout)
        m = subprocess.run([sys.executable, "-m", "dias_habiles_fiscales", "sumar", "2026-02-30", "3"],
                           capture_output=True, text=True, env=entorno, encoding="utf-8")
        self.assertEqual(m.returncode, 2)


if __name__ == "__main__":
    unittest.main()
