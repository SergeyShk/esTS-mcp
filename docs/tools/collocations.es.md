# Colocaciones

``` {.python .signature}
collocations(text="", path=null, window=5, measure="logdice", min_freq=2, node=null, side=null, lemmatize=true, top_n=20)
```

Las colocaciones son pares de palabras que aparecen juntas más a menudo que por azar: expresiones fijas, términos, la compañía de una palabra (`node`). Un par está ordenado: la palabra derecha está como mucho `window` palabras después de la izquierda. Con `lemmatize` se comparan los lemas de esMorph en el contexto de la oración: «estado de ánimo» y «estados de ánimo» son un mismo par, y la palabra `node` se busca por un solo lema: su forma, si es un lema que aparece en el texto (salvo que todas las apariciones de la forma tengan otro lema y sean más numerosas), y si no, el lema más frecuente de sus apariciones («vino» es el vino en un texto sobre el vino y venir en un texto donde alguien «vino a casa»); si la forma tiene allí también otros lemas, una advertencia dice cuántas apariciones no se cuentan. Las definiciones y las fórmulas de las medidas están en la página de esTS [Colocaciones](https://sergeyshk.github.io/esTS/es/corpus/collocations/).

La frecuencia del par `freq_pair` es el número de pares de posiciones en los que la palabra derecha está dentro de la ventana después de la izquierda. Una palabra repetida dentro de la ventana da varios pares, así que `freq_pair` puede superar la frecuencia de una palabra, y un par así es una repetición y no una expresión fija. Los textos de un [enlace de consulta](find_texts.md) se leen por separado: un par no se forma con palabras de dos textos.

Errores: los [comunes a las herramientas](index.md#errors), un texto sin palabras, un `node` que no es una sola palabra y `side` sin `node`.

En el soneto de Góngora «Mientras por competir con tu cabello» la mayoría de los pares se reúnen en torno a «cuello», la palabra que cierra los cuartetos y abre la enumeración «goza cuello, cabello, labio y frente»:

=== "Llamada"

    ``` json
    {
      "name": "collocations",
      "arguments": {
        "text": "Mientras por competir con tu cabello,\noro bruñido al sol relumbra en vano;\nmientras con menosprecio en medio el llano\nmira tu blanca frente el lilio bello;\n\nmientras a cada labio, por cogello,\nsiguen más ojos que al clavel temprano,\ny mientras triunfa con desdén lozano\nde el luciente cristal tu gentil cuello,\n\ngoza cuello, cabello, labio y frente,\nantes que lo que fue en tu edad dorada\noro, lilio, clavel, cristal luciente,\n\nno sólo en plata o vïola troncada\nse vuelva, mas tú y ello juntamente\nen tierra, en humo, en polvo, en sombra, en nada.",
        "top_n": 5
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "n_words": 97,
      "measure": "logdice: logDice (Rychlý 2008): the higher, the stronger the pair, independent of the size of the text; a pair that always stands side by side gets 11.7, the maximum 14 goes to a pair found at every distance in the window, below zero is a weak link",
      "collocations": [
        {
          "left": "gentil",
          "right": "cuello",
          "freq_left": 1,
          "freq_right": 2,
          "freq_pair": 2,
          "score": 12.09
        },
        {
          "left": "antes",
          "right": "que",
          "freq_left": 1,
          "freq_right": 3,
          "freq_pair": 2,
          "score": 11.68
        },
        {
          "left": "cristal",
          "right": "cuello",
          "freq_left": 2,
          "freq_right": 2,
          "freq_pair": 2,
          "score": 11.68
        },
        {
          "left": "cuello",
          "right": "cabello",
          "freq_left": 2,
          "freq_right": 2,
          "freq_pair": 2,
          "score": 11.68
        },
        {
          "left": "cuello",
          "right": "labio",
          "freq_left": 2,
          "freq_right": 2,
          "freq_pair": 2,
          "score": 11.68
        }
      ],
      "warnings": []
    }
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `text` | `string` | `""` | Texto |
| `path` | `string` | `null` | Ruta absoluta a un archivo con el texto o un [enlace](find_texts.md) `ests://datasets/...` en lugar de `text` |
| `window` | `integer` | `5` | Distancia máxima entre las palabras de un par, de 1 a 10; 1, palabras contiguas |
| `measure` | `string` | `"logdice"` | Medida de asociación: `logdice`, `mi`, `mi3`, `t_score`, `dice`, `log_likelihood`, `npmi`, `min_sensitivity`; `logdice` no depende del tamaño del texto, `mi` sobrevalora los pares raros, `mi3` y `t_score` favorecen los frecuentes |
| `min_freq` | `integer` | `2` | Frecuencia mínima del par `freq_pair` |
| `node` | `string` | `null` | Palabra cuya compañía se busca; sin dar, todos los pares |
| `side` | `string` | `null` | Lado de la compañía de `node`: `left`, las palabras antes de ella, `right`, después; sin dar, ambos lados |
| `lemmatize` | `boolean` | `true` | Comparar los lemas |
| `top_n` | `integer` | `20` | Número de pares en la respuesta, hasta 200 |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `n_words` | `integer` | Número de palabras del texto |
| `measure` | `string` | La medida y cómo leer sus valores |
| `collocations` | `array[object]` | Los pares por medida descendente: la palabra izquierda `left`, la derecha `right`, sus frecuencias `freq_left` y `freq_right`, la frecuencia del par `freq_pair` y el valor de la medida `score` |
| `warnings` | `array[string]` | El texto no está en español, la palabra `node` no está en el texto o su forma tiene allí otros lemas, no hay pares con esa frecuencia, pares que pueden aparecer juntos por azar (`log_likelihood`) |
