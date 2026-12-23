> Labelled alarm sequences from fault templates (quick tests and didactic examples). Each class has a characteristic alarm chain;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.make_alarm_sequences.html

# alarmkit.datasets.make_alarm_sequences

alarmkit.datasets.make_alarm_sequences(*n_per_class=50*, *n_classes=5*, *n_alarms=30*, *length=12*, *noise=0.15*, *overlap=0.3*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#make_alarm_sequences)

Labelled alarm sequences from fault templates (quick tests and didactic examples).

Each class has a characteristic alarm chain; every sequence follows its template with random insertions of unrelated alarms (`noise`), occasional swaps of neighbouring alarms and dropped alarms. Templates of different classes share a fraction `overlap` of their alarms, so that the classes are not trivially separable.

Returns:

`EpisodeSet`

Labels `"F1"`, `"F2"`, …; times one second apart with jitter.
