> Alarm sequences of the vinyl-acetate benchmark of Dörgő, Pigler & Abonyi (J. Chemometrics, 2018).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_vam_sequences.html

# alarmkit.datasets.load_vam_sequences

alarmkit.datasets.load_vam_sequences(*dataset='B'*, *relations=False*, *n_events=None*, *keep_empty=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_vam_sequences)

Alarm sequences of the vinyl-acetate benchmark of Dörgő, Pigler & Abonyi (J. Chemometrics, 2018).

2200 multi-temporal sequences that follow eleven controller faults (200 each) of the simulated vinyl-acetate monomer process, in the three encodings of the paper:

- `"A"` – low and high alarms (two states per process variable);

- `"B"` – alarms and warnings (four states);

- `"C"` – as B, with the normal range as a fifth state.

States are named `PV<k>.<LA|LW|N|HW|HA>`. With `relations=True` the temporal predicate that links consecutive events is kept as a symbol of its own between them (`R1`, `R2`, `R4`: the codes of the original files), which is the “with temporal relations” (`/1`) variant of the paper; the default is the `/2` variant without them. `n_events` truncates the sequences to their first events. The labels are the numbers of the faulty control loops. Some faults raise no event at all in some operating states (83 sequences of dataset B); these sequences consist of the single state `"none"` unless `keep_empty=False`.

Examples

```
>>> eps = load_vam_sequences("B")
>>> len(eps), len(set(eps.labels)), eps[0].states[:3]
(2200, 11, ['PV16.HA', 'PV3.LA', 'PV16.LA'])
>>> load_vam_sequences("B", relations=True, n_events=2)[0].states
['PV16.HA', 'R4', 'PV3.LA']

```

## Examples using `alarmkit.datasets.load_vam_sequences`

!

[The recurrent network on its original benchmark](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_04_vam_benchmark.html)

The recurrent network on its original benchmark
