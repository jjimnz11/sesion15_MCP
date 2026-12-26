"""Compruebo fallos del fichero sin modificar los datos de la entrega."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


class ErroresDeDatos(unittest.TestCase):
    def test_fichero_ausente(self):
        with tempfile.TemporaryDirectory() as carpeta:
            with patch.object(server, "DATOS", Path(carpeta) / "ausente.json"):
                with self.assertRaisesRegex(ValueError, "No puedo leer los datos"):
                    server.consultar_pedido("1234")

    def test_contenido_invalido(self):
        casos = ["{", "[]", '{"1234": {}}',
                 '{"1234": {"estado":"enviado","transportista":"SEUR",'
                 '"entrega_estimada":"2026-12-22","importe_eur":-1}}']
        with tempfile.TemporaryDirectory() as carpeta:
            fichero = Path(carpeta) / "pedidos.json"
            for contenido in casos:
                with self.subTest(contenido=contenido):
                    fichero.write_text(contenido, encoding="utf-8")
                    with patch.object(server, "DATOS", fichero):
                        with self.assertRaisesRegex(ValueError, "No puedo leer los datos"):
                            server.consultar_pedido("1234")


if __name__ == "__main__":
    unittest.main()
