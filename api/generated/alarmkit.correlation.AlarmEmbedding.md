> Unsupervised embedding of alarms from their contexts (“alarm2vec”). Alarms are treated as the words of a language and the traces or floods as its sentences (Cai et al., 2019): two alarms are similar if they occur in the same…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.AlarmEmbedding.html

# alarmkit.correlation.AlarmEmbedding

classalarmkit.correlation.AlarmEmbedding(*n_components=8*, *window=3*, *min_count=5*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#AlarmEmbedding)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Unsupervised embedding of alarms from their contexts (“alarm2vec”).

Alarms are treated as the words of a language and the traces or floods as its sentences (Cai et al., 2019): two alarms are similar if they occur in the same contexts, even if they never occur together. The co-occurrence counts within a window of `window` positions are turned into positive pointwise mutual information and factorised by a truncated SVD, which is the closed-form counterpart of the skip-gram word2vec model and needs no training loop.

Parameters:

**n_components**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**window**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Context: this many events before and after.

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Alarms seen fewer times are ignored.

Attributes:

**states_**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)

**embedding_**`DataFrame``of``shape` (`n_states`, `n_components`)

Examples

```
>>> seqs = [["a", "x", "b"], ["a", "y", "b"]] * 10 + [["c", "z", "d"]] * 10
>>> e = AlarmEmbedding(n_components=6, window=1, min_count=1).fit(seqs)
>>> e.most_similar("x", 1)[0][0]
'y'

```

similarity()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#AlarmEmbedding.similarity)

Cosine similarity of the embedding vectors.

transform(*X*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#AlarmEmbedding.transform)

Mean embedding vector of every sequence (a dense feature vector for any classifier).

## Examples using `alarmkit.correlation.AlarmEmbedding`

!

[Which alarms belong together? Similarity maps, clusters and embeddings](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)

Which alarms belong together? Similarity maps, clusters and embeddings
