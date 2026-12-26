"""Expongo una consulta de pedidos locales mediante MCP por STDIO."""
import json
import logging
import re
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field, ValidationError

logging.basicConfig(level=logging.INFO, stream=sys.stderr,
                    format="[pedidos-mcp] %(levelname)s %(message)s")
log = logging.getLogger("pedidos-mcp")
mcp = FastMCP("pedidos-locales")
DATOS = Path(__file__).resolve().parent / "datos" / "pedidos.json"


class Pedido(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    estado: str = Field(min_length=1)
    transportista: str = Field(min_length=1)
    entrega_estimada: str = Field(min_length=1)
    importe_eur: float = Field(ge=0, allow_inf_nan=False)


@mcp.tool()
def consultar_pedido(numero: str) -> dict:
    """Consulta un pedido en el fichero local de datos de demostración.

    Args:
        numero: Identificador de cuatro cifras ASCII, por ejemplo '1234'.
            Acepto espacios en los extremos y un único prefijo '#'.

    Returns:
        Número, estado, transportista, entrega estimada e importe en euros.
        No consulto envíos reales ni modifico ficheros. Si el pedido no
        existe o el fichero no está disponible, comunico un error descriptivo.
    """
    numero = numero.strip()
    if not re.fullmatch(r"#?[0-9]{4}", numero):
        raise ValueError("El número debe tener cuatro cifras, por ejemplo 1234 o #1234.")
    numero = numero.removeprefix("#")
    try:
        datos = json.loads(DATOS.read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            raise ValueError("El fichero debe contener un objeto JSON.")
        if numero not in datos:
            raise LookupError(f"No existe el pedido {numero} en los datos de demostración.")
        pedido = Pedido.model_validate(datos[numero])
    except (OSError, UnicodeError, ValueError, ValidationError) as exc:
        log.error("No puedo leer los datos del pedido: %s", type(exc).__name__)
        raise ValueError("No puedo leer los datos de pedidos: revisa datos/pedidos.json.") from exc
    log.info("Consulta completada: pedido %s", numero)
    return {"numero": numero, **pedido.model_dump(), "origen": "datos locales de demostración"}


if __name__ == "__main__":
    log.info("Inicio el servidor por STDIO")
    mcp.run(transport="stdio")
