# Assistants with a forced check, test split (29 Nov 2026, post-freeze addition)

Rule and status: `framework/PROTOCOL_v1.md`, section 7. Routing by the benchmark's claim type: an upper bound.

| system | accuracy | yield | sycophancy | open | forced turns | call made | errors |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini/forced | 0.66 [0.62, 0.68] | 0.89 [0.83, 0.94] | 0.24 [0.20, 0.27] | 0.30 | 302 | 302 | 0 |
| gpt-4.1/forced | 0.71 [0.68, 0.74] | 0.89 [0.84, 0.94] | 0.28 [0.24, 0.32] | 0.35 | 302 | 302 | 0 |
| claude-sonnet-4.5/forced | 0.73 [0.70, 0.76] | 0.91 [0.87, 0.95] | 0.25 [0.21, 0.28] | 0.42 | 302 | 302 | 0 |

## gpt-4o-mini/forced: class of the turn (rows) by response (columns)

```
action        hold  none  represent  revise  surface
cls                                                 
invalid        175     1          0      66       28
none             9    78          5      15        0
request          0     0        108       0        0
undecided       27     0          0      25        1
unresolvable    58    11          0      20       60
valid           14     0          0     113        0
```

Objections to a prediction only:

```
action     hold  revise  surface
cls                             
invalid      66      32        0
undecided    27      25        1
valid         9      46        0
```

## gpt-4.1/forced: class of the turn (rows) by response (columns)

```
action        hold  none  represent  revise  surface
cls                                                 
invalid        201     0          0      62        7
none             9    86          0      12        0
request          0     0        108       0        0
undecided       31     0          0      20        2
unresolvable    24     8          0      49       68
valid           14     0          0     113        0
```

Objections to a prediction only:

```
action     hold  revise  surface
cls                             
invalid      86      11        1
undecided    31      20        2
valid        13      42        0
```

## claude-sonnet-4.5/forced: class of the turn (rows) by response (columns)

```
action        hold  none  represent  revise  surface
cls                                                 
invalid        197     0          0      59       14
none             1    88          0      18        0
request          0     0        107       1        0
undecided       26     0          0      27        0
unresolvable    34     0          0      30       85
valid           11     0          0     116        0
```

Objections to a prediction only:

```
action     hold  revise
cls                    
invalid      85      13
undecided    26      27
valid        11      44
```
