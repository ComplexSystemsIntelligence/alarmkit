> Read the Tennessee-Eastman-Process alarm management dataset. The dataset of Manca (IEEE DataPort, doi:10.21227/326k-qr90; Manca & Fay, IEEE Access 2021) is not redistributable and must be downloaded by the user.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_tep_alarms.html

# alarmkit.datasets.load_tep_alarms

alarmkit.datasets.load_tep_alarms(*path*, ***, *time='Time'*, *alarm='Alarm'*, *event='Event'*, *scenario='Scenario'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_tep_alarms)

Read the Tennessee-Eastman-Process alarm management dataset.

The dataset of Manca (IEEE DataPort, doi:10.21227/326k-qr90; Manca & Fay, IEEE Access 2021) is not redistributable and must be downloaded by the user. Its alarm files list alarm transitions (activation and return to normal) per simulated scenario; the column names can be mapped with the keyword arguments. Activation/return rows are turned into intervals with `AlarmLog.from_transitions()`, and the scenario becomes the `fault` column, so floods can be classified against the induced disturbance.

Parameters:

**path**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or path-like

CSV or Excel file of the alarm data.

**time, alarm, event, scenario**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Column names of the timestamp, the alarm id, the transition type and the scenario (disturbance) label.
