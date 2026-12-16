# Instalación

## Requisitos { #requirements }

El servidor funciona por stdio: el cliente lo ejecuta como el comando `ests-mcp`. Lo más sencillo es ejecutarlo con `uvx` de [uv](https://docs.astral.sh/uv/getting-started/installation/): `uvx` descarga por sí mismo el paquete y un Python adecuado. Sin uv, el servidor se instala en un entorno con Python 3.11 o superior:

```bash
pip install ests-mcp
```

Entonces la configuración del cliente indica `ests-mcp` en lugar de `uvx ests-mcp`.

## Conexión a un cliente { #clients }

=== "Claude Code"

    ```bash
    claude mcp add ests -- uvx ests-mcp
    ```

    Esto conecta el servidor al proyecto actual; añada `--scope user` para que esté disponible en todos los proyectos. El comando `/mcp` en una sesión de Claude Code muestra si está conectado.

=== "Claude Desktop"

    Lo más sencillo es el bundle: descargue el archivo `ests-mcp-<versión>.mcpb` de la [última versión publicada](https://github.com/SergeyShk/esTS-mcp/releases/latest) y ábralo; Claude Desktop ofrece instalar el servidor. Claude Desktop instala Python y las dependencias por sí mismo; el primer arranque tarda hasta un minuto. El bundle no descarga los [datos](#data): los descarga el comando `uvx ests-mcp download`, que necesita [uv](https://docs.astral.sh/uv/getting-started/installation/), y el bundle los encuentra en el mismo directorio de datos. La longitud máxima de un texto se fija en los ajustes del bundle en Claude Desktop.

    O añada el servidor a `claude_desktop_config.json` (Settings - Developer - Edit Config): en macOS está en `~/Library/Application Support/Claude/`, en Windows en `%APPDATA%\Claude\`.

    ```json
    {
      "mcpServers": {
        "ests": {
          "command": "uvx",
          "args": ["ests-mcp"]
        }
      }
    }
    ```

    Reinicie Claude Desktop después del cambio. Si el servidor no arranca con un error sobre el comando `uvx`, indique la ruta completa a él, que imprime `which uvx` (`where uvx` en Windows).

=== "Cursor"

    Añada la misma entrada `mcpServers` que para Claude Desktop a `~/.cursor/mcp.json`, para que el servidor esté disponible en todos los proyectos, o a `.cursor/mcp.json` de un proyecto.

=== "Otros clientes"

    Cualquier cliente MCP que ejecute servidores por stdio conecta esTS-mcp con el comando `uvx ests-mcp`.

## Datos { #data }

La mayoría de los grupos y de las herramientas funcionan de inmediato. El grupo `lexical` y `keyness` frente a la lengua necesitan el diccionario de frecuencias, que el paquete no contiene:

| Datos | Los usa | Descarga | En disco |
| :---- | :------ | :------- | :------- |
| Diccionario de frecuencias de Google Books Ngram | el grupo `lexical`, `keyness` sin texto de referencia | 0,8 MB | 3 MB |

Un comando lo descarga:

```bash
uvx ests-mcp download
```

Una ejecución repetida no descarga de nuevo lo que ya está, pero borra los archivos comprimidos que las versiones anteriores a 0.2.0 dejaron junto a los datos; `--force` lo descarga de nuevo. Los conjuntos de datos de textos para [`find_texts`](tools/find_texts.md) se descargan con el mismo comando por su nombre, varios separados por espacios: `uvx ests-mcp download spanish_literature spanish_sonnets`; sus tamaños están en la [tabla de los conjuntos de datos](tools/find_texts.md). Qué calcula el grupo [`lexical`](tools/analyze_text.md#lexical) sin el diccionario se describe junto al grupo. El recurso [`ests://data`](resources.md#resources) muestra qué está descargado.

Los datos se guardan en el directorio de datos del usuario y sobreviven a las actualizaciones del servidor:

| Sistema | Directorio |
| :------ | :--------- |
| macOS | `~/Library/Application Support/ests-mcp` |
| Linux | `~/.local/share/ests-mcp` |
| Windows | `%LOCALAPPDATA%\ests-mcp` |

La variable `ESTS_DATA_DIR` fija otro directorio por una ruta absoluta, por ejemplo aquel donde la biblioteca esTS ya descargó sus datos.

## Servidor por HTTP { #http }

Por defecto el cliente arranca el servidor por sí mismo y se comunica con él por stdio. Para ejecutar el servidor aparte, en un contenedor, en otra máquina o para varios clientes, arránquelo por Streamable HTTP:

```bash
uvx ests-mcp --transport http --host 127.0.0.1 --port 8000
```

Un cliente se conecta en `http://127.0.0.1:8000/mcp`, en Claude Code así:

```bash
claude mcp add --transport http ests http://127.0.0.1:8000/mcp
```

La imagen con el servidor y el diccionario de frecuencias descargado escucha en el puerto 8000; `-p 127.0.0.1:8000:8000` lo abre solo en esta máquina:

```bash
docker run -p 127.0.0.1:8000:8000 ghcr.io/sergeyshk/ests-mcp
```

Las llamadas por HTTP llegan de la red, así que el servidor lee archivos por `path` solo del directorio `ESTS_MCP_FILES_DIR`, y sin él no lee ninguno: el texto se pasa en el argumento `text`. Un directorio con textos se monta en el contenedor así:

```bash
docker run -p 127.0.0.1:8000:8000 -v ~/texts:/texts:ro -e ESTS_MCP_FILES_DIR=/texts ghcr.io/sergeyshk/ests-mcp
```

La imagen contiene solo el diccionario. Los conjuntos de datos de textos para `find_texts` se descargan en la máquina y se montan en el contenedor como un directorio:

```bash
ESTS_DATA_DIR=~/ests-data uvx ests-mcp download spanish_sonnets
docker run -p 127.0.0.1:8000:8000 -v ~/ests-data/texts:/opt/ests-mcp/data/texts:ro ghcr.io/sergeyshk/ests-mcp
```

El servidor no comprueba quién lo llama: ábralo a otras máquinas (`--host 0.0.0.0` o `-p 8000:8000` para la imagen) solo en una red de confianza o detrás de un proxy con autorización. Un servidor en `127.0.0.1` y la imagen rechazan las peticiones con cabeceras Host y Origin ajenas, así que una página en un navegador no los alcanza mediante DNS rebinding. La imagen acepta solo los nombres `localhost` y `127.0.0.1`; para llegar a ella por el nombre o la dirección de la máquina, enumérelos: `-e FASTMCP_HTTP_ALLOWED_HOSTS='["192.168.1.10"]'`.

## Ajustes { #settings }

Los ajustes son variables de entorno:

| Variable | Por defecto | Descripción |
| :------- | :---------- | :---------- |
| `ESTS_MCP_MAX_TEXT_LENGTH` | `500000` | Número máximo de caracteres de un texto o de un corpus que acepta una herramienta |
| `ESTS_DATA_DIR` | directorio de datos del usuario | Directorio del diccionario y de los conjuntos de datos, una ruta absoluta |
| `ESTS_MCP_FILES_DIR` | - | Directorio del que las herramientas leen archivos por `path`, una ruta absoluta; sin fijar, cualquier archivo por stdio y ninguno por [HTTP](#http) |

En Claude Code una variable se pasa con `-e`:

```bash
claude mcp add ests -e ESTS_MCP_MAX_TEXT_LENGTH=1000000 -- uvx ests-mcp
```

En Claude Desktop y Cursor, con el campo `env` de la entrada del servidor:

```json
{
  "mcpServers": {
    "ests": {
      "command": "uvx",
      "args": ["ests-mcp"],
      "env": {"ESTS_MCP_MAX_TEXT_LENGTH": "1000000"}
    }
  }
}
```

`uvx ests-mcp --version` imprime las versiones del servidor y de esTS.

## Plugin y skill { #skill }

La skill `ests` indica al agente qué herramienta y qué grupos llamar para una tarea y cómo leer la respuesta, y contiene los mismos análisis que los [prompts](resources.md#prompts) del servidor. Un prompt lo llama el usuario, mientras que el agente carga la skill por sí mismo cuando una tarea trata de un texto en español.

En Claude Code la skill y el servidor los instala el plugin `ests`:

```
/plugin marketplace add SergeyShk/esTS-mcp
/plugin install ests@ests-mcp
```

El plugin arranca el servidor por sí mismo y solo necesita uv, así que no hace falta conectar el servidor con `claude mcp add`: de lo contrario el agente tendría dos copias de las herramientas. La versión del servidor en el plugin está fijada y se actualiza con el plugin mediante el comando `claude plugin update ests@ests-mcp` en una terminal. El servidor del plugin funciona en Claude Code y en Cowork en el ordenador del usuario; en el chat de claude.ai y en Claude Desktop el plugin da solo la skill, y el servidor en Claude Desktop se conecta [con el bundle o a mano](#clients).

La skill sin el servidor está en el directorio [`plugins/ests/skills/ests`](https://github.com/SergeyShk/esTS-mcp/tree/stable/plugins/ests/skills/ests) del repositorio: se puede copiar en el directorio de skills de otro agente.
