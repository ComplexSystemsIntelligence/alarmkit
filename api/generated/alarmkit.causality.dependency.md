> Dependency measure of heuristic process mining (thesis eq. 5.3).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.dependency.html

# alarmkit.causality.dependency

alarmkit.causality.dependency(*pairs*, *a*, *b*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#dependency)

Dependency measure of heuristic process mining (thesis eq. 5.3).

$$
\delta(a\Rightarrow b)=\frac{|a\Rightarrow b|-|b\Rightarrow a|}{|a\Rightarrow b|+|b\Rightarrow a|+1}
$$

```
>>> from collections import Counter
>>> round(dependency(Counter({("a", "b"): 100, ("b", "a"): 5}), "a", "b"), 3)
0.896

```
