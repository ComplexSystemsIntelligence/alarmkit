"""Evidence-grounded language support for operators and alarm engineers.

Large language models can turn the numbers of alarm analytics into short
explanations, handover notes and rationalisation drafts, but in a control
room they must stay grounded: every statement should rest on evidence that
alarmkit computed and the operator can check. This module therefore
separates the two steps:

1. :func:`situation_context` collects the evidence (active alarms with their
   rationalisation records, recent sequence, flood state, similar past
   floods, predictions, recommended actions) into a JSON-ready dictionary with
   identifiers;
2. :func:`build_prompt` writes the instructions (use only the evidence, cite
   the identifiers, say what is unknown), and :class:`OperatorAssistant`
   sends it to any language model given as a plain function
   ``llm(prompt) -> str``.

No API key is handled here: the caller passes a function that already knows
how to reach its model (for example :func:`anthropic_llm`, which reads the key
from the environment). Without a model, the assistant returns a deterministic
template text built from the same evidence.
"""

from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

from .log import AlarmLog, to_timedelta

__all__ = ["situation_context", "build_prompt", "OperatorAssistant", "anthropic_llm"]

_TASKS = {
    "explain": ("Explain the current alarm situation to the control-room operator in at most 120 words: what is "
                "probably happening, which alarms matter most, and what the documented corrective actions are."),
    "handover": "Write a shift-handover note (at most 150 words) from the evidence: load, floods, standing alarms, actions.",
    "rationalize": ("Draft rationalisation notes for the listed alarms: for each, the evidence of the problem and a "
                    "suggested change to discuss in the review meeting."),
}


def _jsonable(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else round(float(x), 4)
    if isinstance(x, (pd.Timestamp,)):
        return x.isoformat()
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return x


def situation_context(log: AlarmLog, now=None, *, window="30min", mad=None, flood_classifier=None,
                      flood_library=None, predictor=None, recommender=None, max_alarms: int = 15) -> dict:
    """Collect the evidence about the situation at ``now`` (default: end of the log).

    Every item carries an id (``A1``, ``A2``... for alarms, ``F1``... for
    similar floods, ``P1``... for predictions, ``R1``... for recommendations)
    that a generated text must cite.
    """
    now = pd.Timestamp(now) if now is not None else log.end_time
    w = to_timedelta(window)
    df = log.to_frame()
    recent = df[(df["start"] > now - w) & (df["start"] <= now)]
    al = recent[recent["kind"].isin(["alarm", "warning"])]
    active = df[df["kind"].isin(["alarm", "warning"]) & (df["start"] <= now) & (df["end"].isna() | (df["end"] > now))]
    madf = mad.to_frame().set_index("alarm") if mad is not None else None
    items = []
    for i, (a, g) in enumerate(al.groupby("alarm", sort=False)):
        if i >= max_alarms:
            break
        rec = {"id": f"A{i + 1}", "alarm": a, "count_in_window": len(g), "first": g["start"].min(),
               "active": a in set(active["alarm"])}
        if "priority" in g and str(g["priority"].iloc[0]):
            rec["priority"] = g["priority"].iloc[0]
        if madf is not None and a in madf.index:
            r = madf.loc[a]
            for k in ("description", "consequence", "corrective_action", "response_time"):
                if k in r and str(r[k]) not in ("", "nan"):
                    rec[k] = r[k]
        items.append(rec)
    rate = len(al[al["start"] > now - pd.Timedelta("10min")])
    ctx = {"time": now, "window": str(w), "alarm_rate_10min": rate, "flood": rate >= 10, "alarms": items,
           "recent_sequence": al["alarm"].tolist()[-20:],
           "recent_actions": recent[recent["kind"] == "action"]["alarm"].tolist()}
    seq = al["alarm"].tolist()
    if flood_classifier is not None and len(seq) >= 3:
        ctx["flood_class"] = str(flood_classifier.predict([seq])[0])
        if flood_library is not None:
            idx, sims = flood_classifier.kneighbors([seq], n_neighbors=3)
            ctx["similar_floods"] = [{"id": f"F{k + 1}", "label": str(flood_library.labels[j]),
                                      "similarity": float(s), "start": flood_library[j].start}
                                     for k, (j, s) in enumerate(zip(idx[0], sims[0]))]
    if predictor is not None and seq:
        probs = predictor.predict_proba([seq])[0]
        top = np.argsort(-probs)[:3]
        ctx["predictions"] = [{"id": f"P{k + 1}", "alarm": str(predictor.classes_[j]), "probability": float(probs[j])}
                              for k, j in enumerate(top)]
    if recommender is not None and seq:
        rec = recommender.recommend(seq[-10:], k=3)
        ctx["recommendations"] = [{"id": f"R{k + 1}", "action": r.action, "probability": float(r.probability),
                                   "past_cases": int(r.past_cases)} for k, r in enumerate(rec.itertuples())]
    return _jsonable(ctx)


def build_prompt(context: dict, task: str = "explain", language: str = "English", extra: str = "") -> str:
    """Instructions + evidence for a language model (the model sees nothing else)."""
    instr = _TASKS.get(task, task)
    return (
        "You support the operators of an industrial plant. " + instr + "\n\n"
        "Rules:\n"
        "- Use only the evidence below; do not invent alarms, values, causes or actions.\n"
        "- Cite the id of every item you use in square brackets, e.g. [A2], [F1], [R1].\n"
        "- If the evidence does not support a conclusion, say that it is uncertain.\n"
        "- Recommended actions are what operators did before, not instructions; the operator decides.\n"
        f"- Answer in {language}.\n" + (f"- {extra}\n" if extra else "") +
        "\nEvidence (JSON):\n" + json.dumps(context, indent=1, default=str)
    )


class OperatorAssistant:
    """Turn alarm evidence into text, with or without a language model.

    Parameters
    ----------
    llm : callable, optional
        ``llm(prompt: str) -> str``. Without it, a template text is returned.
    language : str
    """

    def __init__(self, llm=None, language: str = "English"):
        self.llm = llm
        self.language = language

    def explain(self, context: dict, task: str = "explain") -> str:
        if self.llm is not None:
            return self.llm(build_prompt(context, task, self.language))
        return self.template(context)

    @staticmethod
    def template(context: dict) -> str:
        """Deterministic summary of the evidence (no language model)."""
        parts = [f"{context.get('alarm_rate_10min', 0)} alarms in the last 10 minutes"
                 + (" (alarm flood)." if context.get("flood") else ".")]
        al = context.get("alarms", [])
        act = [a for a in al if a.get("active")]
        if act:
            top = sorted(act, key=lambda a: str(a.get("priority", "9")))[:3]
            parts.append("Active: " + ", ".join(f"{a['alarm']} [{a['id']}]" for a in top) + ".")
            for a in top:
                if a.get("corrective_action"):
                    parts.append(f"{a['alarm']}: {a['corrective_action']} [{a['id']}].")
        if context.get("flood_class"):
            parts.append(f"The flood resembles past floods of class {context['flood_class']}"
                         + (f" [{context['similar_floods'][0]['id']}]." if context.get("similar_floods") else "."))
        if context.get("predictions"):
            p = context["predictions"][0]
            parts.append(f"Next alarm expected: {p['alarm']} (p={p['probability']:.2f}) [{p['id']}].")
        if context.get("recommendations"):
            r = context["recommendations"][0]
            parts.append(f"In similar situations operators did {r['action']} ({r['past_cases']} cases) [{r['id']}].")
        return " ".join(parts)


def anthropic_llm(model: str = "claude-sonnet-5-5", max_tokens: int = 600, env_var: str = "ANTHROPIC_API_KEY"):
    """A ``llm(prompt)`` function that calls Claude through the ``anthropic`` SDK.

    The API key is read by the SDK from the environment variable ``env_var``
    (for example a Colab secret exported to the environment); alarmkit never
    stores or prints it. Requires ``pip install anthropic``.
    """
    try:
        import anthropic
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("pip install anthropic to use anthropic_llm") from exc
    client = anthropic.Anthropic(api_key=os.environ.get(env_var))

    def call(prompt: str) -> str:
        msg = client.messages.create(model=model, max_tokens=max_tokens,
                                     messages=[{"role": "user", "content": prompt}])
        return "".join(getattr(b, "text", "") for b in msg.content)

    return call
