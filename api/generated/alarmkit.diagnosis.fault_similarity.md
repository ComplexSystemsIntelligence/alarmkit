> Jaccard similarity of the alarm sets of the faults (thesis eq. 4.8). E_i is the set of alarms raised by fault i (its signature). Pairs with high similarity are hard to isolate from alarms.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.fault_similarity.html

# alarmkit.diagnosis.fault_similarity

alarmkit.diagnosis.fault_similarity(*episodes*, *labels=None*, *min_share=0.3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/diagnosis.html#fault_similarity)

Jaccard similarity of the alarm sets of the faults (thesis eq. 4.8).

$$
\mathrm{Sim}_{i,j}=\frac{|E_i\cap E_j|}{|E_i\cup E_j|}
$$

$E_i$ is the set of alarms raised by fault $i$ (its signature). Pairs with high similarity are hard to isolate from alarms.

## Examples using `alarmkit.diagnosis.fault_similarity`

!

[What does each fault do to the alarm system?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)

What does each fault do to the alarm system?
