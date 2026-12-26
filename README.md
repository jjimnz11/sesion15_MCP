# Sesión 15 · Mi servidor MCP de pedidos

He creado un servidor MCP en Python para consultar pedidos guardados en un fichero JSON local. Con esta práctica separo la herramienta del agente: el agente descubre qué puede hacer el servidor y le pide ejecutar una consulta mediante MCP.

## Qué he preparado

- En `server.py` defino `consultar_pedido` con `@mcp.tool()`, tipos y un docstring que explica las entradas y la respuesta.
- En `datos/pedidos.json` guardo dos pedidos de demostración: `1234` y `5678`. No son envíos reales.
- En `pyproject.toml` declaro `mcp[cli]` y en `uv.lock` fijo las versiones. Uso la rama 1.x del SDK y su clase `FastMCP`.
- En `.mcp.json` configuro el arranque por STDIO desde Claude Code.
- En `comprobar_mcp.py` compruebo la conexión con un cliente MCP real y guardo los resultados en `evidencias/`.

## Cómo lo ejecuto

Necesito Python 3.11 o superior, uv y Claude Code con la sesión iniciada. Abro una terminal dentro de esta carpeta y ejecuto:

```bash
uv sync --frozen
uv run --frozen comprobar_mcp.py
claude
```

Al abrir Claude Code, acepto la confianza de la carpeta y el servidor del proyecto si me lo solicita. Con `/mcp` compruebo el estado de `pedidos-locales`. Después escribo:

> Usa la herramienta consultar_pedido del servidor pedidos-locales para consultar el pedido 1234. Dime su estado, transportista, entrega estimada e importe.

La configuración utiliza `uv run --frozen server.py`, por lo que inicio Claude Code desde esta carpeta. No necesito arrancar el servidor en otra terminal: Claude Code lo inicia como subproceso. Si cambio de equipo, instalo uv y sincronizo las dependencias de nuevo.

## Qué valido

Acepto un número de cuatro cifras ASCII, espacios en los extremos y un único `#` opcional. Rechazo números incompletos, caracteres inesperados, rutas, tipos incorrectos y argumentos ausentes. Si el pedido no existe, devuelvo un error de herramienta. También controlo los errores al leer el fichero y valido los campos del pedido antes de devolverlos.

Uso una ruta fija relativa a `server.py`: el agente no puede elegir qué fichero leer. Envío los logs a `stderr` y reservo `stdout` para los mensajes del protocolo; no utilizo `print()`.

## Cómo compruebo el resultado

Con `comprobar_mcp.py` ejecuto `initialize`, `tools/list` y diez llamadas por STDIO. Compruebo dos consultas válidas y ocho casos de error. Lanzo el servidor desde otra carpeta para verificar que localiza correctamente el fichero de datos.

En `evidencias/prueba-mcp.json` guardo el listado de herramientas y las respuestas reales. En `evidencias/servidor-stderr.log` guardo los logs del servidor por separado.

La consulta del pedido `1234` debe devolver el estado `enviado`, el transportista `SEUR`, la entrega estimada `2026-12-22` y el importe `49.90 EUR`. Estos valores proceden del fichero de demostración.

## Mi comprobación con Claude Code

He completado la prueba el 26 de diciembre de 2026 con Claude Code y mi cuenta de API. He confirmado la conexión por STDIO, el descubrimiento de `consultar_pedido` y una llamada real del agente con `numero="1234"`.

He recibido el estado `enviado`, el transportista `SEUR`, la entrega estimada `2026-12-22` y el importe `49.90 EUR`. El agente ha usado ese resultado para responder e indicar que se trata de datos de demostración. La fecha es un dato fijo del ejercicio, no una previsión de un envío real.

He guardado los eventos originales en `evidencias/claude-code.jsonl` y la salida legible de la prueba en `evidencias/verificacion-agente.txt`. La ejecución ha terminado sin errores ni denegaciones de permisos. El coste registrado por Claude Code ha sido de `0.00036105 USD`.

Para repetir la comprobación ejecuto:

```bash
uv run --frozen verificar_agente.py
```

Uso el modelo Haiku y fijo un presupuesto de `0.50 USD` para la ejecución. El comando muestra la conexión, la llamada, sus argumentos, el resultado y la respuesta del agente. Solo muestro `VERIFICADO` si detecto la llamada y su resultado correcto. Cada repetición vuelve a utilizar la API y reemplaza las evidencias de la ejecución anterior.

## Captura de pantalla pendiente

He verificado el uso real de la herramienta, pero todavía me falta añadir la imagen solicitada. Para obtenerla sin repetir la llamada ni gastar créditos, muestro la salida que he guardado:

```bash
cat evidencias/verificacion-agente.txt
```

Amplío la ventana para que se vean el servidor conectado, la tool, su entrada, el resultado y la respuesta del agente. Capturo la ventana con `Mayús + Cmd + 4` y la barra espaciadora, y guardo la imagen en `evidencias/captura-agente.png`. Esta captura corresponde al registro guardado de la ejecución real. Si necesito mostrar la ejecución en directo, repito `uv run --frozen verificar_agente.py` y capturo su salida.

## Pruebas adicionales

Con `uv run --frozen python -m unittest -v` compruebo los errores de fichero ausente, JSON mal formado, estructura incorrecta, campos ausentes e importe negativo. Uso ficheros temporales para no alterar mis datos de demostración.

## Qué entrego

Entrego esta carpeta con el código, la configuración, los datos de demostración, el fichero de versiones y las evidencias. Excluyo `.venv`, cachés y credenciales. Antes de dar por cerrada la entrega, añado la captura pendiente del agente usando la tool.
