# Herramientas

Las herramientas del servidor miden un texto con las estadísticas de [esTS](https://sergeyshk.github.io/esTS/es/). Todas solo leen el texto dado: no guardan nada y no acceden a la red.

| Herramienta | Qué hace | Datos |
| :---------- | :------- | :---- |
| [`analyze_text`](analyze_text.md) | Estadísticas de un texto en once grupos con interpretaciones según escalas | diccionario de frecuencias para el grupo `lexical` |
| [`kwic`](kwic.md) | Todas las apariciones de una palabra o de una expresión con su contexto | - |
| [`collocations`](collocations.md) | Pares de palabras que aparecen juntas más a menudo que por azar | - |
| [`dispersion`](dispersion.md) | Cuán uniformemente se reparten las palabras por el texto | - |
| [`keyness`](keyness.md) | Palabras clave frente a los libros en español o a otro texto | diccionario de frecuencias si no se da un texto de referencia |
| [`compare_texts`](compare_texts.md) | En qué se diferencian dos corpus de textos por los rasgos de estilo | - |
| [`visualize`](visualize.md) | Un gráfico de un texto como imagen con un resumen en cifras | - |
| [`find_texts`](find_texts.md) | Textos de los conjuntos de datos de esTS como enlaces para las demás herramientas | un conjunto de datos descargado |

Cómo descargar los datos se describe en [Datos](../installation.md#data). Las definiciones y las fórmulas de las métricas están en la documentación de esTS: el servidor pasa los valores de esTS tal cual.

## Texto { #text }

Un texto se da con el argumento `text` o con la ruta a un archivo `path`: una ruta absoluta a un archivo UTF-8 en la máquina donde se ejecuta el servidor; [por HTTP](../installation.md#http), solo del directorio `ESTS_MCP_FILES_DIR`. En lugar de una ruta puede pasarse un enlace `ests://datasets/...` a un texto de un conjunto de datos de [`find_texts`](find_texts.md). Un archivo es más cómodo para un texto largo: el agente no tiene que enviarlo en un argumento, y las estadísticas se calculan sobre el texto original y no sobre su paráfrasis. Un texto y un corpus tienen la longitud limitada: `ESTS_MCP_MAX_TEXT_LENGTH`, 500 000 caracteres por defecto (véase [Ajustes](../installation.md#settings)).

Los saltos de línea importan: una línea del texto es un verso para el grupo [`verse`](analyze_text.md#verse) y un párrafo para el grupo [`cohesion`](analyze_text.md#cohesion), y una línea en blanco separa las estrofas. Las palabras se comparan sin distinguir mayúsculas y minúsculas, mientras que la tilde forma parte de la palabra: «solo» y «sólo», «el» y «él» son palabras distintas.

## Respuesta { #response }

Cada respuesta tiene la clave `warnings` (en `visualize`, las últimas líneas del resumen): las razones por las que los valores pueden ser inestables o carecer de sentido para este texto: un texto corto, un texto que no está en español, el diccionario sin descargar, una estadística no definida en el texto. El agente debe leerlas antes de sacar conclusiones. Las cifras se redondean a cuatro cifras significativas, un valor no definido es `null`. Las descripciones, las interpretaciones y las advertencias están en inglés; las bandas de las escalas de legibilidad españolas conservan los nombres en español que les dieron sus autores («normal», «algo difícil»).

## Errores { #errors }

Un error llega al agente como un error de la herramienta con un mensaje que dice qué falla en la llamada. Comunes a todas las herramientas:

- un argumento no pasa el esquema de la herramienta: un tipo erróneo, un número fuera del rango permitido, un valor que no está en la lista;
- no se da ningún texto, o se da junto con una ruta a un archivo;
- un enlace a un conjunto de datos o una ruta a un archivo se da como el texto, no como la ruta;
- la ruta no es absoluta (se acepta un URI `file://`), el archivo no puede leerse, no es texto sin formato en UTF-8 (un documento de Word, PDF, RTF, HTML o FB2, otra codificación), está vacío o supera el límite;
- el texto es más largo que el límite `ESTS_MCP_MAX_TEXT_LENGTH`;
- el texto tiene caracteres sustitutos UTF-16 sueltos: ocurre cuando una cadena se corta en medio de un emoji;
- un enlace a un conjunto de datos nombra un conjunto o un texto que no existe, un conjunto sin descargar, o textos más largos que el límite.

Los errores que dependen de una herramienta se enumeran en su página.
