# One pager: Riya, boAt warranty replacement

**Problem.** Warranty callers wait for a human to do a fixed job: verify, check warranty, book a pickup.

**What the agent does.** Verifies phone + pincode, checks warranty, books only after a clear yes, raises tickets for damaged-on-arrival, wrong item, refund and angry callers. English or Hindi.

## Measured (web calls, 23 Dec 2026)
| Call | Result | Reply delay median / worst | Cost |
|---|---|---|---|
| 1, standard stack | Pass with problems | 2.0 s / 4.2 s | $0.165, 2.8 min |
| 2, standard stack | Fail | 2.9 s / 4.6 s | $0.14, 2.4 min |
| 4, premium stack, public page | Pass with problems | 1.9 s / 3.8 s | $0.32, 2.8 min |
| 3, premium stack | Pass with problems | 1.7 s / 5.1 s | $0.41, 3.6 min |

Delay is end of caller speech to agent audio, added up from Bolna's per-turn timing fields. Small sample. Tool API time was 0.2 to 0.5 s.

## Cost per 3.5-minute call
- Standard stack (gpt-4.1-mini, Sarvam voice): about ₹19.
- Premium demo stack (gpt-4.1, ElevenLabs voice): about ₹37.
- Human call: about ₹32 (estimate).

So the premium stack does **not** save money against a human. Production should use the standard stack, or negotiated volume rates. ₹ figures assume ₹90 per dollar.

## Business case (estimates, see deck for sources)
About 14,000 warranty calls a month. At list rate with 30% still reaching a human the saving is about ₹0.43 lakh a month; at a ₹2/min volume rate about ₹2.16 lakh.

## Known limits
- Guardrails are in the prompt only; the API does not enforce the confirmation.
- Phone + pincode is weak proof; add an OTP before real use.
- Words spoken over a "please wait" line can be lost.
- Live transfer is configured but not tested: it works only on a real phone call, not a web call. The ticket and callback time are always given.
- No Telegram or email message: the case sandbox has no notify endpoint.
- Provider fallbacks are configured but an outage has not been simulated.
