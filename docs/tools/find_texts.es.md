# Textos de los conjuntos de datos

``` {.python .signature}
find_texts(dataset, author=null, title=null, genre=null, period=null, country=null, gender=null, year_from=null, year_to=null, min_len=null, max_len=null, limit=20, offset=0)
```

Una búsqueda de textos en los conjuntos de datos de esTS: una referencia para [`keyness`](keyness.md) y [`compare_texts`](compare_texts.md) o una muestra para [`analyze_text`](analyze_text.md) sin buscar en la web. Los textos mismos no están en la respuesta: la herramienta devuelve enlaces a ellos, y los enlaces se pasan a `path`, `reference_path`, `a_paths` y `b_paths` de cualquier herramienta en lugar de una ruta a un archivo. El enlace `ests://datasets/<dataset>/<number>` es un texto. El enlace de consulta `ests://datasets/<dataset>?<filters>` son todos los textos encontrados. [`analyze_text`](analyze_text.md) los toma como un solo texto, y con `per_text` da una tabla de estadísticas de cada texto con un resumen sobre el corpus. [`kwic`](kwic.md), [`collocations`](collocations.md), [`dispersion`](dispersion.md) y [`keyness`](keyness.md) distinguen los textos: una línea de la concordancia nombra su texto, los pares y las expresiones no pasan de un texto a otro, los textos son las partes de la dispersión. En `a_paths` y `b_paths` de [`compare_texts`](compare_texts.md) son textos separados del corpus. La longitud de los textos juntos, `query_chars` en la respuesta, está limitada por el límite del servidor para un texto `max_text_length`. Un texto más largo que el límite (el Quijote tiene 2 millones de caracteres) se toma por partes: la respuesta da su número de partes `parts`, y el enlace a una parte es `ests://datasets/<dataset>/<number>?part=<k>`.

| Conjunto de datos | Qué contiene | Filtros | En disco |
| :---------------- | :----------- | :------ | :------- |
| `spanish_literature` | 150 obras de 33 autores de España, de América Latina y de Filipinas, del Siglo de Oro a los años 1920 (Project Gutenberg, dominio público): prosa, poesía, teatro, publicística; un libro de poemas es un solo texto; las líneas de la prosa, el teatro y la publicística están cortadas dentro de párrafos separados por líneas en blanco | `author`, `genre`, `country`, `year_from`, `year_to` | 67 MB |
| `spanish_sonnets` | 4259 sonetos del Diachronic Spanish Sonnet Corpus DISCO 5.0 en dominio público, siglos XV-XX; las estrofas están separadas por líneas en blanco | `author`, `period`, `country`, `gender` | 4 MB |

Ambos conjuntos tienen el filtro `title` y los filtros de longitud `min_len` y `max_len`. El autor se encuentra por palabras enteras del nombre en cualquier orden, con una inicial en lugar de una palabra, sin distinguir mayúsculas ni tildes: «Martí» encuentra a José Martí pero no a Martínez, «B. Pérez Galdós» encuentra a Benito Pérez Galdós. El título y el país se encuentran por una parte del nombre sin distinguir mayúsculas ni tildes, el título tampoco la puntuación; el país de un soneto es el país de nacimiento de su autor. Un filtro que el conjunto no tiene da un error con la lista de los disponibles. Si no se encuentra nada, `warnings` nombra a los autores del conjunto con las palabras de la consulta y, para un país que no coincide con ninguno, los países del conjunto. Para la prosa, el teatro y la publicística `warnings` recuerda que los párrafos del grupo [`cohesion`](analyze_text.md#cohesion) necesitan `blank_lines=true`. `offset` da la página siguiente de la respuesta. Las descripciones de los conjuntos de datos y sus licencias están en las páginas de esTS [Literatura en español](https://sergeyshk.github.io/esTS/es/datasets/spanishliterature/) y [Sonetos en español](https://sergeyshk.github.io/esTS/es/datasets/spanishsonnets/).

Los conjuntos de datos no forman parte del paquete ni de la imagen de Docker. Cómo descargar un conjunto se describe en [Datos](../installation.md#data), y el recurso [`ests://datasets`](../resources.md#resources) muestra qué está descargado. Cómo montar los conjuntos de datos en la imagen se describe en [Servidor por HTTP](../installation.md#http).

Errores: los [comunes a las herramientas](index.md#errors), un conjunto de datos sin descargar, un filtro que el conjunto no tiene y un valor de filtro erróneo: el año inicial posterior al final.

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `dataset` | `string` | - | Conjunto de datos: `spanish_literature`, `spanish_sonnets` |
| `author` | `string` | `null` | Autor, palabras enteras del nombre en cualquier orden, con una inicial en lugar de una palabra, sin distinguir mayúsculas ni tildes |
| `title` | `string` | `null` | Título, una parte de él sin distinguir mayúsculas, tildes ni puntuación |
| `genre` | `string` | `null` | Género de `spanish_literature`: `prose`, `poems`, `drama`, `publicism` |
| `period` | `string` | `null` | Período de `spanish_sonnets`: `15th-17th`, `18th`, `19th`, `20th` |
| `country` | `string` | `null` | País del autor, una parte de su nombre en español sin distinguir mayúsculas ni tildes: «España», «México», «Argentina» |
| `gender` | `string` | `null` | Género del autor de un soneto: `F`, `M` |
| `year_from` | `integer` | `null` | Año inicial de la primera publicación en `spanish_literature` |
| `year_to` | `integer` | `null` | Año final de la primera publicación en `spanish_literature` |
| `min_len` | `integer` | `null` | Longitud mínima del texto en caracteres |
| `max_len` | `integer` | `null` | Longitud máxima del texto en caracteres |
| `limit` | `integer` | `20` | Número de textos en la respuesta, hasta 200 |
| `offset` | `integer` | `0` | Cuántos textos encontrados omitir: la página siguiente de la respuesta |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `dataset` | `string` | Conjunto de datos |
| `n_found` | `integer` | Cuántos textos se encontraron |
| `query` | `string` | Enlace a todos los textos encontrados |
| `query_chars` | `integer` | Longitud de todos los textos encontrados juntos en caracteres |
| `max_text_length` | `integer` | El límite del servidor para un texto en caracteres (`ESTS_MCP_MAX_TEXT_LENGTH`) |
| `texts` | `array[object]` | `limit` textos después de los primeros `offset`: el enlace `path`, los campos del registro del conjunto de datos (autor, título, género, país, años de publicación; para un soneto, el período, el género y los años de vida del autor), la longitud `n_chars` en caracteres y, para un texto más largo que el límite, el número de partes `parts` |
| `warnings` | `array[string]` | Pistas si no se encuentra nada, cuántos textos quedan más allá de la página, las líneas cortadas de la prosa, el teatro y la publicística |
