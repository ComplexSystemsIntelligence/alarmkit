> Fault diagnosis from alarms and what the models reveal about the alarm system. The alarms that follow a malfunction form its fingerprint. Classifiers of alarm episodes isolate the fault early;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/diagnosis.html

# Fault diagnosis

Fault diagnosis from alarms and what the models reveal about the alarm system.

The alarms that follow a malfunction form its fingerprint. Classifiers of alarm episodes isolate the fault early; the similarity and complexity of the fingerprints show which faults are hard to tell apart (thesis ch. 4) and the embedding layer of a recurrent classifier maps the alarms into a space where similar alarms lie close and important ones lie far from the origin (thesis ch. 6) — hints for prioritisation and for missing alarms.

Fault isolation from alarms, fault complexity and the analysis of embeddings.

## Classes

| [`AlarmFaultClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.AlarmFaultClassifier.html#alarmkit.diagnosis.AlarmFaultClassifier)([representation, ...]) | Fault isolation from alarm episodes with any scikit-learn classifier. |
|---|---|
| [`EmbeddingAnalysis`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.EmbeddingAnalysis.html#alarmkit.diagnosis.EmbeddingAnalysis)(model) | Analysis of a trained [`LSTMSequenceClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html#alarmkit.prediction.LSTMSequenceClassifier) (thesis ch. |

## Functions

| [`fault_signatures`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_signatures.html#alarmkit.diagnosis.fault_signatures)(episodes[, labels, min_share]) | Alarms that appear in at least `min_share`of the episodes of each fault. |
|---|---|
| [`fault_similarity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_similarity.html#alarmkit.diagnosis.fault_similarity)(episodes[, labels, min_share]) | Jaccard similarity of the alarm sets of the faults (thesis eq. |
| [`first_alarm_types`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.first_alarm_types.html#alarmkit.diagnosis.first_alarm_types)(episodes[, labels]) | Number of different first alarms after each fault (thesis Table 4.7) and the most common one. |
| [`fault_complexity`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_complexity.html#alarmkit.diagnosis.fault_complexity)(patterns, fault_states) | Characterise faults by the frequent sequences that follow them (thesis Table 4.4, Fig. |
| [`alarm_importance`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.alarm_importance.html#alarmkit.diagnosis.alarm_importance)(model, X, y[, alarms, scoring]) | Drop in accuracy when an alarm is removed from all episodes (model-agnostic importance). |
