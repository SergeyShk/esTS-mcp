# Gráficos del texto

``` {.python .signature}
visualize(chart, text="", path=null, words=[], width=800, height=500)
```

Un gráfico de un texto con las visualizaciones de esTS: la respuesta es una imagen PNG y un breve resumen en cifras. El agente muestra la imagen al usuario y saca conclusiones del resumen: una distribución se ve más fácilmente de lo que se lee contada. Las etiquetas de los gráficos están en inglés. Las visualizaciones se describen en la sección de esTS «Visualizaciones», empezando por la página [Ley de Zipf](https://sergeyshk.github.io/esTS/es/visualizers/zipf/).

| `chart` | Qué muestra el gráfico | Resumen |
| :------ | :--------------------- | :------ |
| `zipf` | La ley de Zipf: las frecuencias de las palabras por rango en escala logarítmica con un ajuste de Zipf-Mandelbrot | La pendiente `zipf_alpha` y las palabras más frecuentes |
| `heaps` | La ley de Heaps: el crecimiento del número de palabras distintas con la longitud del texto | El exponente `heaps_beta` |
| `spectrum` | El espectro de frecuencias: cuántas palabras distintas aparecen 1, 2, 3 y más veces | La proporción de hápax `hapax_ratio` |
| `sentence_lengths` | Las longitudes de las oraciones en orden con una media móvil y la distribución | El número de oraciones, la longitud media y la mediana, su desviación típica, la menor y la mayor; la ventana de la media móvil es el 2 % de las oraciones, como mínimo 10, y para un texto más corto que la ventana no hay línea |
| `dispersion` | Los lugares de las `words` en el texto: cada aparición es un trazo | La frecuencia y la DP de Gries de cada palabra (véase [`dispersion`](dispersion.md)) |
| `fingerprinting` | La huella literaria: el TTR de segmentos deslizantes como color, los lugares donde el vocabulario es más pobre o más rico | MATTR |
| `rhythm` | El ritmo de un verso: los versos como filas de sílabas métricas, contadas con sinalefas y con la ley del acento final, con las tónicas resaltadas | El número de versos y el metro; el número de versos de más de 30 sílabas: si son la minoría, la imagen se corta en el más largo de los demás; para la prosa y un texto sin metro, una advertencia de que la imagen muestra las sílabas sin metro |

Las cifras del resumen son las mismas que en los grupos [`diversity`](analyze_text.md#diversity) y [`verse`](analyze_text.md#verse) de `analyze_text`, con las mismas descripciones y la advertencia sobre un texto demasiado corto; `dispersion` añade las advertencias de la herramienta `dispersion`. Las `words` para `dispersion` se comparan como lemas, como en la herramienta `dispersion`. Ningún gráfico necesita datos descargados.

Errores: los [comunes a las herramientas](index.md#errors), un texto sin palabras; para `rhythm`, un texto sin palabras españolas; para `dispersion`, la falta de `words`, una palabra de `words` que no es una sola palabra y un texto de menos de 10 palabras.

![Longitudes de las oraciones en el primer capítulo del Quijote](../img/visualize-sentence-lengths.png)

El resumen de este gráfico: «Sentences: 37; words per sentence - mean 50.76, median 42, standard deviation 27.51, smallest 4, largest 125; the line is the moving average over 10 sentences».

## Parámetros

| Parámetro | Tipo | Por defecto | Descripción |
| :-------- | :--- | :---------- | :---------- |
| `chart` | `string` | - | Gráfico: `zipf`, `heaps`, `spectrum`, `sentence_lengths`, `dispersion`, `fingerprinting`, `rhythm` |
| `text` | `string` | `""` | Texto |
| `path` | `string` | `null` | Ruta absoluta a un archivo con el texto o un [enlace](find_texts.md) `ests://datasets/...` en lugar de `text` |
| `words` | `array[string]` | `[]` | Palabras para `dispersion`, hasta 10 |
| `width` | `integer` | `800` | Ancho de la imagen en píxeles, de 400 a 1200 |
| `height` | `integer` | `500` | Alto de la imagen en píxeles, de 300 a 900 |

## Resultado { #result }

Una imagen PNG del tamaño dado y el texto del resumen. Las últimas líneas del resumen son advertencias, si las hay, por ejemplo, que el texto no está en español.
