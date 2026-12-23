# Test log (voice calls)

## Call 1, web call, 23 Dec 2026, 2 min 48 s, execution ceb69c4e-05c5-43ff-a432-4f7672e56b4b
Result: **Pass with problems.** verify_customer > check_warranty > get_pickup_slots > book_replacement, booked only after "yes". Tool API time 0.44 to 0.49 s. Cost $0.165.

| What went wrong | Why | Fix |
|---|---|---|
| Phone number said in pieces; agent kept asking to start again | Speech cut off at short pauses; prompt had no rule for pieces | Join pieces; endpointing 250 to 400 ms |
| Forgot "24 December morning" and offered all slots again | No rule to remember an earlier preference | Offer that slot directly |
| "Are you still there" while caller was thinking | 8 s timer | 12 s |

Latency (end of caller speech to agent audio, added up from Bolna's per-turn timing fields, 8 turns): median about 2.0 s, worst about 4.2 s. The fixes are not yet re-tested; the longer endpointing may add delay.
