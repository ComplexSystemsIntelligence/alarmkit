> Descriptive features of episodes: size, timing and alarm co-activation. Per episode: number of events, distinct states, duration, mean rate, mean gap;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.EpisodeFeatures.html

# alarmkit.preprocessing.EpisodeFeatures

classalarmkit.preprocessing.EpisodeFeatures(*coactivation=False*, *max_states=60*, *horizon=3600.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#EpisodeFeatures)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Descriptive features of episodes: size, timing and alarm co-activation.

Per episode: number of events, distinct states, duration, mean rate, mean gap; per state of the vocabulary: presence and first-activation offset (s, `horizon` when absent); optionally the presence of simultaneously active pairs (coactivation, needs end times; Manca & Fay 2021).
