> Analysis of a trained LSTMSequenceClassifier (thesis ch. 6). PCA of the embedding matrix W: the position of every alarm, and Hotelling’s T^2 as its significance for the classification;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.EmbeddingAnalysis.html

# alarmkit.diagnosis.EmbeddingAnalysis

classalarmkit.diagnosis.EmbeddingAnalysis(*model*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/diagnosis.html#EmbeddingAnalysis)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Analysis of a trained [`LSTMSequenceClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html#alarmkit.prediction.LSTMSequenceClassifier) (thesis ch. 6).

- PCA of the embedding matrix $\mathbf{W}$: the position of every alarm, and Hotelling’s $T^2$ as its significance for the classification;

- similarity of alarms $1-d(\mathbf{w}_i,\mathbf{w}_j)/d_{\max}$ (eq. 6.13) and its dendrogram;

- PCA of the activities $\mathbf{H}$ of the LSTM units: separability of the faults and the number of units actually needed.

activity_pca(*X*, *labels=None*, *n_components=2*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/diagnosis.html#EmbeddingAnalysis.activity_pca)

Scores of the episodes on the principal components of their LSTM activities and the eigenvalues.
