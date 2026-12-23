> Local alignment with traceback. Aligned positions (None for a gap) in order. When was the operator flooded, and are two floods the same?

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.align.html

# alarmkit.floods.align

alarmkit.floods.align(*a*, *b*, ***, *match=1.0*, *mismatch=-0.6*, *gap=-0.4*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#align)

Local alignment with traceback.

Returns:

**score**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**pairs**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` (`i`, `j`)

Aligned positions (`None` for a gap) in order.

```
>>> :obj:`s`, :obj:`p` = :obj:`align`\(:class:`python:list`\("abcd"), :class:`python:list`\("xbcdy"))
    ..

```

```
>>> :obj:`s`, :obj:`p`
    ..

```

(3.0, [(1, 1), (2, 2), (3, 3)])

## Examples using `alarmkit.floods.align`

!

[When was the operator flooded, and are two floods the same?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html)

When was the operator flooded, and are two floods the same?
