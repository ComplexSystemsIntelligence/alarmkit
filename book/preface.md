# Preface

> Alarms are the oldest decision-support system of the process industries. Every distributed control system raises them, every operator depends on them, and every serious accident investigation of the last fifty years has something…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/preface.html

## Preface



Alarms are the oldest decision-support system of the process industries. Every distributed control system raises them, every operator depends on them, and every serious accident investigation of the last fifty years has something to say about them. Yet in most control rooms the alarm system is still the part of the automation that works least well: operators face hundreds of alarms a day, many of which require no action at all, and in an upset the few alarms that matter arrive inside a flood of consequences.

The standards of the field — EEMUA 191, ISA-18.2 and IEC 62682 — describe how an alarm system should be managed over its lifecycle, and they agree that the work must be driven by data: by the alarm and event logs that the control system records and by the process data behind them. What they do not provide are the methods to turn these data into decisions. This book collects such methods, from the simple counts that every alarm report contains to sequence mining, alignment, causality analysis and recurrent neural networks, and implements all of them in one open-source Python package, alarmkit.

The book grew out of the doctoral work of Gyula Dörgő on machine learning techniques for alarm management [[1]] and the research that followed it at the University of Pannonia: the measurement of alarm-system quality, the design of informative alarms with decision trees, the multi-temporal and hierarchical mining of alarm sequences, alarm suppression rules, the analysis of recurrent networks trained for fault isolation, the process mining of alarms and operator actions, and the prediction of alarm progression by compression and alignment. Around these methods the package collects the established tools of the field — chatter indices, delay-timer design, similarity colour maps, transfer entropy, alarm-flood alignment and classification — and the machinery that a practical deployment needs: validation in time, model cards, monitoring of drift, an online assistant and an interface to language models that keeps them grounded in evidence.

Two choices shape the package. First, everything follows the conventions of scikit-learn: estimators are configured in their constructor, learn in fit and compose in pipelines, so that alarm management can use the whole machine-learning ecosystem of Python. Second, every method can be tried on data with a known ground truth. The package contains a simulator of a reaction–separation plant that produces process data, alarms, acknowledgements, shelving and operator actions for weeks of operation, together with the record of which fault was active when. It also contains the anonymised alarm and operator-action log of an industrial alkylation plant.

The book is written for engineers who manage alarm systems, for data scientists who work with industrial event data, and for students of process systems engineering. Each chapter introduces a task of alarm management, explains the methods on a small example, shows how to run them with the package, and discusses what the results mean and where they fail. Every computed figure and every code listing comes from an example script of the package, so that each result can be reproduced and adapted to another plant.

We thank the colleagues of the MOL Group for the industrial problems and the data, Ahmet Palazoglu for his supervision of the doctoral work, and the members of the HUN-REN–PE Complex Systems Monitoring Research Group for many discussions.

Veszprém, December 2026 Gyula Dörgő, László Bántay, János Abonyi
