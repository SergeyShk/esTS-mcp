# Recursos y prompts

## Recursos { #resources }

Los recursos son datos de referencia que un cliente puede adjuntar a una conversación. Todos están en Markdown (en inglés) y se construyen a partir de los datos de esTS al leerlos.

| URI | Contenido |
| :-- | :-------- |
| `ests://scales/readability` | La etapa escolar y la edad del lector de España para las fórmulas de grado, el grado de consenso y RIX, las bandas de la facilidad de lectura de ambos preajustes con el grado que el consenso toma de ellas, las bandas de Legibilidad µ y de LIX |
| `ests://data` | El directorio de datos y si el diccionario de frecuencias está descargado y no está dañado |
| `ests://datasets` | Los conjuntos de datos de textos de esTS: qué contienen, los filtros de [`find_texts`](tools/find_texts.md) y si están descargados |

En Claude Code un recurso se adjunta con una mención, por ejemplo `@ests:ests://scales/readability`.

## Prompts { #prompts }

Los prompts son escenarios de revisión ya hechos: qué herramientas llamar, cómo leer el resultado y cómo concluir.

| Prompt | Argumentos | Qué hace |
| :----- | :--------- | :------- |
| `readability_review` | `text` | Para qué lector está escrito el texto y cómo simplificarlo |
| `officialese_review` | `text` | El estilo administrativo del texto y sus sustituciones sencillas |
| `verse_review` | `text` | Metro, rima, estrofas, terminaciones de los versos y patrones sonoros de un poema |
| `compare_review` | `text_a`, `text_b` | En qué se diferencian dos textos por el estilo y el vocabulario |

Los argumentos de los prompts son opcionales: sin ellos un prompt toma el texto de los mensajes anteriores de la conversación. Es la vía en Claude Code, ya que Claude Code divide los argumentos de un comando por los espacios y un texto largo no puede pasarse como argumento. Pegue el texto como un mensaje o adjunte un archivo con `@` y luego llame al prompt sin argumentos:

```text
/mcp__ests__readability_review
```

Un texto en un archivo o en un conjunto de datos se pasa con una ruta absoluta al archivo o un [enlace](tools/find_texts.md) `ests://datasets/...`. El modelo lo pasa entonces a las herramientas en `path` y abre el archivo para las citas:

```text
/mcp__ests__readability_review ~/cartas/carta.txt
```

Para una comparación pegue ambos textos, primero el texto A. Si un texto se pasa como argumento completo (como ocurre en los clientes con un formulario de argumentos), el prompt lo compara y toma el texto que falta de la conversación. Si aun así se pasa un texto como argumento y llega una sola palabra que no es una ruta, el prompt lo considera cortado: el modelo toma el texto de la conversación o pide pegarlo como un mensaje; por el nombre de un archivo el modelo busca su ruta. Claude Code corta también una ruta con espacios: nombre un archivo así en un mensaje. Otros clientes muestran los prompts MCP a su manera.
