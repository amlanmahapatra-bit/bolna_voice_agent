# Riya: boAt warranty replacement voice agent (Bolna)

Inbound support agent. A caller chooses English or Hindi, is verified by mobile number and pincode, gets a warranty check, and books a replacement pickup, or gets a ticket and a callback. Built for Mesa MRS #4.

**Talk to it:** https://boat-riya-voice-agent.vercel.app (student demo with mock data, not affiliated with boAt).

## Call flow
```mermaid
flowchart TD
  A[Greeting: English or Hindi?] --> B[Mobile number + pincode]
  B -->|verify_customer fails twice| H
  B -->|verified| C[Which product, what problem]
  C -->|damaged on arrival, wrong item, refund, angry| H[Summary, clear yes, raise_ticket, transfer]
  C --> D[check_warranty]
  D -->|not eligible| E[Explain, offer ticket]
  D -->|already open| F[Read replacement number]
  D -->|eligible| G[get_pickup_slots, offer slot]
  G --> I[Read back] -->|clear yes| J[book_replacement, read number]
```

## Components
```mermaid
flowchart LR
  Caller <--> STT[Deepgram Nova-3<br>backup: Sarvam] --> LLM[gpt-4.1<br>backup: OpenAI route] --> TTS[ElevenLabs v4 Turbo<br>backup: Sarvam Bulbul] --> Caller
  LLM <--> API[Mesa D2C sandbox API: 6 tools]
  LLM --> T[Bolna transfer call]
```

## Files
| Path | What |
|---|---|
| [agent/prompt.md](agent/prompt.md) | System prompt |
| [agent/tools/](agent/tools) | Tool JSON, one file per tool |
| [agent/config.json](agent/config.json) | Models, voices, languages, timing, fallbacks |
| [agent/deploy.py](agent/deploy.py) | Creates or updates the agent |
| [docs/one-pager.pdf](docs/one-pager.pdf) | Latency, cost, business case, limits |
| [docs/test-log.md](docs/test-log.md) | Voice calls, what failed and the fix |
| [docs/eval-set.md](docs/eval-set.md) | Test cases with pass rules and status |
| [docs/pitch-deck.pdf](docs/pitch-deck.pdf) | Pitch deck |

## Run it
Put `MESA_API_KEY` (and `BOLNA_API_KEY`, optional `TRANSFER_NUMBER`) in `.env`, then `python3 agent/deploy.py`.
