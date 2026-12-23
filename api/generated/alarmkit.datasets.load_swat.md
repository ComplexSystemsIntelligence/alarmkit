> Read the SWaT testbed data and turn it into an alarm log (thesis, ch. 4). The Secure Water Treatment dataset (iTrust, SUTD) is available on request from the owners.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_swat.html

# alarmkit.datasets.load_swat

alarmkit.datasets.load_swat(*path*, ***, *time='Timestamp'*, *label='Normal/Attack'*, *thresholds=None*, *quantile=0.05*, *columns=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_swat)

Read the SWaT testbed data and turn it into an alarm log (thesis, ch. 4).

The Secure Water Treatment dataset (iTrust, SUTD) is available on request from the owners. As in the thesis, sensor values below the lower or above the upper `quantile` of the operating range become `LO`/`HI` events and binary actuator signals become ON/OFF events.

Returns:

**X**`DataFrame`

The process data.

**log**`AlarmLog`

Events of the sensors and actuators.
