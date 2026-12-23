alarmkit: data-driven alarm management in Python
================================================

.. image:: _static/banner.png
   :alt: alarmkit
   :class: fc-banner

**alarmkit** covers the alarm management lifecycle of ISA-18.2 / IEC 62682 with
data. It measures the performance of an alarm system, removes nuisance alarms,
designs informative alarms, finds correlated alarms and the paths along which
malfunctions spread, mines temporal patterns and suppression rules, detects and
classifies alarm floods, predicts alarms, isolates faults, learns from the actions
of the operators, and brings the models into operation with time-aware
validation, model cards, drift monitoring, an online assistant and
evidence-grounded explanations by language models. Every model is a scikit-learn
estimator.

.. code-block:: python

   import alarmkit as ak

   plant = ak.datasets.load_plant(days=28)
   print(ak.kpi.load_metrics(plant.log))
   clean = ak.ChatterFilter().fit_transform(plant.log)
   floods = ak.detect_floods(clean)

The package collects the alarm-management research of the University of
Pannonia, in particular the PhD thesis of Gyula Dörgő (2021) and the
process-mining and compression work of László Bántay, and places it among the
methods of the wider literature. The :doc:`example gallery <auto_examples/index>`
reproduces every figure of the :doc:`companion book <book>`.

.. toctree::
   :maxdepth: 1
   :hidden:

   installation
   auto_examples/index
   api/index
   book
   choosing
   citing
   changelog

.. grid:: 1 2 2 3
   :gutter: 2

   .. grid-item-card:: Installation
      :link: installation
      :link-type: doc

      ``pip install alarmkit``

   .. grid-item-card:: Example gallery
      :link: auto_examples/index
      :link-type: doc

      37 runnable examples on the benchmark plant and the alkylation-plant log.

   .. grid-item-card:: API reference
      :link: api/index
      :link-type: doc

      Eighteen modules, from the alarm log to the online assistant.

   .. grid-item-card:: The book
      :link: book
      :link-type: doc

      *Data-Driven Alarm Management in Python* (CC BY 4.0).

   .. grid-item-card:: Citing
      :link: citing
      :link-type: doc

      The toolbox and the original publications.

   .. grid-item-card:: Changelog
      :link: changelog
      :link-type: doc

      What is new in each version.
