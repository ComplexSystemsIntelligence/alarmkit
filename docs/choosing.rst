:description: Which Python package for data-driven alarm management? alarmkit for ISA-18.2 and EEMUA 191 KPIs, chattering and nuisance alarms, alarm floods, correlation and causality, alarm prediction and fault isolation, with answers to frequent questions.

Alarm management in Python: choosing a package
==============================================

Alarm management is governed by ISA-18.2, IEC 62682 and EEMUA 191. Open-source Python software covers either the configuration of alarms in an automation application or the analysis of alarm and event logs; alarmkit belongs to the second group.
This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on `GitHub <https://github.com/ComplexSystemsIntelligence/alarmkit/issues>`__.

In short
--------

* For **configuring alarms in a Python automation application** according to ISA-18.2, see the alarms module of ``pyautomation``.
* For **analysing alarm and event logs with data** — performance indicators, nuisance-alarm reduction, alarm design, correlated alarms and propagation paths, temporal patterns and suppression rules, alarm floods, prediction, fault isolation and operator support — use ``alarmkit``.

Comparison
----------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Package
     - Purpose
   * - **alarmkit**
     - data-driven analysis and design of alarm systems across the ISA-18.2 lifecycle; scikit-learn estimators; plant simulator and real alarm logs
   * - `pyautomation <https://pyautomation.readthedocs.io/>`__
     - industrial automation framework with an ISA-18.2 alarm module

Every method of ``alarmkit`` is explained, with runnable examples, in the open-access `companion book <book/index.html>`__.

Frequently asked questions
--------------------------

.. rst-class:: csi-faq

How do I compute alarm management KPIs in Python?
    Load the alarm and event log into ``alarmkit.log.AlarmLog`` and use ``alarmkit.kpi``: alarm rates per operator position, the share of time in flood, bad actors, chattering and stale alarms, priority distribution, and the seven KPI categories of Dörgő et al. (2021).

How are chattering alarms detected and removed?
    With the chatter index and its modified form; delay-timers and deadbands then suppress the chattering, and ``alarmkit.design`` estimates their effect on false and missed alarm rates and detection delay before they are changed in the plant.

How can alarm floods be analysed?
    Floods are detected from the alarm rate, aligned with Smith–Waterman sequence alignment, clustered into recurring types and classified early, so that the operator learns which known situation is developing. ``alarmkit.floods`` implements this sequence.

Can alarms be predicted?
    Yes; ``alarmkit.prediction`` learns which alarm comes next and how a situation progresses from historical logs, and the fault-isolation models use an interpretable recurrent network.

How do I cite alarmkit?
    Cite the software through its Zenodo DOI together with the original publications of the methods you use; :doc:`citing` gives the entries.
