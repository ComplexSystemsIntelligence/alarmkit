> Pairwise similarity of the columns of a binary matrix. With a the number of rows where both are 1, b, c where only one of them, d where none: sorgenfrei a^2/((a+b)(a+c)) (best of 22 measures in Yang et al. 2013)

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.binary_similarity.html

# alarmkit.correlation.binary_similarity

alarmkit.correlation.binary_similarity(*B*, *method='jaccard'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#binary_similarity)

Pairwise similarity of the columns of a binary matrix.

With $a$ the number of rows where both are 1, $b$, $c$ where only one of them, $d$ where none:

- `jaccard`$a/(a+b+c)$

- `sorgenfrei`$a^2/((a+b)(a+c))$ (best of 22 measures in Yang et al. 2013)

- `ochiai` (cosine) $a/\sqrt{(a+b)(a+c)}$

- `dice`$2a/(2a+b+c)$

- `kulczynski`$\tfrac12(a/(a+b)+a/(a+c))$

- `russell_rao`$a/n$

- `phi` Pearson correlation of the binary columns

```
>>> import pandas as pd
>>> B = pd.DataFrame({"x": [1, 1, 0, 0], "y": [1, 0, 0, 0]})
>>> float(binary_similarity(B, "jaccard").loc["x", "y"]), float(binary_similarity(B, "sorgenfrei").loc["x", "y"])
(0.5, 0.5)

```
