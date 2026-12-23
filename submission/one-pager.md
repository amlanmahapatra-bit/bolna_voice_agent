# Riya: a warranty replacement booked in one call

boAt warranty voice agent, inbound, English or Hindi (chosen at start) · Amlan Mahapatra, Section A, MSB_PGP27_018 · 23 Dec 2026 · Mesa case, mock sandbox API and data, not affiliated with boAt

- **2.03 s / 3.79 s**: Reply delay per turn, median / worst (latest call, 7 turns). Worst on any call: 5.14 s
- **≈ ₹15**: Measured cost, 2.8-min call, standard stack (₹5.3/min). Premium demo: ≈ ₹29–37 per call
- **₹0.43–2.16 lakh**: Estimated monthly saving, list to volume price. None at list if a human call costs only ₹12

## Architecture

**STT:** Deepgram Nova-3 (backup: Saaras) → **LLM:** gpt-4.1 (backup: OpenAI route) → **TTS:** ElevenLabs v4 Turbo (backup: Bulbul) → **Tools:** 6 custom (Bolna) (Mesa sandbox API) → **Handoff:** Ticket + transfer (never phone-tested)

## What the agent does

Verifies mobile + pincode, checks warranty, offers listed pickup slots, books **only after a clear yes**. Damage on arrival, wrong item, refund or angry caller: ticket, plus transfer on phone calls. Set to hang up after the closing thanks (not yet call-tested).

## Latency per turn: caller stops → agent audio¹

| Web call | Stack | Turns | Median | Worst | Result |
|---|---|---|---|---|---|
| C1 | standard | 8 | 1.96 s | 4.17 s | Pass* |
| C2 | standard | 9 | 2.86 s | 4.60 s | Fail |
| C3 | premium | 10 | 1.70 s | 5.14 s | Pass* |
| C4 (public) | premium | 7 | 2.03 s | 3.79 s | Pass* |

*with problems. Standard: gpt-4.1-mini + Sarvam voice. Premium: gpt-4.1 + ElevenLabs. Delay settings lowered after C4 are **not re-measured**.

## Where the time goes (C4, median per hop)

| Turn end + transcribe | LLM | Voice | Tool API |
|---|---|---|---|
| **1.05 s** | 0.72 s | 0.10 s | 0.52–0.55 s |

A spoken filler covers tool calls (0.2–0.55 s over all calls). Hop medians need not add to the turn median.

## Cost per call (measured wallet)²

| Call | Length | USD | ≈ ₹ |
|---|---|---|---|
| C1, standard stack | 2.8 min | $0.165 | 15 |
| C4, premium demo stack | 2.8 min | $0.323 | 29 |
| C3, premium demo stack | 3.6 min | $0.414 | 37 |

Premium (≈ ₹10/min) can cost **more than a human call**. Production plan: standard stack.

## If a provider goes down

- STT, LLM, voice: backups configured; **no outage simulated**.
- API lookup fails: one retry, then ticket. No retry on bookings or tickets.
- Transfer fails: callback promised. Bolna itself has no backup.

## How invention is prevented

- No order detail before mobile + pincode match; this caller's orders only.
- Dates, slots, IDs, eligibility only from tool replies; unknowns become a ticket.
- Read-back, then a clear yes (“maybe” is not yes). No refund or exception promises.
- **Prompt rules only; the server does not enforce them.**

## Test results: 23 cases, 4 voice calls

- 14 pass in text simulation on the final version; T20 (grouped digits) passes on voice.
- 6 passed on the previous version only; 2 partial (refund: no transfer; angry caller: two tickets), fixed, not re-run.
- Text tests skip speech, voice, language switch, latency, transfer.

## What did not work

Number said in pieces: agent kept restarting. “Five zeros” read as 9250000301. Ticket raised without a clear yes. SMS promised that does not exist. Call did not end after “thank you”. Premium voice costs more than a human. Fixes are not all re-tested on calls.

## Known limits

Mobile + pincode is weak identity (needs OTP). Words spoken over a filler can be lost. No Telegram/email: sandbox has no notify endpoint. No logged voice test of Hindi. Standard stack predates later prompt fixes.

## Business case (estimates unless sourced)

**Buyer: Head of Customer Support.** boAt, FY25: 34 million+ units sold in India, revenue ₹3,070 crore³, warranty expense about ₹82.6 crore⁴. Replacement claims: 4.51% of sales orders (Apr–Sep 2021, 86 third-party service centres)⁵. 76% of Indians prefer voice calls (vendor survey)⁶.

| 14,000 calls/month (est.)⁷ | List | Volume |
|---|---|---|
| AI cost per 3.5-min call⁸ | ₹19 | ₹7 |
| Human cost per call (est.)⁹ | ₹32 | ₹32 |
| Today, all human, per month | ₹4.48 lakh | ₹4.48 lakh |
| AI on all + 30% to human (est.) | ₹4.05 lakh | ₹2.32 lakh |
| **Monthly saving** | **₹0.43 lakh** | **₹2.16 lakh** |
| Payback, ₹3 lakh setup (est.) | ≈ 7 months | < 2 months |

**Downside:** if a human call costs only ≈ ₹12 (salary only)¹⁰, the ₹19 list rate **does not save money**.

## At 10,000 calls a day (plan)

Smaller model, negotiated rate, server-side guardrails, OTP, more concurrency, monitoring, evals in CI.

## Pilot and ask

Week 1 read-only shadow on 5% of calls; 2 audited booking for in-warranty audio; 3 20% of warranty calls; 4 decide. **Go** only if ≥60% resolved without a human, zero bookings without a yes, zero details before verification.

**Ask:** order + courier API sandbox, warranty calls for 4 weeks (5%, 20% in week 3), one support lead one hour a week.

## Links

- Talk to Riya: https://boat-riya-voice-agent.vercel.app
- Code: https://github.com/amlanmahapatra-bit/bolna_voice_agent
- Log: https://github.com/amlanmahapatra-bit/bolna_voice_agent/blob/main/docs/test-log.md
- Cases: https://github.com/amlanmahapatra-bit/bolna_voice_agent/blob/main/docs/eval-set.md
- Deck: https://github.com/amlanmahapatra-bit/bolna_voice_agent/blob/main/docs/pitch-deck.pdf

## Sources and assumptions

- ¹ Bolna per-turn timing fields, summed; 23 Dec 2026; small sample.
- ² ₹90/USD assumed.
- ³ Outlook Business, Oct 2025 (updated DRHP).
- ⁴ boAt Annual Report FY25, ₹825.77 million (mirror: drive.altiusinvestech.com).
- ⁵ boAt DRHP, Jan 2022 (BSE).
- ⁶ Truecaller/Kantar 2026, Business Today, n=1,000.
- ⁷ 0.5% of 34M units a year, ÷12.
- ⁸ bolna.ai list ₹5.52/min; ₹2/min volume, Bolna co-founder in Inc42.
- ⁹ ₹37,500/month agent (caller.digital: ₹30–45k), ~1,190 five-min calls; 70% containment estimated.
- ¹⁰ ₹2.40/paid min, Acefone vendor blog.
