> A llm(prompt) function that calls Claude through the anthropic SDK. The API key is read by the SDK from the environment variable env_var (for example a Colab secret exported to the environment);

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.anthropic_llm.html

# alarmkit.llm.anthropic_llm

alarmkit.llm.anthropic_llm(*model='claude-sonnet-5-5'*, *max_tokens=600*, *env_var='ANTHROPIC_API_KEY'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/llm.html#anthropic_llm)

A `llm(prompt)` function that calls Claude through the `anthropic` SDK.

The API key is read by the SDK from the environment variable `env_var` (for example a Colab secret exported to the environment); alarmkit never stores or prints it. Requires `pipinstallanthropic`.
