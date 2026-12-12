"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("alarmkit.log", "Alarm logs and episodes", "AlarmLog, Episode and EpisodeSet: the data model of alarm and event logs."),
    ("alarmkit.config", "Configuration and hierarchy",
     "Master alarm database, ISA-18.2 priority matrix and the ISA-95 plant hierarchy."),
    ("alarmkit.datasets", "Data sets", "The benchmark plant simulator, the alkylation-plant log and readers of public data sets."),
    ("alarmkit.kpi", "Performance metrics", "ISA-18.2 / EEMUA 191 load metrics and the seven categories of alarm KPIs."),
    ("alarmkit.preprocessing", "Cleaning and features",
     "Chattering, fleeting and standing alarms, run-length and duration filters, process-data features."),
    ("alarmkit.design", "Alarm design", "FAR/MAR/EDD analysis, delay-timers and deadbands, decision-tree, PCA and mode-based alarms."),
    ("alarmkit.correlation", "Correlated alarms", "Binary similarity measures, lagged correlation and alarm clustering."),
    ("alarmkit.causality", "Causality and propagation", "Propagation networks, dependency, lift and transfer entropy."),
    ("alarmkit.patterns", "Temporal patterns and suppression",
     "Multi-temporal and hierarchical sequence mining, suppression rules, grammar compression."),
    ("alarmkit.floods", "Alarm floods", "Detection, Smith-Waterman alignment, clustering and (early) classification of floods."),
    ("alarmkit.prediction", "Prediction", "Next-alarm and progression predictors, predictive alarms, the LSTM classifier."),
    ("alarmkit.diagnosis", "Fault diagnosis", "Fault isolation from alarms, fault complexity and the analysis of embeddings."),
    ("alarmkit.operator", "Operator support", "Operator actions, process maps and action recommendation."),
    ("alarmkit.hmi", "Operator displays", "Workflows, display coefficient and data-driven design of operator displays."),
    ("alarmkit.rationalization", "Rationalisation", "Rationalisation worksheet and before-after comparison."),
    ("alarmkit.mlops", "Operation and MLOps", "Time-aware validation, model cards, drift monitoring, online assistant, benchmark."),
    ("alarmkit.llm", "Language models", "Evidence-grounded situation context, prompts and operator explanations."),
    ("alarmkit.viz", "Visualization", "Timelines, EEMUA charts, alarm-rate plots, heatmaps, networks, alignments and more."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "",
             "The public API of ``alarmkit`` by module. Every estimator follows the scikit-learn "
             "conventions; the notation is the one of the :doc:`book <../book>`.", "",
             ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"{title}", "=" * len(title), "", f".. currentmodule:: {modname}", "",
                 f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"),
                                     ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
