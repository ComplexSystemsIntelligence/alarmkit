> Data-driven alarm management in Python: KPIs, nuisance-alarm reduction, alarm design, correlation and causality, temporal patterns and suppression rules, alarm floods, prediction, fault diagnosis, operator support and MLOps, scikit-learn compatible.

Source: https://complexsystemsintelligence.github.io/alarmkit/

# alarmkit: data-driven alarm management in Python

![alarmkit](https://complexsystemsintelligence.github.io/alarmkit/_images/banner.png)

**alarmkit** covers the alarm management lifecycle of ISA-18.2 / IEC 62682 with data. It measures the performance of an alarm system, removes nuisance alarms, designs informative alarms, finds correlated alarms and the paths along which malfunctions spread, mines temporal patterns and suppression rules, detects and classifies alarm floods, predicts alarms, isolates faults, learns from the actions of the operators, and brings the models into operation with time-aware validation, model cards, drift monitoring, an online assistant and evidence-grounded explanations by language models. Every model is a scikit-learn estimator.

```python
import alarmkit as ak

plant = ak.datasets.load_plant(days=28)
print(ak.kpi.load_metrics(plant.log))
clean = ak.ChatterFilter().fit_transform(plant.log)
floods = ak.detect_floods(clean)

```

The package collects the alarm-management research of the University of Pannonia, in particular the PhD thesis of Gyula Dörgő (2021) and the process-mining and compression work of László Bántay, and places it among the methods of the wider literature. The [example gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/index.html) reproduces every figure of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book.html).

Installation

`pipinstallalarmkit`

[Installation](https://complexsystemsintelligence.github.io/alarmkit/installation.html)

Example gallery

37 runnable examples on the benchmark plant and the alkylation-plant log.

[Gallery of examples](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/index.html)

API reference

Eighteen modules, from the alarm log to the online assistant.

[API reference](https://complexsystemsintelligence.github.io/alarmkit/api/index.html)

The book

*Data-Driven Alarm Management in Python* (CC BY 4.0).

[The book](https://complexsystemsintelligence.github.io/alarmkit/book.html)

Citing

The toolbox and the original publications.

[Citing](https://complexsystemsintelligence.github.io/alarmkit/citing.html)

Changelog

What is new in each version.

[Changelog](https://complexsystemsintelligence.github.io/alarmkit/changelog.html)
