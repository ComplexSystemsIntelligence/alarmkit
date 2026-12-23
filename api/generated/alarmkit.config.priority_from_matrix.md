> Priority from consequence severity and allowable response time.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.priority_from_matrix.html

# alarmkit.config.priority_from_matrix

alarmkit.config.priority_from_matrix(*severity*, *response_time_min*, *matrix=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#priority_from_matrix)

Priority from consequence severity and allowable response time.

```
>>> priority_from_matrix("severe", 5), priority_from_matrix("minor", 1)
(1, 3)

```
