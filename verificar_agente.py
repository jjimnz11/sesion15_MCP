"""Guardo y muestro la ejecución real de Claude Code para poder capturarla."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PROMPT = (
    "Usa la herramienta consultar_pedido del servidor pedidos-locales para consultar "
    "el pedido 1234. Dime en español su estado, transportista, entrega estimada e "
    "importe. Indica que son datos de demostración."
)


def mostrar(texto):
    sys.stderr.write(texto + "\n")
    sys.stderr.flush()


def main():
    if not shutil.which("claude"):
        mostrar("No encuentro Claude Code. Necesito instalarlo y ejecutar /login.")
        return 1
    evidencias = BASE / "evidencias"
    evidencias.mkdir(exist_ok=True)
    argumentos = ["claude", "-p", PROMPT, "--strict-mcp-config", "--mcp-config", ".mcp.json",
                  "--tools", "", "--allowedTools", "mcp__pedidos-locales__consultar_pedido",
                  "--no-session-persistence", "--output-format", "stream-json", "--verbose",
                  "--max-budget-usd", "0.50", "--model", "haiku",
                  "--system-prompt", "Consulta los pedidos usando la herramienta MCP disponible. Responde en español."]
    mostrar("SESIÓN 15 | Claude Code + MCP por STDIO\n\nMi petición: " + PROMPT)
    llamada = False
    respuesta_tool = False
    exito = False
    ids = set()
    with (evidencias / "claude-code.jsonl").open("w") as registro, \
         (evidencias / "claude-code-stderr.log").open("w") as errores:
        with subprocess.Popen(argumentos, cwd=BASE, stdout=subprocess.PIPE,
                              stderr=errores, text=True) as proceso:
            for linea in proceso.stdout:
                registro.write(linea)
                registro.flush()
                evento = json.loads(linea)
                if evento.get("type") == "system" and evento.get("subtype") == "init":
                    for servidor in evento.get("mcp_servers", []):
                        mostrar(f"\nServidor: {servidor['name']} | Estado: {servidor['status']}")
                for bloque in evento.get("message", {}).get("content", []):
                    if not isinstance(bloque, dict):
                        continue
                    if bloque.get("type") == "tool_use":
                        mostrar("\nTool: " + bloque["name"])
                        mostrar("Entrada: " + json.dumps(bloque["input"], ensure_ascii=False))
                        if bloque["name"] == "mcp__pedidos-locales__consultar_pedido":
                            llamada = True
                            ids.add(bloque["id"])
                    elif bloque.get("type") == "tool_result":
                        mostrar("Resultado: " + json.dumps(bloque.get("content"), ensure_ascii=False))
                        if bloque.get("tool_use_id") in ids and not bloque.get("is_error", False):
                            respuesta_tool = True
                    elif bloque.get("type") == "text":
                        mostrar("\nClaude Code: " + bloque["text"])
                if evento.get("type") == "result":
                    exito = not evento.get("is_error", True)
            codigo = proceso.wait()
    if codigo == 0 and exito and llamada and respuesta_tool:
        mostrar("\nVERIFICADO: Claude Code ha llamado a la tool y recibido su resultado.")
        mostrar("Puedo capturar esta terminal y guardar la imagen en evidencias/captura-agente.png.")
        return 0
    mostrar("\nPENDIENTE: no he verificado un uso completo de la tool por el agente.")
    mostrar("Si aparece Not logged in, abro claude, ejecuto /login y repito esta prueba.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
