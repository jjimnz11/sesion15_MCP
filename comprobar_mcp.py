"""Compruebo descubrimiento, llamadas y errores mediante un cliente STDIO real."""
import asyncio
import json
import logging
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE = Path(__file__).resolve().parent
logging.basicConfig(level=logging.INFO, stream=sys.stderr)


async def comprobar():
    evidencias = BASE / "evidencias"
    evidencias.mkdir(exist_ok=True)
    registro = []
    with (evidencias / "servidor-stderr.log").open("w") as errores:
        params = StdioServerParameters(command=sys.executable, args=[str(BASE / "server.py")], cwd=tempfile.gettempdir())
        async with stdio_client(params, errlog=errores) as (entrada, salida):
            async with ClientSession(entrada, salida) as cliente:
                inicio = await cliente.initialize()
                registro.append({"method": "initialize", "result": inicio.model_dump(mode="json")})
                listado = await cliente.list_tools()
                assert [t.name for t in listado.tools] == ["consultar_pedido"]
                registro.append({"method": "tools/list", "result": listado.model_dump(mode="json")})
                casos = [({"numero": "1234"}, False), ({"numero": " #5678 "}, False),
                         ({"numero": "9999"}, True), ({"numero": "12"}, True),
                         ({"numero": "../1234"}, True), ({"numero": "１２３４"}, True),
                         ({"numero": "##1234"}, True), ({"numero": ""}, True),
                         ({"numero": 1234}, True), ({}, True)]
                for argumentos, error in casos:
                    resultado = await cliente.call_tool("consultar_pedido", argumentos)
                    assert resultado.isError == error, (argumentos, resultado)
                    if not error:
                        valor = json.loads(resultado.content[0].text)
                        assert valor["numero"] in ("1234", "5678")
                        assert valor["importe_eur"] == (49.9 if valor["numero"] == "1234" else 120.0)
                    registro.append({"method": "tools/call", "arguments": argumentos,
                                     "result": resultado.model_dump(mode="json")})
    (evidencias / "prueba-mcp.json").write_text(json.dumps(registro, ensure_ascii=False, indent=2) + "\n")
    logging.info("OK: initialize, tools/list y 10 llamadas verificadas por STDIO.")


if __name__ == "__main__":
    asyncio.run(comprobar())
