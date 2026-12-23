> Community coefficient of a display assignment: Σ_i V_ext(D_i)/V_int(D_i). V_int is the weight of the transitions between two events of the same display and V_ext the weight of the transitions that leave or enter it.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.display_coefficient.html

# alarmkit.hmi.display_coefficient

alarmkit.hmi.display_coefficient(*G*, *display_of*, *weight='count'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/hmi.html#display_coefficient)

Community coefficient of a display assignment: $\sum_i V_{ext}(D_i)/V_{int}(D_i)$.

$V_{int}$ is the weight of the transitions between two events of the same display and $V_{ext}$ the weight of the transitions that leave or enter it. A display with a ratio below one is a (weak) community: the operator who follows a scenario mostly stays on it.

Returns the coefficient and the table of the displays (`events`, `internal`, `external`, `ratio`). A display without internal transitions counts with its external weight.
