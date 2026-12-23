> Turn alarm evidence into text, with or without a language model. llm(prompt: str) -> str. Without it, a template text is returned. Deterministic summary of the evidence (no language model).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.OperatorAssistant.html

# alarmkit.llm.OperatorAssistant

classalarmkit.llm.OperatorAssistant(*llm=None*, *language='English'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/llm.html#OperatorAssistant)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Turn alarm evidence into text, with or without a language model.

Parameters:

**llm**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

`llm(prompt:str)->str`. Without it, a template text is returned.

**language**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

statictemplate(*context*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/llm.html#OperatorAssistant.template)

Deterministic summary of the evidence (no language model).

## Examples using `alarmkit.llm.OperatorAssistant`

!

[All models together: an online assistant and its explanations](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)

All models together: an online assistant and its explanations
