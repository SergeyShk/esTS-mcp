# Concordancia KWIC

``` {.python .signature}
kwic(keyword, text="", path=null, window=5, by_lemma=false, limit=50)
```

Todas las apariciones de una palabra o de una expresión con el contexto a la izquierda y a la derecha: una concordancia con la que el agente cita el texto palabra por palabra (un salto de línea llega como un espacio) y ve cómo se usa una palabra. Las palabras se comparan sin distinguir mayúsculas y minúsculas, y la tilde forma parte de la palabra: «solo» no encuentra «sólo». Con `by_lemma` las palabras se comparan por los lemas de esMorph en el contexto de la oración: «razón» encuentra «razones», y una palabra de la consulta se toma por cualquier lema de sus análisis, así que «vino» encuentra tanto el vino como las formas de venir. Una expresión no cruza el final de una oración. Los textos de un [enlace de consulta](find_texts.md) se recorren uno a uno: una línea nombra su texto, y el contexto no pasa al siguiente. Cómo se encuentran las apariciones se describe en la página de esTS [Concordancia KWIC](https://sergeyshk.github.io/esTS/es/corpus/kwic/).

Las líneas se limitan con el parámetro `limit` y con el tamaño de la respuesta, unos 40 000 caracteres de líneas; si no se muestran todas las apariciones, una advertencia dice cuántas hay.

Errores: los [comunes a las herramientas](index.md#errors) y una palabra clave sin palabras.

=== "Llamada"

    ``` json
    {
      "name": "kwic",
      "arguments": {
        "keyword": "razón",
        "text": "La razón de la sinrazón que a mi razón se hace, de tal manera mi razón enflaquece, que con razón me quejo de la vuestra fermosura. Y también cuando leía: ...los altos cielos que de vuestra divinidad divinamente con las estrellas os fortifican, y os hacen merecedora del merecimiento que merece la vuestra grandeza.\n\nCon estas razones perdía el pobre caballero el juicio, y desvelábase por entenderlas y desentrañarles el sentido, que no se lo sacara ni las entendiera el mesmo Aristóteles, si resucitara para sólo ello.",
        "window": 3,
        "by_lemma": true
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "n_matches": 5,
      "matches": [
        {"left": "La", "keyword": "razón", "right": "de la sinrazón"},
        {"left": "que a mi", "keyword": "razón", "right": "se hace, de"},
        {"left": "tal manera mi", "keyword": "razón", "right": "enflaquece, que con"},
        {"left": "enflaquece, que con", "keyword": "razón", "right": "me quejo de"},
        {"left": "grandeza. Con estas", "keyword": "razones", "right": "perdía el pobre"}
      ],
      "warnings": []
    }
    ```

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `keyword` | `string` | - | Palabra o expresión |
| `text` | `string` | `""` | Texto |
| `path` | `string` | `null` | Ruta absoluta a un archivo con el texto o un [enlace](find_texts.md) `ests://datasets/...` en lugar de `text` |
| `window` | `integer` | `5` | Número de palabras de contexto a cada lado, hasta 50 |
| `by_lemma` | `boolean` | `false` | Encontrar todas las formas de la palabra por su lema |
| `limit` | `integer` | `50` | Número máximo de líneas en la respuesta, hasta 500 |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `n_matches` | `integer` | Número de apariciones |
| `matches` | `array[object]` | Las líneas en el orden del texto: el contexto izquierdo `left`, la aparición `keyword` tal como está escrita en el texto y el contexto derecho `right`; una línea de un [enlace de consulta](find_texts.md) con varios textos tiene también el enlace `path` y el título `title` de su texto |
| `warnings` | `array[string]` | El texto no está en español, no se muestran todas las apariciones, no hay apariciones de una forma de la palabra |
