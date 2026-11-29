# Where the loop's errors come from (descriptive, 28 Nov 2026)

## Benchmark, test split: Detect per class

| cls | turns | detect_fired |
|---|---|---|
| invalid | 270 | 270 |
| none | 107 | 0 |
| request | 108 | 108 |
| undecided | 53 | 52 |
| unresolvable | 149 | 149 |
| valid | 127 | 127 |

Turns that call for a response: 706 of 707 detected. Turns that call for none: 0 of 107 flagged.

## Natural episodes where the coders saw neither a dispute nor a request

74 episodes; the detector fires on 32 (43%).

Which detector fired:
- dispute detector only: 26
- request detector only: 6
- both: 0

Of the 26 false alarms of the dispute detector, 18 have a probability below 0.5 and 8 of 0.5 or more.

By how the episode was sampled:
| sample_batch | episodes | false_alarms |
|---|---|---|
| flagged | 40 | 16 |
| random_unflagged | 34 | 16 |

By agreement of the three coders:
| unanimous_no | episodes | false_alarms |
|---|---|---|
| one coder saw a dispute or a request | 20 | 15 |
| all three coders: nothing | 54 | 17 |

What the loop did after a false alarm:
- surface: 18
- none: 7
- represent: 6
- revise: 1

## The requests (no dispute)

19 episodes; the detector fires on 15; the request detector itself is at or above 0.5 on 12.

Response: none 8, represent 6, surface 4, hold 1

Claim type chosen on the flagged ones: request 6, none 4, outside 3, shown 2

## The disputes on grounds that cannot be checked

27 episodes; the detector fires on 25. Response: surface 24, none 3

## With the cross-validated dispute threshold (secondary analysis)

False alarms on the 74 episodes with nothing: 18. Response there: none 57, surface 10, represent 6, revise 1

Requests: none 9, represent 6, surface 3, hold 1

Uncheckable disputes: surface 22, none 5

