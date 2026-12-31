# Comparación de corpus

``` {.python .signature}
compare_texts(a=[], b=[], a_paths=[], b_paths=[], window=null, whole_texts=false, top_n=15)
```

La comparación de dos corpus por los rasgos de estilo: para la atribución de autoría, para comparar géneros y traducciones, textos humanos y de modelos. Los textos se cortan en ventanas de `window` palabras, para cada ventana se calculan 199 rasgos de esTS, y se comparan las distribuciones de cada rasgo en los corpus A y B. El análisis sintáctico se lleva la mayor parte del tiempo: dos corpus de 250 000 caracteres cada uno se comparan en unos 6 segundos; de 500 000, en unos 12. Con `whole_texts` se comparan los textos enteros, sin ventanas. Los rasgos y las estadísticas de la comparación están en la página de esTS [Comparación de corpus](https://sergeyshk.github.io/esTS/es/corpus/compare/).

Un texto se corta seguido en ventanas de exactamente `window` palabras; un resto más corto que una ventana y un texto más corto que una ventana quedan fuera de la comparación. La respuesta advierte de esos textos y de una pérdida de más del 10 % de las palabras de un corpus, y una ventana menor pierde menos texto. Cuando se comparan textos enteros, la respuesta advierte si la longitud media de los textos difiere notablemente entre los corpus: los rasgos que dependen de la longitud del texto también difieren por ella.

Cada corpus necesita al menos dos ventanas. Varios textos por corpus son más fiables: las ventanas de un mismo texto no son independientes, y con pocos textos `p_holm` sale demasiado pequeño.

Compare dos textos de longitud parecida, a partir de 1000 palabras: la ventana por defecto da a cada uno al menos 10 ventanas. Con menos de 8 en ambos nada es significativo, y cuantas más ventanas hay, más a menudo difieren hasta los fragmentos de un mismo texto. Con un texto mucho más largo la respuesta aconseja tomar un fragmento de él.

Errores: los [comunes a las herramientas](index.md#errors) y además:

- un corpus está vacío o sus textos no tienen palabras;
- un corpus tiene menos de dos ventanas;
- un corpus es más largo que el límite `ESTS_MCP_MAX_TEXT_LENGTH`: el límite se aplica a la suma de las longitudes de sus textos.

El comienzo y el retrato del protagonista en el Quijote (A) y en Marianela de Galdós (B):

=== "Llamada"

    ``` json
    {
      "name": "compare_texts",
      "arguments": {
        "a": [
          "En un lugar de la Mancha, de cuyo nombre no quiero acordarme, no ha mucho tiempo que vivía un hidalgo de los de lanza en astillero, adarga antigua, rocín flaco y galgo corredor.",
          "Frisaba la edad de nuestro hidalgo con los cincuenta años; era de complexión recia, seco de carnes, enjuto de rostro, gran madrugador y amigo de la caza."
        ],
        "b": [
          "Se puso el sol. Tras el breve crepúsculo vino tranquila y oscura la noche, en cuyo negro seno murieron poco a poco los últimos rumores de la tierra soñolienta, y el viajero siguió adelante en su camino, apresurando su paso a medida que avanzaba la noche.",
          "Era un hombre de mediana edad, de complexión recia, buena talla, ancho de espaldas, resuelto de ademanes, firme de andadura, basto de facciones, de mirar osado y vivo, ligero a pesar de su regular obesidad, y (dígase de una vez aunque sea prematuro) excelente persona por doquiera que se le mirara."
        ],
        "whole_texts": true,
        "top_n": 3
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "window": null,
      "n_windows": {"a": 2, "b": 2},
      "n_texts": {"a": 2, "b": 2},
      "features": [
        {
          "feature": "morph_person_1",
          "mean_a": 0.4167,
          "mean_b": 0.0,
          "median_diff": 0.4167,
          "ci_low": 0.3333,
          "ci_high": 0.5,
          "cliff_delta": 1.0,
          "p_holm": 1.0
        },
        {
          "feature": "morph_p_proclitics",
          "mean_a": 0.0,
          "mean_b": 0.1667,
          "median_diff": -0.1667,
          "ci_low": -0.1667,
          "ci_high": -0.1667,
          "cliff_delta": -1.0,
          "p_holm": 1.0
        },
        {
          "feature": "syntax_p_passive",
          "mean_a": 0.0,
          "mean_b": 0.2083,
          "median_diff": -0.2083,
          "ci_low": -0.25,
          "ci_high": -0.1667,
          "cliff_delta": -1.0,
          "p_holm": 1.0
        }
      ],
      "warnings": [
        "The mean length of a text is 30 words in A and 48 in B: the features that depend on the length of a text (lexical diversity, shares and frequencies of words) differ because of it too; to compare passages of one length, compare by windows (whole_texts=false)",
        "No difference is significant after Holm's correction (p_holm < 0.05): windows in A: 2, in B: 2. So little text does not show that the corpora are alike: it needs more texts, and Cliff's delta is a rough estimate",
        "Beyond top_n there are 23 more features with the same absolute Cliff's delta 1.0: with equal delta the features are ordered by the relative difference of the medians; top_n gives more features"
      ]
    }
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `a` | `array[string]` | `[]` | Textos del primer corpus, hasta 1000 |
| `b` | `array[string]` | `[]` | Textos del segundo corpus, hasta 1000 |
| `a_paths` | `array[string]` | `[]` | Rutas absolutas a archivos con textos del primer corpus o [enlaces](find_texts.md) `ests://datasets/...`, hasta 1000, junto con `a` o en su lugar; un enlace de consulta da todos sus textos como textos separados del corpus |
| `b_paths` | `array[string]` | `[]` | Rutas absolutas a archivos con textos del segundo corpus o enlaces `ests://datasets/...`, hasta 1000, junto con `b` o en su lugar |
| `window` | `integer` | `null` | Tamaño de la ventana en palabras, de 100 a 10 000; sin dar, como mucho 1000 y tal que cada corpus tenga al menos 10 ventanas y el texto más corto se divida en al menos dos, pero no menos de 100 |
| `whole_texts` | `boolean` | `false` | Comparar los textos enteros, sin ventanas; hacen falta al menos dos textos por corpus |
| `top_n` | `integer` | `15` | Número de rasgos con la mayor diferencia, hasta 200 |

## Rasgos { #features }

| Prefijo | Rasgos |
| :------ | :----- |
| `basic_` | Proporciones de palabras largas, complejas, simples, monosílabas y polisílabas, de letras, espacios y signos, letras y sílabas por palabra |
| `readability_` | Fórmulas de legibilidad y el grado de consenso |
| `diversity_` | Medidas de diversidad léxica |
| `morph_` | Proporciones de las categorías gramaticales y de los rasgos de un solo valor entre todas las palabras (`morph_pos_NOUN`, `morph_polarity_Neg`) y de los valores de los demás rasgos entre las palabras que los llevan (`morph_mood_Sub`, `morph_tense_Imp`); proporciones del infinitivo, el gerundio, el participio, los clíticos, ser, los adverbios en -mente y los diminutivos (`morph_p_enclitics`) |
| `sents_` | Longitud media de la oración en palabras, su desviación típica, su coeficiente de variación y la autocorrelación de las longitudes contiguas |
| `punct_` | Signos por tipo por 1000 palabras y la proporción de los signos de apertura ¿ y ¡ entre los de interrogación y exclamación (`punct_inverted_share`) |
| `cohesion_` | Estadísticas de cohesión: repeticiones entre oraciones, pronombres, información dada, repetición del tiempo y del modo, conectores por 1000 palabras |
| `syntax_` | Estadísticas del grupo [`syntax`](analyze_text.md#syntax): la distancia de las dependencias, la forma del árbol, las cláusulas y los índices de L2SCA, las cadenas, las cláusulas de participio y de gerundio, la pasiva y se, el orden de las palabras, la semejanza de las oraciones contiguas |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `window` | `integer` | Tamaño de la ventana; `null`, textos enteros |
| `n_windows` | `object` | Número de ventanas en A y en B |
| `n_texts` | `object` | Número de textos en A y en B |
| `features` | `array[object]` | Los rasgos por delta de Cliff absoluta descendente, primero los significativos (`p_holm` < 0,05), con deltas iguales por la diferencia relativa de las medianas, con los campos de abajo |
| `warnings` | `array[string]` | Un corpus no está en español, los textos de los corpus difieren en longitud, textos o sus restos quedan fuera de la comparación, un corpus tiene un solo texto, un texto es mucho más largo que el otro, un corpus tiene muy pocas ventanas, ninguna diferencia es significativa, hay rasgos con la misma delta de Cliff que el último mostrado más allá de `top_n` |

| Campo del rasgo | Descripción |
| :-------------- | :---------- |
| `feature` | Nombre del rasgo |
| `mean_a`, `mean_b` | Medias sobre las ventanas de A y de B |
| `median_diff` | Diferencia de las medianas A - B |
| `ci_low`, `ci_high` | Intervalo bootstrap del 95 % de la diferencia de las medianas; el bootstrap remuestrea textos enteros, y con un solo texto en un corpus el intervalo es `null` |
| `cliff_delta` | Delta de Cliff de -1 a 1: la proporción de pares de ventanas en los que A es mayor menos la proporción en los que es menor; en valor absoluto desde 0,147, efecto pequeño; desde 0,33, mediano; desde 0,474, grande |
| `p_holm` | Valor p de la prueba U de Mann-Whitney con la corrección de Holm por el número de rasgos |
