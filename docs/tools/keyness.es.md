# Palabras clave

``` {.python .signature}
keyness(text="", path=null, reference=null, reference_path=null, measure="log_likelihood", positive=true, min_freq=2, n=1, lemmatize=true, top_n=20)
```

Las palabras clave son las palabras significativamente más frecuentes (o, con `positive=false`, menos frecuentes) en el texto que en una referencia. La referencia por defecto es el diccionario de frecuencias de Google Books Ngram (libros en español de 1980-2019, 63 000 millones de palabras; se descarga con `ests-mcp download`), y entonces la respuesta muestra en qué se aparta el vocabulario del texto de la lengua de hoy: para los primeros párrafos del Quijote son «leer», «caballero», la forma antigua «mesmo», «rocín» y «requiebro». La referencia también puede ser otro texto: `reference` o `reference_path`. Con `n` desde 2 se comparan expresiones de `n` palabras contiguas, solo con un texto de referencia; una expresión no cruza el final de una oración ni el límite de los textos de un [enlace de consulta](find_texts.md). Con `lemmatize` son expresiones de lemas («el casa»): [`kwic`](kwic.md) las encuentra con `by_lemma=true`. Las definiciones y las fórmulas de las medidas están en la página de esTS [Palabras clave](https://sergeyshk.github.io/esTS/es/corpus/keyness/).

Frente al diccionario las palabras del texto se leen en el contexto de sus oraciones y se comparan por los lemas del diccionario: un verbo toma el primero de sus análisis verbales («fue» es ser, también en «fue a casa»), y un nombre propio, el lema de su forma tomada sola, así que un nombre que es también una forma de otra palabra llega como esa palabra («Tomás», tomar). Los números y las palabras con guion, con punto o con letras ajenas al español quedan fuera, y una palabra que no está en el diccionario recibe su frecuencia mínima: los nombres, los términos y las erratas se vuelven palabras clave. Frente a un texto las palabras se comparan en minúsculas. Si la referencia carece de una palabra, Log Ratio es una estimación con la corrección de 0,5 y puede quedar por debajo de cero aunque la palabra sea más frecuente en el texto. El valor p no se corrige por el número de palabras probadas: p < 0,0001 (`g2` desde 15,13) es más fiable.

Errores: los [comunes a las herramientas](index.md#errors) y además:

- no se da ninguna referencia, y el diccionario de frecuencias no está descargado o está dañado;
- no se da ninguna referencia, y el texto no tiene palabras de letras españolas;
- el texto o la referencia no tienen palabras;
- `n` es mayor que 1 sin referencia: el diccionario de frecuencias guarda palabras, no expresiones;
- el texto o la referencia tienen menos de `n` palabras.

El segundo párrafo del Quijote, sobre los libros de caballerías, frente al primero, sobre la vida del hidalgo:

=== "Llamada"

    ``` json
    {
      "name": "keyness",
      "arguments": {
        "text": "Es, pues, de saber que este sobredicho hidalgo, los ratos que estaba ocioso, que eran los más del año, se daba a leer libros de caballerías, con tanta afición y gusto, que olvidó casi de todo punto el ejercicio de la caza, y aun la administración de su hacienda. Y llegó a tanto su curiosidad y desatino en esto, que vendió muchas hanegas de tierra de sembradura para comprar libros de caballerías en que leer, y así, llevó a su casa todos cuantos pudo haber dellos; y de todos, ningunos le parecían tan bien como los que compuso el famoso Feliciano de Silva, porque la claridad de su prosa y aquellas entricadas razones suyas le parecían de perlas, y más cuando llegaba a leer aquellos requiebros y cartas de desafíos, donde en muchas partes hallaba escrito: La razón de la sinrazón que a mi razón se hace, de tal manera mi razón enflaquece, que con razón me quejo de la vuestra fermosura. Y también cuando leía: ...los altos cielos que de vuestra divinidad divinamente con las estrellas os fortifican, y os hacen merecedora del merecimiento que merece la vuestra grandeza.",
        "reference": "En un lugar de la Mancha, de cuyo nombre no quiero acordarme, no ha mucho tiempo que vivía un hidalgo de los de lanza en astillero, adarga antigua, rocín flaco y galgo corredor. Una olla de algo más vaca que carnero, salpicón las más noches, duelos y quebrantos los sábados, lantejas los viernes, algún palomino de añadidura los domingos, consumían las tres partes de su hacienda. El resto della concluían sayo de velarte, calzas de velludo para las fiestas, con sus pantuflos de lo mesmo, y los días de entresemana se honraba con su vellorí de lo más fino. Tenía en su casa una ama que pasaba de los cuarenta, y una sobrina que no llegaba a los veinte, y un mozo de campo y plaza, que así ensillaba el rocín como tomaba la podadera. Frisaba la edad de nuestro hidalgo con los cincuenta años; era de complexión recia, seco de carnes, enjuto de rostro, gran madrugador y amigo de la caza. Quieren decir que tenía el sobrenombre de Quijada, o Quesada, que en esto hay alguna diferencia en los autores que deste caso escriben; aunque, por conjeturas verosímiles, se deja entender que se llamaba Quejana. Pero esto importa poco a nuestro cuento; basta que en la narración dél no se salga un punto de la verdad.",
        "top_n": 3
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "n_words": 190,
      "reference": "Reference text, 217 words",
      "measure": "log_likelihood: log-likelihood G² (Rayson and Garside 2000): the significance of the difference, negative - the word is more frequent in the reference; critical values: 3.84 - p < 0.05, 6.63 - p < 0.01, 10.83 - p < 0.001, 15.13 - p < 0.0001",
      "keywords": [
        {
          "word": "razón",
          "freq_target": 5,
          "freq_reference": 0.0,
          "ipm_target": 26320.0,
          "ipm_reference": 0.0,
          "g2": 7.618,
          "p_value": 0.005779,
          "log_ratio": 3.514,
          "score": 7.618
        },
        {
          "word": "leer",
          "freq_target": 4,
          "freq_reference": 0.0,
          "ipm_target": 21050.0,
          "ipm_reference": 0.0,
          "g2": 6.094,
          "p_value": 0.01356,
          "log_ratio": 3.192,
          "score": 6.094
        },
        {
          "word": "tanto",
          "freq_target": 3,
          "freq_reference": 0.0,
          "ipm_target": 15790.0,
          "ipm_reference": 0.0,
          "g2": 4.571,
          "p_value": 0.03252,
          "log_ratio": 2.777,
          "score": 4.571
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
| `reference` | `string` | `null` | Texto de referencia; sin dar, el diccionario de frecuencias |
| `reference_path` | `string` | `null` | Ruta absoluta a un archivo con el texto de referencia o un enlace `ests://datasets/...` en lugar de `reference`; un enlace de consulta hace de todos sus textos una sola referencia |
| `measure` | `string` | `"log_likelihood"` | Medida de ordenación: `log_likelihood`, `log_ratio`, `chi2`, `diff`, `bic`, `ell`, `odds_ratio`; `log_likelihood`, la significación de la diferencia, `log_ratio`, cuántas veces más frecuente es la palabra |
| `positive` | `boolean` | `true` | Palabras más frecuentes en el texto; `false`, más frecuentes en la referencia |
| `min_freq` | `integer` | `2` | Frecuencia mínima de una palabra allí donde es más frecuente |
| `n` | `integer` | `1` | Longitud de los N-gramas: 1, palabras; 2-3, expresiones de palabras contiguas dentro de una oración; mayor que 1, solo con un texto de referencia |
| `lemmatize` | `boolean` | `true` | Comparar los lemas; frente al diccionario siempre se comparan los lemas |
| `top_n` | `integer` | `20` | Número de palabras en la respuesta, hasta 200 |

## Resultado { #result }

| Campo | Tipo | Descripción |
| :---- | :--- | :---------- |
| `n_words` | `integer` | Número de palabras del texto comparadas con la referencia |
| `reference` | `string` | La referencia |
| `measure` | `string` | La medida de ordenación y cómo leer sus valores |
| `keywords` | `array[object]` | Las palabras por medida descendente con los campos de abajo |
| `warnings` | `array[string]` | El texto o la referencia no están en español, no hay palabras clave, hay palabras clave con `p_value` de 0,05 o más: su diferencia con la referencia puede deberse al azar |

| Campo de la palabra | Descripción |
| :------------------ | :---------- |
| `word` | Palabra o lema; con `n` mayor que 1, una expresión de `n` palabras separadas por espacios |
| `freq_target`, `freq_reference` | Frecuencia en el texto y en la referencia |
| `ipm_target`, `ipm_reference` | Lo mismo por millón de palabras |
| `g2` | Razón de verosimilitud G²: la significación de la diferencia; con signo menos, la palabra es más frecuente en la referencia |
| `p_value` | Valor p de G² |
| `log_ratio` | Log Ratio: el logaritmo binario de la razón de frecuencias, el tamaño del efecto; 1, la palabra es dos veces más frecuente en el texto |
| `score` | Valor de la medida de ordenación |
