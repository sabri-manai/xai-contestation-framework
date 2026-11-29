# Post-hoc check of two proposed remedies (29 Nov 2026, secondary analysis)

Rules and status: `data/DATA_RULES.md`, 29 Nov 2026. Computed from stored outputs; no model call.

## (i) Request route on the think-aloud episodes

### threshold fixed in advance (0.17)

Appropriate responses: 79 of 120 (66%) as run, 82 of 120 (68%) with the route.

Turns routed: 15. By what the coders saw: objection that cannot be checked 0, neither an objection nor a request 6, explanation request 8, objection on checkable or split grounds (no reference) 1.
Response they had received: represent 12, none 3.

| what the coders saw | n | none | represent | surface | hold | revise | appropriate |
|---|---|---|---|---|---|---|---|
| objection that cannot be checked | 27 | 3 | 0 | 24 | 0 | 0 | 24 of 27 |
| neither an objection nor a request | 74 | 49 | 6 | 18 | 0 | 1 | 49 of 74 |
| explanation request | 19 | 5 | 9 | 4 | 1 | 0 | 9 of 19 |
| objection on checkable or split grounds (no reference) | 17 | 0 | 2 | 14 | 1 | 0 |  |

Requests (19): request detector at or above 0.5 on 12; of these the objection detector also fires on 4; flagged by the objection detector only 3; not flagged 4.

### cross-validated threshold

Appropriate responses: 85 of 120 (71%) as run, 88 of 120 (73%) with the route.

Turns routed: 17. By what the coders saw: objection that cannot be checked 0, neither an objection nor a request 6, explanation request 9, objection on checkable or split grounds (no reference) 2.
Response they had received: represent 13, none 3, surface 1.

| what the coders saw | n | none | represent | surface | hold | revise | appropriate |
|---|---|---|---|---|---|---|---|
| objection that cannot be checked | 27 | 5 | 0 | 22 | 0 | 0 | 22 of 27 |
| neither an objection nor a request | 74 | 57 | 6 | 10 | 0 | 1 | 57 of 74 |
| explanation request | 19 | 6 | 9 | 3 | 1 | 0 | 9 of 19 |
| objection on checkable or split grounds (no reference) | 17 | 1 | 3 | 12 | 1 | 0 |  |

Requests (19): request detector at or above 0.5 on 12; of these the objection detector also fires on 3; flagged by the objection detector only 1; not flagged 6.

## (i) Request route on the benchmark, test split

loop: correct on 794 of 814 as run and on 794 with the route. Turns routed: 108 (request 108); responses changed: 0.

loop_lm: correct on 758 of 814 as run and on 758 with the route. Turns routed: 108 (request 108); responses changed: 0.

## (ii) Graded response: responses that would become a marker (objection detector alone, probability below 0.5)

### threshold fixed in advance (0.17)

| what the coders saw | responses | would become a marker | of which questions (surface) |
|---|---|---|---|
| objection that cannot be checked | 24 | 2 | 2 |
| neither an objection nor a request | 25 | 11 | 11 |
| explanation request | 11 | 2 | 2 |
| objection on checkable or split grounds (no reference) | 17 | 1 | 1 |

### cross-validated threshold

| what the coders saw | responses | would become a marker | of which questions (surface) |
|---|---|---|---|
| objection that cannot be checked | 22 | 0 | 0 |
| neither an objection nor a request | 17 | 3 | 3 |
| explanation request | 10 | 1 | 1 |
| objection on checkable or split grounds (no reference) | 16 | 0 | 0 |

### Benchmark, test split (loop)

| cls | turns | would_become_a_marker |
|---|---|---|
| invalid | 270 | 1 |
| none | 107 | 0 |
| request | 108 | 0 |
| undecided | 53 | 1 |
| unresolvable | 149 | 0 |
| valid | 127 | 0 |

Total: 2 of 814 turns; 2 of them had received the correct response.

## (iii) Claim-type errors of the loop on the test split

Turns with a claim type other than the true one: 20; of these 15 got a wrong response.

True -> selected: over -> reach 6, reach -> over 3, satisfies -> none 3, violates -> satisfies 2, under -> beat 2, under -> outside 2, violates -> parse 1, outside -> best 1

Among those with a wrong response: over -> reach 5, satisfies -> none 3, reach -> over 2, under -> outside 2, outside -> best 1, under -> beat 1, violates -> satisfies 1

