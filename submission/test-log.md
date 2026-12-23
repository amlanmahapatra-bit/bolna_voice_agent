# Test log (voice calls)

## Call 1, web call, 23 Dec 2026, 2 min 48 s, execution ceb69c4e-05c5-43ff-a432-4f7672e56b4b
Result: **Pass with problems.** verify_customer > check_warranty > get_pickup_slots > book_replacement, booked only after "yes". Tool API time 0.44 to 0.49 s. Cost $0.165.

| What went wrong | Why | Fix |
|---|---|---|
| Phone number said in pieces; agent kept asking to start again | Speech cut off at short pauses; prompt had no rule for pieces | Join pieces; endpointing 250 to 400 ms |
| Forgot "24 December morning" and offered all slots again | No rule to remember an earlier preference | Offer that slot directly |
| "Are you still there" while caller was thinking | 8 s timer | 12 s |

Latency (end of caller speech to agent audio, added up from Bolna's per-turn timing fields, 8 turns): median about 2.0 s, worst about 4.2 s. The fixes are not yet re-tested; the longer endpointing may add delay.

## Call 2, web call, 23 Dec 2026, 2 min 22 s, execution 15680599-bc0d-415c-b80b-f9fbed5a7f8b
Result: **Fail.** English choice worked. Cost $0.1375.

| What went wrong | Why | Fix |
|---|---|---|
| "nine two five zeros three zero one" became 9250000301, so the customer was not found | Model read "five" as a digit | Explicit expansion rule, then confirm the expanded number |
| Ticket raised without a clear yes ("no you do") | No strict rule before raise_ticket | Only a clear yes raises a ticket; "no" stops it |
| Kept asking for the pincode when the number was wrong | Not-found handled like wrong pincode | Read the number back first |
| Slower replies: median about 2.9 s, worst 4.6 s (9 turns) | Longer wait settings and multilingual setup | endpointing 250 ms, response delay 500 ms (not yet re-tested) |

## Change after call 2 (not yet tested)
Caller feedback: the voice was not liked, replies took time, and the agent did not feel understanding. Changed: voice to ElevenLabs v4 Turbo "Anvi", model gpt-4.1-mini to gpt-4.1, response delay 500 to 300 ms, prompt section on listening and empathy.

## Call 3, web call, 23 Dec 2026, 3 min 34 s, execution f51aa914-0dea-4b1b-8a73-deff0439f192
Result: **Pass with problems.** Grouped digits read back and confirmed, verified, warranty checked, booked after a clear yes. Latency median about 1.7 s, worst 5.1 s (10 turns). Cost $0.41.

| What went wrong | Fix (not yet re-tested) |
|---|---|
| "I can't hear you" at the start was taken as a product fault | Treat it as a line problem and repeat the greeting |
| "I want my money back", said during a filler line, was never answered | Refunds answered whenever mentioned (words spoken over a filler can still be lost: known limit) |
| "As early as possible" got a list of slots | Offer the single earliest slot |
| Asked permission to check warranty | Check straight away |
| Cost 2.5 times the first call | Premium voice and larger model; standard stack stays the production plan |

## Text simulation, 23 Dec 2026 (tests/simulate.py)
Same prompt, tool files and LLM (gpt-4.1, via OpenRouter) as the live agent, against the real sandbox. It does **not** test speech recognition, voice, language switching, latency or a real transfer. Transcripts: tests/transcripts.md.

| Run | Result | Found | Fix |
|---|---|---|---|
| 1 | 4 of 23 failed or incomplete | Asked permission before warranty check; said "connecting you" without transfer; angry caller kept being asked for a pincode; hazard script ended before the ticket | Prompt rules; hazard script gets a final "yes" |
| 2 | Expired warranty still not checked | Same | Stronger rule with an example |
| 3 | 21 of 23 passed | Angry caller got no ticket; no transfer call on damaged-on-arrival | Angry caller: ticket at once; transfer must be a tool call |
| Re-run of the 2 | Angry 2 of 2; damaged-on-arrival transfer 1 of 2 | Transfer call is not reliable there | Open. Ticket and callback time are still given |

## Call 4 (public page) and final changes, 23 Dec 2026
Call 4, 2 min 49 s: **Pass with problems.** Verified, warranty checked, earliest slot offered, booked after "okay sure". Latency median about 1.9 s, worst 3.8 s (7 turns).

| What went wrong | Fix |
|---|---|
| Agent said an SMS would be sent; no tool says that | Never promise any message |
| Call did not end after "thank you" | Hang-up prompt added; silence limit 25 s |
| Replies could be faster | Response delay 200 ms, smaller voice buffer |

Then a text re-run on the final version: 17 of 23 cases ran before the test key hit its limit (T01 to T14). Two faults found (refund: transfer not called; angry caller: ticket raised twice) and fixed in the prompt, not re-run. T15 to T21 last passed on the previous version. **The auto hang-up and the new delays have not been tested on a call.**

**Later:** the Bolna Transfer Call tool was added to the live agent (number kept out of the repo). Not yet tested on a phone call.
