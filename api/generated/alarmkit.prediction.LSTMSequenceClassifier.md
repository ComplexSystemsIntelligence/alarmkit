> Embedding + LSTM + softmax classifier of alarm sequences, in numpy. The architecture of Dörgő, Pigler & Abonyi (2018): every state of the sequence is one-hot encoded and mapped by a linear embedding layer x_t=Wo_t into…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html

# alarmkit.prediction.LSTMSequenceClassifier

classalarmkit.prediction.LSTMSequenceClassifier(*embedding_dim=4*, *n_units=16*, *max_len=10*, *truncate='head'*, *epochs=60*, *batch_size=32*, *learning_rate=0.02*, *l2=0.0001*, *validation_fraction=0.0*, *patience=10*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#LSTMSequenceClassifier)

Bases: `AccuracyScoreMixin`, [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Embedding + LSTM + softmax classifier of alarm sequences, in numpy.

The architecture of Dörgő, Pigler & Abonyi (2018): every state of the sequence is one-hot encoded and mapped by a linear embedding layer $\mathbf{x}_t=\mathbf{W}\mathbf{o}_t$ into $\mathbb{R}^{n_e}$; an LSTM layer of $n_U$ units reads the sequence, and a softmax layer turns the last activity vector $\mathbf{h}_T$ into class probabilities. Sequences are truncated to `max_len` states (`head`: the first states, for early fault isolation; `tail`: the last states, for next-event prediction) and left-padded.

Parameters:

**embedding_dim**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**n_units**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**max_len**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**truncate**{“head”, “tail”}

**epochs, batch_size, learning_rate, l2**`training` (`Adam`)

**validation_fraction**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Hold-out share for early stopping (0 disables it).

**patience**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Attributes:

**vocabulary_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

State → row of the embedding (0: padding, 1: unknown).

**embedding_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)`of``shape` (`n_states`, `embedding_dim`)

Embedding vectors of the known states (in `states_` order).

**states_**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)

**history_**`DataFrame`

Training and validation loss per epoch.

Examples

```
>>> from alarmkit.datasets import make_alarm_sequences
>>> es = make_alarm_sequences(n_per_class=30, n_classes=3, random_state=0)
>>> m = LSTMSequenceClassifier(epochs=40, random_state=0).fit(es[:70], es.labels[:70])
>>> m.score(es[70:], es.labels[70:]) > 0.8
True

```

transform(*X*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#LSTMSequenceClassifier.transform)

Activities $\mathbf{h}_T$ of the LSTM units (the matrix H of the thesis).
