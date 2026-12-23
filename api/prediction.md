> Predicting alarms: next alarm, alarm progression, alarms from process data, LSTM models. NextAlarmPredictor — variable-order Markov model of alarm sequences with back-off (a strong, transparent baseline);

Source: https://complexsystemsintelligence.github.io/alarmkit/api/prediction.html

# Prediction

Predicting alarms: next alarm, alarm progression, alarms from process data, LSTM models.

- [`NextAlarmPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.NextAlarmPredictor.html#alarmkit.prediction.NextAlarmPredictor) — variable-order Markov model of alarm sequences with back-off (a strong, transparent baseline);

- [`ProgressionPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.ProgressionPredictor.html#alarmkit.prediction.ProgressionPredictor) — parameter-free prediction of how an alarm sequence continues, by aligning the current sequence to a compressed library of past episodes (Bántay, Sas, Dörgő & Abonyi, I&ECR 2023);

- [`AlarmForecaster`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.AlarmForecaster.html#alarmkit.prediction.AlarmForecaster) — probability that an alarm will be raised within a horizon, from process data (predictive alarms, Varga et al. 2010);

- [`LSTMSequenceClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html#alarmkit.prediction.LSTMSequenceClassifier) — recurrent network with an embedding layer (Dörgő, Pigler & Abonyi, J. Chemometrics 2018), written in numpy, for fault isolation and next-event prediction; its embedding and activities can be analysed with [`EmbeddingAnalysis`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.EmbeddingAnalysis.html#alarmkit.diagnosis.EmbeddingAnalysis).

Next-alarm and progression predictors, predictive alarms, the LSTM classifier.

## Classes

| [`NextAlarmPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.NextAlarmPredictor.html#alarmkit.prediction.NextAlarmPredictor)([max_order, backoff, dedupe]) | Variable-order Markov model of alarm sequences. |
|---|---|
| [`ProgressionPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.ProgressionPredictor.html#alarmkit.prediction.ProgressionPredictor)([n_matches, horizon, ...]) | Predict how an alarm sequence continues by alignment to past episodes. |
| [`AlarmForecaster`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.AlarmForecaster.html#alarmkit.prediction.AlarmForecaster)([alarms, horizon, window, ...]) | Probability that an alarm will be raised within a horizon, from process data. |
| [`LSTMSequenceClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html#alarmkit.prediction.LSTMSequenceClassifier)([embedding_dim, ...]) | Embedding + LSTM + softmax classifier of alarm sequences, in numpy. |

## Functions

| [`next_event_dataset`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.next_event_dataset.html#alarmkit.prediction.next_event_dataset)(sequences[, min_prefix, ...]) | All (prefix, next state) pairs of a collection of sequences. |
|---|---|
| [`top_k_accuracy`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.top_k_accuracy.html#alarmkit.prediction.top_k_accuracy)(model, X, y[, k, proba]) | Share of cases whose true class is among the `k` most probable predictions. |
| [`predict_sequence`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.predict_sequence.html#alarmkit.prediction.predict_sequence)(model, prefix[, horizon, stop]) | Roll a next-event model forward: the most probable continuation of `prefix`. |
| [`event_tree`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.event_tree.html#alarmkit.prediction.event_tree)(model, prefix[, depth, top, ...]) | Tree of the probable continuations of a sequence (Abonyi et al., Complexity 2021). |
| [`sequence_similarity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_similarity.html#alarmkit.prediction.sequence_similarity)(predicted, actual) | Similarity of a predicted and an actual sequence: 1 − normalised edit distance. |
| [`sequence_metrics`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_metrics.html#alarmkit.prediction.sequence_metrics)(predicted, actual) | Scores of predicted against actual continuations (Abonyi et al., 2021). |
