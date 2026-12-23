#!/usr/bin/env python3
"""Builds docs/pitch-deck.pdf and docs/eval-set.md from docs/results.json and tests/scenarios.json."""
import json, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "docs/results.json").read_text())
SC = json.loads((ROOT / "tests/scenarios.json").read_text())
status = lambda i: R["results"].get(i, "Not yet run")
pending = "target, not yet measured"

md = ["# Eval set: boAt warranty replacement agent", "", "Seed records are the mock data in the case deck. Sandbox date: Wednesday 23 December 2026.", "",
      "| ID | Scenario | Caller says, in order | Pass if | Result |", "|---|---|---|---|---|"]
md += [f"| {c['id']} | {c['name']} | {' → '.join(c['caller'])} | {c['pass_if']} | {status(c['id'])} |" for c in SC]
(ROOT / "docs/eval-set.md").write_text("\n".join(md) + "\n")

def table(rows, head, cls=""):
    return f'<table class="{cls}"><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
def cards(items):
    return '<div class="cards">' + "".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in items) + "</div>"
def flow(steps):
    return '<div class="flow">' + '<i>→</i>'.join(f'<span class="{k}">{t}</span>' for t, k in steps) + "</div>"
link = lambda u, t: f'<a href="{u}">{t}</a>' if u else "link added after publishing"

S = []
S.append(('', '', f'<div class="title"><div class="k">VOICE AI PITCH · FOR THE HEAD OF CUSTOMER SUPPORT, boAt</div><h1>A faulty product,<br>a pickup booked in one call.</h1><p>boAt warranty replacement voice agent</p><p class="who">Amlan Mahapatra · Section A · MSB_PGP27_018 · Wednesday 23 December 2026</p><p class="note">Mesa School case study. Mock API and mock data. Not affiliated with or endorsed by boAt.</p></div>'))
S.append(("THE PROBLEM", "Every warranty call repeats the same four checks",
  cards([("Who calls", "A buyer whose earbuds, headphones, speaker or watch stopped working. They want a working product, fast."),
         ("How many", "About <b>14,000 warranty calls a month</b> (estimate: 0.5% of the 34 million+ units boAt sold in India in FY25¹ bring a warranty call in a year, divided by 12)."),
         ("Cost today", "About <b>₹32 per human call</b> (estimate: ₹37,500 a month per outsourced agent², ~1,190 calls of 5 minutes).")])
  + '<p class="lead">Who is calling? Which order? Is it under warranty? When can a courier come? A person looks these up by hand, every time, while the caller waits.</p><p class="src">¹ boAt updated DRHP (Oct 2025) as reported by Outlook Business and Business Standard. ² caller.digital, outsourced BPO range ₹30,000–45,000 a month. Call rate and handle time are our estimates.</p>'))
S.append(("WHY VOICE AI, WHY NOW", "The agent does the whole job, not just the greeting",
  table([["Verify phone + pincode", "Looks up, asks again if wrong", "Live tool call"], ["Check warranty and issue", "Maps plain words to 6 fault types", "Live tool call"],
         ["Offer pickup slots", "Only slots the courier really has", "Live tool call"], ["Book the replacement", "Only after a clear yes", "Live tool call"],
         ["Refund, damage, anger", "Raises a ticket with a callback time", "Ticket; live transfer once a number is added"]], ["Job", "What the agent does", "How"])
  + '<p class="lead">Callers choose English or Hindi at the start of the call. Streaming speech models and fast small LLMs now make that usable, at a few rupees a minute. No queue, no hold music, open all night.</p>'))
demo = [(t, f'<a href="{R[k]}">{a}</a>') for t, k, a in (("Web call", "demo_link", "Talk to Riya"), ("Recording", "recording_link", "Listen to a full call")) if R[k]]
S.append(("LIVE DEMO", "A two-minute call, start to finish",
  cards(demo + [("Try this", "Phone <b>9200000301</b>, pincode <b>560102</b>.<br>“My Airdopes have no sound.”<br>Pick 24 December, morning. Say yes."),
         ("You should hear", "Your name, only after verification.<br>Warranty confirmed to 9 June 2027.<br>A read-back, then a replacement number one character at a time.")])
  + '<div class="stats"><div><b>English / Hindi</b><span>caller chooses</span></div><div><b>6 tools</b><span>live API calls</span></div><div><b>0</b><span>bookings without a yes in our voice calls</span></div></div>'))
S.append(("CALL FLOW", "One happy path, three ways it can go",
  flow([("Phone + pincode", ""), ("verify_customer", "t"), ("Which order, what is wrong", ""), ("check_warranty", "t")])
  + flow([("get_pickup_slots", "t"), ("Caller picks + clear YES", "y"), ("book_replacement", "t"), ("Reads RPL number", "")])
  + table([["Warranty expired or water / physical damage", "Says why once. No booking. Offers a ticket."], ["Replacement already open (409)", "Reads the open number and pickup. Books nothing new."],
           ["Damaged on arrival, wrong item, refund, angry", "raise_ticket, reads the TKT number and callback time. Live transfer needs a phone number."]], ["Edge case", "Agent"])))
S.append(("UNDER THE HOOD", "Speech in, checked action out",
  flow([("Caller", ""), ("STT: Deepgram Nova-3<br><small>backup: Sarvam Saaras</small>", "t"), ("LLM: gpt-4.1<br><small>backup: OpenAI route</small>", "t"), ("TTS: ElevenLabs v4 Turbo<br><small>backup: Sarvam Bulbul</small>", "t"), ("Caller", "")])
  + flow([("LLM", ""), ("6 custom tools", "y"), ("Mesa sandbox API (mock orders)", "y")]) + flow([("Escalation", ""), ("raise_ticket", "t"), ("Transfer Call to a human (needs a phone line and number)", "y")])
  + '<p class="lead">Built on Bolna. Each tool speaks a filler line while it runs. The API’s own message is what the agent says, so dates and IDs are not made up. Backup providers are configured; a provider outage has not been simulated.</p>'))
n = {k: sum(status(c["id"]).startswith(k) for c in SC) for k in ("Pass", "Flaky", "Fail")}
chips = "".join(f'<em class="{status(c["id"])[:4]}">{c["id"]} {c["name"]}</em>' for c in SC)
S.append(("PROOF", f"{len(SC)} test cases written. Real calls found what text could not",
  f'<div class="chips">{chips}</div>'
  + table([["Phone number said in pieces", "Agent kept asking to restart", "Joins the pieces"], ["“Five zeros”", "Heard right, read as 9250000301", "Expands, then confirms. Passed on the next call"], ["“No, you do”", "Ticket raised without a clear yes", "Strict yes rule before any ticket"]], ["Found on a real call", "What happened", "Fix"], "m")
  + f'<p>Reply delay on the latest voice call: median <b>1.7 s</b>, worst <b>5.1 s</b> (10 turns). Text tests use the same prompt, tools, model and sandbox, not voice. Red chip: partly passed on the final run, fixed, not re-run. Some cases last ran on the previous version. Full list: <a href="https://github.com/amlanmahapatra-bit/bolna_voice_agent/blob/main/docs/eval-set.md">eval set</a>.</p>'))
S.append(("BUSINESS CASE", "Thin saving at list price, strong at volume price",
  table([["AI cost per call (3.5 min)", "₹19 (₹5.52/min¹)", "₹7 (₹2/min²)"], ["Human cost per call", "₹32 (estimate)", "₹32 (estimate)"],
         ["Monthly cost today (14,000 calls)", "₹4.48 lakh", "₹4.48 lakh"], ["With agent: all calls on AI + 30% also reach a human", "₹4.05 lakh", "₹2.32 lakh"],
         ["<b>Monthly saving</b>", "<b>₹0.43 lakh</b>", "<b>₹2.16 lakh</b>"], ["Payback on ₹3 lakh setup (estimate)", "about 7 months", "under 2 months"]],
        ["", "List price", "Volume price"])
  + '<p class="lead">Measured: about <b>₹15</b> for a 2.8-minute call on the standard stack. The premium demo voice and model cost about <b>₹37</b> for 3.6 minutes, more than a human call, so production uses the standard stack (at ₹90 per dollar).</p>'
  + '<p class="src">¹ bolna.ai/pricing, Standard models. ² Bolna enterprise rates of ₹1.75–2 quoted by a Bolna co-founder to Inc42. Volumes, handle times, containment (70%) and setup cost are estimates.</p>'))
S.append(("RISKS AND GUARDRAILS", "Three things that could go wrong",
  table([["Order details reach the wrong person", "Phone and pincode checked first. Nothing shared until verified. Stops after two failed tries. Only this caller’s orders."],
         ["A pickup is booked the caller did not agree to", "Full read-back, then a clear yes. “Maybe” and “let me think” are not yes. No retry on a booking."],
         ["The agent invents a date, rule or refund", "Speaks only what tools return. No refunds or exceptions. Anything else becomes a ticket and a human."]], ["Risk", "How the agent prevents it"])
  + '<p class="lead">Known limits: these guardrails live in the prompt, so a real rollout should also enforce verification and consent on the server. Phone + pincode is weak identity proof; add OTP. The transfer is not yet enabled or tested on a phone. Hindi voice and noisy lines need more testing.</p>'))
S.append(("PILOT AND ASK", "Four weeks, one number decides",
  table([["1", "Read-only shadow: verify and warranty check on 5% of calls"], ["2", "Booking on for in-warranty audio products, every booking audited"], ["3", "20% of warranty calls, Hindi and English"], ["4", "Review and decide"]], ["Week", "What happens"])
  + '<p class="lead"><b>The metric:</b> share of warranty calls resolved with no human. <b>Go</b> if it is 60% or more, with zero bookings without a yes and zero details shared before verification. Otherwise <b>no-go</b>.</p>'
  + '<p class="ask">Our ask: a sandbox of your order and courier APIs, 5% of warranty calls for 4 weeks, and one support lead for an hour a week.</p>'))

CSS = """@page{size:1280px 720px;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Inter,'Liberation Sans',Arial,sans-serif;color:#14171c}
section{display:flex;flex-direction:column;justify-content:center;width:1280px;height:720px;padding:56px 72px;background:#fbfaf7;position:relative;page-break-after:always;overflow:hidden}
.k{color:#c9321f;font-weight:700;letter-spacing:2px;font-size:15px}h2{font-size:38px;margin:10px 0 26px}h3{margin:0 0 10px;font-size:21px}
p{font-size:19px;line-height:1.5}.lead{font-size:20px}.src{position:absolute;left:72px;right:72px;bottom:26px;font-size:12px;color:#666}
.cards{display:flex;gap:24px}.card{min-height:230px;flex:1;background:#fff;border:1px solid #e3e1da;border-radius:12px;padding:22px}
table{width:100%;border-collapse:collapse;font-size:19px;background:#fff}th{text-align:left;color:#666;font-size:13px;text-transform:uppercase;letter-spacing:1px}th,td{padding:11px 14px;border-bottom:1px solid #e3e1da;vertical-align:top}
.s{font-size:13.5px}.s th,.s td{padding:5px 8px}.two{display:flex;gap:24px;align-items:flex-start}
.flow{display:flex;align-items:center;gap:10px;margin:0 0 18px}.flow i{color:#888;font-style:normal;font-size:22px}
.flow span{border:2px solid #14171c;border-radius:10px;padding:12px 16px;font-size:17px;font-weight:600;background:#fff}.flow .t{border-color:#c9321f;color:#a02616}.flow .y{background:#14171c;color:#fff}
.title h1{font-size:66px;line-height:1.08;margin:90px 0 20px}.title p{font-size:24px;color:#555}.title .who{margin-top:90px;color:#14171c;font-weight:600}.title .note{font-size:14px}
.stats{display:flex;gap:24px;margin-top:40px}.stats div{flex:1;border-top:3px solid #c9321f;padding-top:14px}.stats b{display:block;font-size:40px}.stats span{color:#555;font-size:17px}
.chips{display:flex;flex-wrap:wrap;gap:7px;margin:-8px 0 18px}.chips em{font-style:normal;font-size:13px;padding:5px 10px;border-radius:20px;background:#e4f1e4;border:1px solid #b9d8b9}.chips em.Part,.chips em.Flak,.chips em.Fail{background:#fbe3df;border-color:#e3a59c}
.m{font-size:15px}.m th,.m td{padding:7px 12px}.flow+table{margin-top:14px}
a{color:#c9321f}.ask{background:#14171c;color:#fff;padding:18px 22px;border-radius:12px}small{font-weight:400}"""
body = "".join(f'<section>{f"<div class=k>{i+1} · {k}</div><h2>{h}</h2>" if k else ""}{b}</section>' for i, (k, h, b) in enumerate(S))
(ROOT / "docs/pitch-deck.html").write_text(f'<!doctype html><meta charset="utf-8"><title>boAt warranty voice agent: pitch</title><style>{CSS}</style>{body}')
subprocess.run(["node", str(ROOT / "docs/render.js")], check=True)
