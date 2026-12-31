# Dispersión de las palabras

``` {.python .signature}
dispersion(text="", path=null, words=null, parts=10, lemmatize=true, top_n=20)
```

La dispersión dice cuán uniformemente se reparte una palabra por el texto: distingue una palabra que recorre todo el texto de una palabra concentrada en un solo lugar, aunque su frecuencia no lo haga. El texto se divide en `parts` partes de tamaño aproximadamente igual, mientras que los textos de un [enlace de consulta](find_texts.md) son partes por sí mismos: la medida muestra si una palabra recorre los textos del corpus. Para cada palabra se calculan las medidas de Gries y otras medidas de dispersión. Las definiciones y las fórmulas de las medidas están en la página de esTS [Dispersión de las palabras](https://sergeyshk.github.io/esTS/es/corpus/dispersion/).

Una palabra con una frecuencia menor que el número de partes no puede caer en todas las partes, y sus medidas muestran concentración incluso con el reparto más uniforme: la respuesta advierte de esas palabras. Una palabra ausente del texto tiene frecuencia 0 y medidas `null`. Con `lemmatize` una palabra de `words` se cuenta por un solo lema, como `node` de [`collocations`](collocations.md), y `word` en la respuesta es ese lema.

Errores: los [comunes a las herramientas](index.md#errors), un texto sin palabras, más partes que palabras y una palabra de `words` que no es una sola palabra.

En un párrafo del primer capítulo del Quijote «caballero» aparece desde la primera oración hasta la última, mientras que «Amadís», solo en la disputa sobre el mejor caballero que cierra el párrafo:

=== "Llamada"

    ``` json
    {
      "name": "dispersion",
      "arguments": {
        "text": "Con estas razones perdía el pobre caballero el juicio, y desvelábase por entenderlas y desentrañarles el sentido, que no se lo sacara ni las entendiera el mesmo Aristóteles, si resucitara para sólo ello. No estaba muy bien con las heridas que don Belianís daba y recebía, porque se imaginaba que, por grandes maestros que le hubiesen curado, no dejaría de tener el rostro y todo el cuerpo lleno de cicatrices y señales. Pero, con todo, alababa en su autor aquel acabar su libro con la promesa de aquella inacabable aventura, y muchas veces le vino deseo de tomar la pluma y dalle fin al pie de la letra, como allí se promete; y sin duda alguna lo hiciera, y aun saliera con ello, si otros mayores y continuos pensamientos no se lo estorbaran. Tuvo muchas veces competencia con el cura de su lugar —que era hombre docto, graduado en Sigüenza—, sobre cuál había sido mejor caballero: Palmerín de Ingalaterra o Amadís de Gaula; mas maese Nicolás, barbero del mesmo pueblo, decía que ninguno llegaba al Caballero del Febo, y que si alguno se le podía comparar, era don Galaor, hermano de Amadís de Gaula, porque tenía muy acomodada condición para todo; que no era caballero melindroso, ni tan llorón como su hermano, y que en lo de la valentía no le iba en zaga.",
        "words": ["caballero", "Amadís"],
        "parts": 4
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "n_words": 224,
      "n_parts": 4,
      "words": [
        {
          "word": "caballero",
          "freq": 4,
          "dp": 0.25,
          "dp_norm": 0.3333,
          "juilland_d": 0.5918,
          "carroll_d2": 0.75,
          "rosengren_s": 0.7286,
          "kl_divergence": 0.5
        },
        {
          "word": "amadís",
          "freq": 2,
          "dp": 0.5,
          "dp_norm": 0.6667,
          "juilland_d": 0.4226,
          "carroll_d2": 0.5,
          "rosengren_s": 0.5,
          "kl_divergence": 1.0
        }
      ],
      "warnings": [
        "The frequency of the words is below the number of parts (4): amadís. Such a word cannot get into every part, and the measures of dispersion show concentration even with the most even spread; for them decrease parts"
      ]
    }
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `text` | `string` | `""` | Texto |
| `path` | `string` | `null` | Ruta absoluta a un archivo con el texto o un [enlace](find_texts.md) `ests://datasets/...` en lugar de `text` |
| `words` | `array[string]` | `null` | Palabras cuya dispersión se busca, hasta 200; sin dar, las palabras más frecuentes |
| `parts` | `integer` | `10` | Número de partes del texto, de 2 a 100; los textos de un enlace de consulta son las partes |
| `lemmatize` | `boolean` | `true` | Comparar los lemas: las formas de una palabra cuentan como una sola palabra |
| `top_n` | `integer` | `20` | Número de las palabras más frecuentes si no se da `words`, hasta 200 |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `n_words` | `integer` | Número de palabras del texto |
| `n_parts` | `integer` | Número de partes: `parts` o el número de textos del enlace de consulta |
| `words` | `array[object]` | Las palabras en el orden de la petición o por frecuencia descendente: la palabra `word`, la frecuencia `freq` y las medidas de dispersión de abajo |
| `warnings` | `array[string]` | El texto no está en español, hay palabras que no están en el texto o cuyas formas tienen allí otros lemas, las frecuencias de palabras son menores que el número de partes |

| Medida | Valores |
| :----- | :------ |
| `dp` | Desviación de las proporciones DP de Gries, la medida principal: 0, la palabra se reparte en proporción a los tamaños de las partes; el valor máximo, cerca de 1 - 1/`n_parts`, todas las apariciones en una parte |
| `dp_norm` | DP dividida por su valor máximo posible: 1, todas las apariciones en la parte más pequeña |
| `juilland_d` | D de Juilland: 1, uniforme; 0, en una parte |
| `carroll_d2` | D2 de Carroll según la entropía de la distribución: 1, uniforme; 0, en una parte |
| `rosengren_s` | S de Rosengren: 1, proporcional; cerca de 1/`n_parts`, en una parte |
| `kl_divergence` | Divergencia de Kullback-Leibler en bits: 0, proporcional; crece con la concentración |
