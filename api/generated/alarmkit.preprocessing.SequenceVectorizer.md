> n-grams of consecutive states (order-aware fingerprint of an episode).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.SequenceVectorizer.html

# alarmkit.preprocessing.SequenceVectorizer

classalarmkit.preprocessing.SequenceVectorizer(*ngram_range=(1,2)*, *binary=True*, *min_count=1*, *first_k=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#SequenceVectorizer)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

n-grams of consecutive states (order-aware fingerprint of an episode).

```
>>> v = SequenceVectorizer(ngram_range=(2, 2)).fit([["a", "b", "c"]])
>>> list(v.get_feature_names_out())
['a>b', 'b>c']

```
