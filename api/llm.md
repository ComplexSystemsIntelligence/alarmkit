> Evidence-grounded language support for operators and alarm engineers. Large language models can turn the numbers of alarm analytics into short explanations, handover notes and rationalisation drafts, but in a control room they…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/llm.html

# Language models

Evidence-grounded language support for operators and alarm engineers.

Large language models can turn the numbers of alarm analytics into short explanations, handover notes and rationalisation drafts, but in a control room they must stay grounded: every statement should rest on evidence that alarmkit computed and the operator can check. This module therefore separates the two steps:

1. [`situation_context()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.situation_context.html#alarmkit.llm.situation_context) collects the evidence (active alarms with their rationalisation records, recent sequence, flood state, similar past floods, predictions, recommended actions) into a JSON-ready dictionary with identifiers;

2. [`build_prompt()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.build_prompt.html#alarmkit.llm.build_prompt) writes the instructions (use only the evidence, cite the identifiers, say what is unknown), and [`OperatorAssistant`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.OperatorAssistant.html#alarmkit.llm.OperatorAssistant) sends it to any language model given as a plain function `llm(prompt)->str`.

No API key is handled here: the caller passes a function that already knows how to reach its model (for example [`anthropic_llm()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.anthropic_llm.html#alarmkit.llm.anthropic_llm), which reads the key from the environment). Without a model, the assistant returns a deterministic template text built from the same evidence.

Evidence-grounded situation context, prompts and operator explanations.

## Classes

| [`OperatorAssistant`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.OperatorAssistant.html#alarmkit.llm.OperatorAssistant)([llm, language]) | Turn alarm evidence into text, with or without a language model. |
|---|---|

## Functions

| [`situation_context`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.situation_context.html#alarmkit.llm.situation_context)(log[, now, window, mad, ...]) | Collect the evidence about the situation at `now`(default: end of the log). |
|---|---|
| [`build_prompt`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.build_prompt.html#alarmkit.llm.build_prompt)(context[, task, language, extra]) | Instructions + evidence for a language model (the model sees nothing else). |
| [`anthropic_llm`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.anthropic_llm.html#alarmkit.llm.anthropic_llm)([model, max_tokens, env_var]) | A `llm(prompt)` function that calls Claude through the `anthropic` SDK. |
