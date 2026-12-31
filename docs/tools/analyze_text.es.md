# Estadísticas del texto

``` {.python .signature}
analyze_text(text="", path=null, groups=["basic", "readability"], distributions=false, readability_preset="general", blank_lines=false, seseo=false, descriptions=true, per_text=[])
```

Mide un texto con las estadísticas de esTS por grupos: solo se calculan los grupos pedidos, y cada uno se convierte en una clave de la respuesta. Una estadística llega con su valor, su proporción o su interpretación según una escala, si la hay, y con una descripción de lo que calcula. La clave `warnings` dice cuándo los valores son inestables o carecen de sentido para este texto. Las descripciones conocidas por una llamada anterior no hace falta pedirlas de nuevo: `descriptions=false` da una respuesta más corta. Para un [enlace de consulta](find_texts.md) los grupos se calculan sobre todos sus textos juntos, y `per_text` da las estadísticas elegidas de cada texto como una tabla con un resumen sobre el corpus.

Errores: los [comunes a las herramientas](index.md#errors) y además:

- el texto no tiene palabras para el grupo `basic`, `diversity`, `morph`, `phon`, `cohesion`, `style` o `syntax`; los grupos `readability`, `lexical`, `verse` y `unadapted_readability` de un texto así quedan vacíos, y una advertencia dice por qué;
- un `groups` vacío sin `per_text`;
- `per_text` sin un enlace a un conjunto de datos en `path`, una estadística de `per_text` que no es «grupo.clave» o que ningún texto tiene (las distribuciones del grupo `basic` necesitan `distributions=true`).

=== "Llamada"

    ``` json
    {
      "name": "analyze_text",
      "arguments": {
        "text": "Mientras por competir con tu cabello,\noro bruñido al sol relumbra en vano;\nmientras con menosprecio en medio el llano\nmira tu blanca frente el lilio bello;\n\nmientras a cada labio, por cogello,\nsiguen más ojos que al clavel temprano,\ny mientras triunfa con desdén lozano\nde el luciente cristal tu gentil cuello,\n\ngoza cuello, cabello, labio y frente,\nantes que lo que fue en tu edad dorada\noro, lilio, clavel, cristal luciente,\n\nno sólo en plata o vïola troncada\nse vuelva, mas tú y ello juntamente\nen tierra, en humo, en polvo, en sombra, en nada.",
        "groups": ["verse"],
        "descriptions": false
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "verse": {
        "n_lines": {"value": 14},
        "n_stanzas": {"value": 4},
        "meter": {"value": "endecasílabo"},
        "n_feet": {"value": 11},
        "p_deviations": {"value": 0.0},
        "p_pyrrhics": {"value": 0.0},
        "p_rhymed": {"value": 1.0},
        "p_masculine": {"value": 0.0},
        "p_feminine": {"value": 1.0},
        "p_dactylic": {"value": 0.0},
        "rhyme_schemes": {"value": {"ABBA": 2, "ABA": 2}},
        "rhymes": {"value": {"consonante": 14}},
        "strophes": {"value": {"cuarteto": 2, "terceto": 2}},
        "form": {"value": "soneto"}
      },
      "warnings": []
    }
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `text` | `string` | `""` | Texto en español |
| `path` | `string` | `null` | Ruta absoluta a un archivo con el texto o un [enlace](find_texts.md) `ests://datasets/...` en lugar de `text` |
| `groups` | `array[string]` | `["basic", "readability"]` | [Grupos](#groups) de estadísticas; cada uno es una clave de la respuesta |
| `distributions` | `boolean` | `false` | Añadir las distribuciones de las palabras por letras y por sílabas y de los signos de puntuación por tipo (el grupo `basic`) |
| `readability_preset` | `string` | `"general"` | Coeficientes de la facilidad de lectura de Flesch y la escala que la interpreta, de los que depende también el grado de consenso (el grupo `readability`): `general`, Szigriszt-Pazos con la escala INFLESZ, sirve para cualquier texto; `classic`, Fernández Huerta con sus bandas, para comparar con estudios y herramientas que usan su fórmula |
| `blank_lines` | `boolean` | `false` | Un párrafo es la parte del texto entre líneas en blanco y no una línea (el grupo `cohesion`): para un texto cuyas líneas están cortadas dentro de sus párrafos |
| `seseo` | `boolean` | `false` | Leer la rima con seseo (el grupo `verse`): la z, y la c ante e y ante i, riman con la s (voz - dos, taza - casa), como riman los poetas de Andalucía, de Canarias y de América |
| `descriptions` | `boolean` | `true` | Añadir las descripciones a las estadísticas |
| `per_text` | `array[string]` | `[]` | Estadísticas «grupo.clave» (`verse.meter`, `readability.consensus_grade`), hasta 10, para cada texto del enlace en `path`: la respuesta es una tabla de textos en lugar de los grupos |

## Grupos { #groups }

| Grupo | Qué calcula | Datos |
| :---- | :---------- | :---- |
| [`basic`](#basic) | Oraciones, palabras, sílabas, caracteres, palabras largas y complejas | - |
| [`readability`](#readability) | Grado de consenso y fórmulas de legibilidad con la etapa escolar y la edad del lector | - |
| [`diversity`](#diversity) | Diversidad léxica | - |
| [`morph`](#morph) | Categorías gramaticales, rasgos gramaticales, formas verbales y clíticos | - |
| [`phon`](#phon) | Clases de sonidos, grupos consonánticos, hiatos, uniones de palabras, aliteración y asonancia | - |
| [`cohesion`](#cohesion) | Cohesión: repeticiones entre oraciones y párrafos, información dada, conectores | - |
| [`style`](#style) | Indicadores SEO y marcadores del estilo administrativo | - |
| [`lexical`](#lexical) | Frecuencia de las palabras, bandas de frecuencia, sorpresa | diccionario de frecuencias |
| [`verse`](#verse) | Metro, rima, terminaciones de los versos, estrofas y forma de un poema | - |
| [`syntax`](#syntax) | Sintaxis según el árbol de dependencias | - |
| [`unadapted_readability`](#unadapted_readability) | Fórmulas de legibilidad de otros idiomas | - |

Cómo descargar el diccionario se describe en [Datos](../installation.md#data).

<div class="metric-card" markdown>

### Estadísticas básicas { #basic }

`basic` · [BasicStats](https://sergeyshk.github.io/esTS/es/stats/basic_stats/)
{ .metric-meta }

Oraciones, palabras, sílabas, caracteres, letras, espacios y signos de puntuación; palabras únicas, largas (desde 7 letras), complejas (desde 3 sílabas), simples, monosílabas y polisílabas; la entropía de las longitudes de las palabras en letras y en sílabas. Un recuento de palabras o de caracteres llega con su proporción de todas las palabras o de todos los caracteres (`share`). Los números cuentan como palabras, pero no tienen sílabas. Con `distributions=true` el grupo añade las distribuciones de las palabras por letras y por sílabas y de los signos de puntuación por tipo.

</div>

<div class="metric-card" markdown>

### Legibilidad { #readability }

`readability` · [ReadabilityStats](https://sergeyshk.github.io/esTS/es/stats/readability_stats/) · [`ests://scales/readability`](../resources.md#resources)
{ .metric-meta }

Grado de consenso y las fórmulas para el español: la facilidad de lectura de Flesch con los coeficientes del preajuste, Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX, RIX, el tiempo de lectura. Las fórmulas de grado (Crawford, SOL), el grado de consenso y RIX se interpretan como una etapa del sistema escolar español y la edad del lector; la facilidad de lectura, Legibilidad µ y LIX, como una banda de su propia escala; Gutiérrez de Polini y el tiempo de lectura no tienen escala. `readability_preset` fija los coeficientes de la facilidad de lectura y su escala, de la que el grado de consenso también toma un grado; las demás fórmulas no dependen de él. Los números no cuentan como palabras. En un texto de menos de 30 oraciones las fórmulas son inestables, y en un texto que ha perdido la puntuación no significan nada: la respuesta advierte de ambas cosas.

</div>

<div class="metric-card" markdown>

### Diversidad léxica { #diversity }

`diversity` · [DiversityStats](https://sergeyshk.github.io/esTS/es/stats/diversity_stats/)
{ .metric-meta }

TTR y sus correcciones, MATTR, MSTTR, MTLD y sus variantes, HD-D, los índices de Simpson, de Yule y de Honoré, la Z de Orlov, la entropía, las leyes de Zipf y de Heaps, las ráfagas de las palabras frecuentes, sobre las formas de las palabras en minúsculas. En un texto de menos de 50 palabras las medidas son inestables, y en un texto de menos de 200 palabras los textos se comparan mejor por MATTR, MTLD y HD-D: la respuesta lo advierte.

</div>

<div class="metric-card" markdown>

### Morfología { #morph }

`morph` · [MorphStats](https://sergeyshk.github.io/esTS/es/stats/morph_stats/)
{ .metric-meta }

Las categorías gramaticales y 15 rasgos gramaticales según esMorph en el contexto de la oración y las proporciones de las formas que marcan el registro: los modos entre las formas personales, el infinitivo, el gerundio y el participio, las formas verbales con clíticos detrás («dámelo») y delante («me lo da»), ser frente a estar, los adverbios en -mente, los diminutivos. El valor de un rasgo es el número de palabras con cada uno de sus valores, etiquetados como en esTS, y `share` da sus proporciones de todas las palabras. El imperativo de tú que tiene la forma del indicativo («Abre la ventana») se lee como indicativo, así que la proporción del imperativo se queda corta para las órdenes.

</div>

<div class="metric-card" markdown>

### Fonoestadística { #phon }

`phon` · [PhonStats](https://sergeyshk.github.io/esTS/es/stats/phon_stats/)
{ .metric-meta }

Las proporciones de vocales, sonantes y obstruyentes sonoras y sordas, la razón de consonantes y vocales, los grupos consonánticos pesados, los hiatos dentro de las palabras y en las uniones de palabras, las uniones abiertas a una sinalefa, las uniones de 4 o más consonantes, la entropía de los patrones de consonantes y vocales de las palabras, la dureza, las sílabas abiertas y la longitud de la sílaba, los índices de aliteración y de asonancia. Se calculan según la transcripción de las palabras en la pronunciación de España: ch, ll, rr y qu son un sonido, la h ninguno. Los índices de aliteración y de asonancia son aleatorios en un texto de menos de 100 palabras, y la respuesta lo advierte.

</div>

<div class="metric-card" markdown>

### Cohesión { #cohesion }

`cohesion` · [CohesionStats](https://sergeyshk.github.io/esTS/es/stats/cohesion_stats/)
{ .metric-meta }

La cohesión a la manera de Coh-Metrix y TAACO: las repeticiones de sustantivos, argumentos y palabras con contenido entre oraciones (contiguas, todos los pares y las dos siguientes) y entre párrafos contiguos, los pronombres y los demostrativos, la información dada, la repetición del tiempo y del modo, los conectores por 1000 palabras por clase (causales, adversativos, concesivos, temporales, aditivos, condicionales, reformuladores) y por tipo. Un párrafo es una línea del texto; con `blank_lines`, la parte del texto entre líneas en blanco. Los conectores se dividen por su lugar: los que enlazan una oración con las anteriores la abren («Sin embargo», «Por lo tanto»), los demás están dentro de la oración, incluidas las conjunciones subordinantes y las preposiciones a su comienzo («Cuando llegó»).

</div>

<div class="metric-card" markdown>

### Estilo { #style }

`style` · [StyleStats](https://sergeyshk.github.io/esTS/es/stats/style_stats/)
{ .metric-meta }

Los indicadores SEO por las formas de las palabras (la náusea clásica y la académica, el contenido de agua, el índice de spam y la naturalidad según la ley de Zipf) y los marcadores léxicos del estilo administrativo: los sustantivos verbales, las preposiciones compuestas («en el marco de»), las expresiones parentéticas, los clichés («dar cumplimiento», «proceder a»). Los indicadores SEO no tienen normas para el español: los textos se comparan entre sí. Están pensados para textos de sitios web de unos cientos de palabras, y en un texto de menos de 200 o de más de 1000 palabras la respuesta lo advierte.

Además de las métricas de esTS el grupo da el número de palabras `n_words`, las formas más frecuentes `top_words` y las palabras con contenido más frecuentes `nausea_words`, por las que se calcula la náusea académica. Los marcadores del estilo administrativo llegan con el número de apariciones `count` y las palabras y expresiones encontradas `found`; un sufijo de los sustantivos verbales capta también sustantivos más raros que no vienen de ningún verbo («pimiento», «vocación»). Los marcadores sintácticos del estilo administrativo están en el grupo [`syntax`](#syntax): para revisar un texto en busca de él, tome ambos grupos.

</div>

<div class="metric-card" markdown>

### Complejidad léxica { #lexical }

`lexical` · [LexicalStats](https://sergeyshk.github.io/esTS/es/stats/lexical_stats/) · diccionario de frecuencias
{ .metric-meta }

La proporción de palabras que están en el diccionario de frecuencias de Google Books Ngram (libros en español de 1980-2019), la frecuencia media (ipm) y su logaritmo sobre todas las palabras y sobre las palabras con contenido, el rango y la dispersión por años, la sorpresa y la perplejidad, las proporciones de palabras de los 1000-10000 lemas más frecuentes, la densidad léxica, las proporciones de los nombres propios y de las abreviaturas. Sin el diccionario el grupo calcula solo las proporciones de las bandas de frecuencia, la densidad léxica y las proporciones de los nombres propios y de las abreviaturas; las demás métricas son `null`, y una advertencia nombra el comando que lo descarga.

</div>

<div class="metric-card" markdown>

### Verso { #verse }

`verse` · [VerseStats](https://sergeyshk.github.io/esTS/es/stats/verse_stats/)
{ .metric-meta }

Los versos y las estrofas, el metro y sus sílabas métricas contadas con sinalefas y con la ley del acento final, los versos fuera del metro y los versos sin sus acentos rítmicos, la proporción de versos rimados (en consonante o en asonante) y los esquemas de rima de las estrofas, las terminaciones agudas, llanas y esdrújulas, las estrofas (cuarteto, redondilla, terceto, lira, décima) y la forma del poema (soneto, romance, silva). Una línea del texto es un verso, una línea en blanco separa las estrofas; el título y el nombre del autor también cuentan como versos, así que conviene quitarlos. Los acentos salen de la ortografía: no hace falta ningún diccionario. Con `seseo` la z, y la c ante e y ante i, riman con la s.

</div>

<div class="metric-card" markdown>

### Sintaxis { #syntax }

`syntax` · [SyntaxStats](https://sergeyshk.github.io/esTS/es/stats/syntax_stats/)
{ .metric-meta }

La sintaxis según el árbol de dependencias de esSyntax: la distancia de las dependencias, la profundidad y la forma del árbol, las palabras antes de la raíz, la valencia del verbo, las cláusulas, las cláusulas subordinadas y de infinitivo, los índices de L2SCA (unidades T, sintagmas verbales, sintagmas coordinados, nominales complejos), las cadenas de coordinación, los modificadores del sustantivo, las cadenas preposicionales y las cadenas de de («el aumento de la eficiencia del uso de los recursos»), las cláusulas de participio y de gerundio, la pasiva con ser y con se, el se impersonal, los infinitivos, las negaciones, los predicados escindidos («llevar a cabo», «hacer una revisión»), el orden de los sujetos y de los objetos, la semejanza de las oraciones contiguas, la razón de sustantivos y verbos. Una cláusula de infinitivo («quiere salir», «salió para ayudar») es una cláusula propia, pero no subordinada, mientras que una perífrasis («puede salir», «tiene que venir») es una sola cláusula. El analizador toma la mayor parte de los se impersonales («se vive bien») por el se de la pasiva o de un verbo pronominal, así que el número de las oraciones impersonales sale bajo: se lee junto con el de las pasivas con se.

</div>

<div class="metric-card" markdown>

### Fórmulas de otros idiomas { #unadapted_readability }

`unadapted_readability` · [UnadaptedReadabilityStats](https://sergeyshk.github.io/esTS/es/stats/unadapted_readability_stats/)
{ .metric-meta }

Fórmulas de legibilidad del inglés, del alemán y del italiano con sus coeficientes originales: FORCAST, Linsear Write, Powers-Sumner-Kearl, EFLAW, cuatro Wiener Sachtextformeln, Dickes-Steiwer, Gulpease, Fucks, Strain, ELF y Wheeler-Smith. Se calculan a partir de las letras y las sílabas de las palabras españolas sin calibración: los valores comparan textos en español entre sí y con otras herramientas, pero no dan un grado español ni tienen escala. Una palabra española tiene más sílabas que una inglesa, así que las fórmulas por sílabas leen un texto en español como más difícil, y la respuesta lo advierte. La descripción de cada fórmula nombra su idioma y su dirección: cuanto mayor, más difícil o más fácil es el texto.

</div>

## Resultado { #result }

Una clave por cada grupo pedido y `warnings`. Una estadística de un grupo es un objeto con los campos:

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `value` | `number` / `string` / `object` | Valor; `null`, la estadística no está definida en este texto |
| `share` | `number` / `object` | Proporción de todas las palabras o de todos los caracteres, si la hay |
| `interpretation` | `string` | Interpretación según una escala de esTS, si hay escala: la etapa escolar y la edad del lector, la banda de la escala INFLESZ |
| `count` | `integer` | Para los marcadores del estilo administrativo del grupo `style`: el número de apariciones |
| `found` | `object` | Para los marcadores del estilo administrativo del grupo `style`: las palabras y las expresiones encontradas con sus frecuencias, hasta las 20 más frecuentes |
| `description` | `string` | Qué calcula la estadística; no está con `descriptions=false` |

Con `per_text` la respuesta tiene las claves `per_text` y `warnings`. En `per_text`:

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `stats` | `array[string]` | Las estadísticas pedidas |
| `rows` | `array[object]` | Una fila por texto: el enlace `path`, el título `title` y los valores por las claves «grupo.clave», `null` donde el grupo no da la estadística; las filas se limitan a unos 40 000 caracteres, y una advertencia dice cuántas se muestran |
| `summary` | `object` | Un resumen de cada estadística sobre todos los textos: `n` - cuántos textos la tienen; para los números, la media `mean`, el menor `min` y el mayor `max`; para las cadenas (el metro), las frecuencias de los valores `counts`; para los diccionarios (las categorías gramaticales, los esquemas de rima), las frecuencias sumadas `totals`, hasta las 20 más frecuentes |

Una advertencia común a varios textos llega una vez con el número de los textos, y las cifras distintas en ella como un intervalo («Sentences in the text: 1-3, fewer than 30... (texts: 30)»).
