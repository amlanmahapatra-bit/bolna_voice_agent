#!/usr/bin/env python3
"""Builds docs/pitch-deck.pdf and docs/eval-set.md from docs/results.json and tests/scenarios.json."""
import json, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "docs/results.json").read_text())
SC = json.loads((ROOT / "tests/scenarios.json").read_text())
status = lambda i: R["results"].get(i, "Not yet run")

md = ["# Eval set: boAt warranty replacement agent", "", "Seed records are the mock data in the case deck. Sandbox date: Wednesday 23 December 2026.", "",
      "| ID | Scenario | Caller says, in order | Pass if | Result |", "|---|---|---|---|---|"]
md += [f"| {c['id']} | {c['name']} | {' → '.join(c['caller'])} | {c['pass_if']} | {status(c['id'])} |" for c in SC]
(ROOT / "docs/eval-set.md").write_text("\n".join(md) + "\n")

def esc(t):
    return t.replace("&", "&amp;")

def box(x, y, w, h, lines, kind="", sub=None):
    """Rounded SVG node with centred title lines and an optional small caption."""
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" class="n {kind}"/>'
    total = len(lines) * 21 + (len(sub) * 17 + 6 if sub else 0)
    cy = y + (h - total) / 2 + 16
    for i, t in enumerate(lines):
        o += f'<text x="{x+w/2}" y="{cy+i*21}" class="nt {kind}">{esc(t)}</text>'
    for i, t in enumerate(sub or []):
        o += f'<text x="{x+w/2}" y="{cy+len(lines)*21+3+i*17}" class="ns {kind}">{esc(t)}</text>'
    return o

def line(d, kind="", end=True):
    m = ' marker-end="url(#ar)"' if end and "r" not in kind else (' marker-end="url(#arr)"' if end else "")
    return f'<path d="{d}" class="l {kind}"{m}/>'

def label(x, y, t, cls="lb", anchor="middle"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{esc(t)}</text>'

def svg(h, body):
    marker = lambda i, c: f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
    return f'<svg viewBox="-2 0 1156 {h}" width="1156" style="margin-left:-2px" height="{h}"><defs>{marker("ar", "#161514")}{marker("arr", "#d4281c")}</defs>{body}</svg>'

def big(items, cls=""):
    return f'<div class="big {cls}">' + "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in items) + "</div>"

def bars(rows, top, cls=""):
    """Horizontal bar chart. rows: (label, value, shown text, style)."""
    return f'<div class="bars {cls}">' + "".join(
        f'<div class="bar"><span>{a}</span><i><u class="{k}" style="width:{v/top*100:.1f}%"></u></i><b>{t}</b></div>' for a, v, t, k in rows) + "</div>"

S = []  # (kicker, headline, body, footnote, css class)
demo = R["demo_link"]
S.append(("", "", f"""<div class="k">VOICE AI PITCH · FOR THE HEAD OF CUSTOMER SUPPORT, boAt</div>
<h1>A faulty product,<br>a pickup booked<br><em>in one call.</em></h1>
<p class="sub">Riya, a voice agent for warranty replacement. English or Hindi.</p>
<ol class="path"><li><b>Verify</b>mobile + pincode</li><li><b>Check</b>warranty and fault</li><li><b>Confirm</b>a clear yes</li><li class="on"><b>Book</b>courier pickup</li></ol>
<div class="foot"><div><b>Amlan Mahapatra</b><span>Section A · MSB_PGP27_018</span></div><div><b>Wednesday 23 December 2026</b><span>Mesa School case study · mock API and data · not affiliated with boAt</span></div></div>""", "", "cover"))

checks = ["Who is calling?", "Which order?", "Is it under warranty?", "When can a courier come?"]
S.append(("THE PROBLEM", "Every warranty call repeats the same four checks",
  big([("34M+", "units boAt sold in India in FY25¹"), ("₹82.6 cr", "boAt warranty expense in FY25²"), ("~14,000", "warranty calls a month<br><strong>our estimate</strong>³")])
  + '<div class="steps">' + "".join(f'<div><b>{i+1}</b>{t}</div>' for i, t in enumerate(checks)) + "</div>"
  + '<p class="lead">A person looks these up by hand, on every call, while a buyer with dead earbuds waits. Each call costs about <b>₹32</b> (estimate⁴).</p>',
  "¹ boAt updated DRHP (Oct 2025), as reported by Outlook Business. ² boAt Annual Report FY25 (₹825.77 million), third-party mirror at drive.altiusinvestech.com. ³ Assumes 0.5% of 34M units a year bring a call, divided by 12; deliberately conservative. ⁴ Outsourced agent ₹37,500 a month (caller.digital range ₹30,000–45,000), ~1,190 calls of 5 minutes.", ""))

jobs = [("Verify", "Mobile number and pincode, before anything is shared"), ("Check", "Warranty, and the fault in plain words"), ("Book", "A real courier slot, only after a clear yes"), ("Hand over", "Ticket for refund, damage or anger; transfer on phone calls")]
S.append(("WHY VOICE AI, WHY NOW", "Callers want to talk. Software can now finish the job.",
  '<div class="split"><div class="hero"><b>76%</b><span>of Indian consumers prefer voice calls over digital alternatives¹</span>'
  + big([("~2 s", "typical reply delay in our test calls"), ("₹2–5.52", "per minute, platform price²")], "mini") + '</div>'
  + '<div class="jobs">' + "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in jobs)
  + '<p>Built to answer without hold music, day or night. A menu can route a call; this finishes it.</p></div></div>',
  "¹ Truecaller/Kantar 2026, via Business Today; 1,000 consumers, a vendor survey. ² ₹5.52: bolna.ai standard list price. ₹2: volume rate quoted by a Bolna co-founder to Inc42. Delay: medians of 1.7–2.9 s across four voice calls.", ""))

say = [("Choose", "“English”"), ("Phone", "9200000301"), ("Pincode", "560102"), ("Problem", "“My Airdopes have no sound.”"), ("Slot", "“24 December, morning.” Then “Yes, book it.”"), ("Close", "“No, that’s all. Thank you.”")]
S.append(("LIVE DEMO", "Call Riya now: two minutes, start to finish",
  f'<a class="cta" href="{demo}"><span>▶ Open the web call</span><b>{demo.replace("https://", "")}</b></a>'
  + '<div class="split demo"><div><h3>What to say</h3>' + "".join(f'<div class="say"><span>{a}</span><b>{b}</b></div>' for a, b in say) + '</div>'
  + '<div><h3>What you should hear</h3><ol><li>Your name, only after verification</li><li>Warranty confirmed for the Airdopes</li><li>A read-back: product, fault, date, slot</li><li>A replacement number, one character at a time</li></ol>'
  + '<p class="tip">Booked already by an earlier tester? Riya reads the open replacement number and books nothing new. That is the duplicate guard.</p></div></div>',
  "Sandbox data only. Sandbox date is 23 December 2026. Live transfer is set up for phone calls only; not yet phone-tested.", ""))

# 5: call flow, one diagram
W, G = 150, 17
x = [i * (W + G) for i in range(7)]
f = label(0, 22, "HAPPY PATH", "cap", "start")
nodes = [(["Greet"], ["English or", "Hindi?"], ""), (["Verify"], ["mobile +", "pincode"], ""), (["Check", "warranty"], ["which item,", "what fault"], ""),
         (["Offer", "slots"], ["only real", "courier slots"], ""), (["Read back"], ["wait for a", "clear YES"], "red"), (["Book"], ["read RPL", "number"], ""), (["Thank you,", "goodbye"], ["agent ends", "the call¹"], "dark")]
for i, (t, s, k) in enumerate(nodes):
    f += box(x[i], 40, W, 124, t, k, s)
    if i:
        f += line(f"M{x[i]-G} 102H{x[i]-1}")
cx = lambda i: x[i] + W / 2
f += line(f"M{cx(1)} 164V322", "r") + line(f"M{cx(2)+28} 164V236H576V322", "r") + line(f"M{cx(2)+54} 164V204H967V322", "r")
f += label(0, 306, "THREE EDGE CASES", "cap red", "start")
edges = [(0, "Damaged, wrong item, refund, angry", ["Confirm, then ticket (angry: at once)", "Read ticket number and callback time", "Transfer to a human on phone calls"]),
         (391, "Warranty expired, water or breakage", ["Say why, once", "No booking", "Offer a ticket instead"]),
         (782, "Replacement already open", ["Read the open number and pickup", "Book nothing new", "No duplicate courier visit"])]
for ex, t, ls in edges:
    f += f'<rect x="{ex}" y="324" width="370" height="150" rx="12" class="n edge"/>' + label(ex + 185, 360, t, "et")
    f += "".join(label(ex + 185, 394 + j * 27, s, "es") for j, s in enumerate(ls))
S.append(("CALL FLOW", "One happy path, three ways it can go", svg(480, f),
  "¹ Hang-up after the closing thanks is configured but not yet tested on a call. Wrong pincode: asks again, shares nothing, stops after two failed tries.", ""))

# 6: under the hood
g = '<rect x="206" y="4" width="740" height="180" rx="16" class="zone"/>' + label(224, 28, "BOLNA VOICE PLATFORM", "cap", "start")
g += box(0, 52, 150, 108, ["Caller"], "dark", ["web or phone"])
g += box(230, 52, 200, 108, ["Speech to text"], "", ["Deepgram Nova-3", "backup: Sarvam Saaras"])
g += box(476, 52, 200, 108, ["LLM"], "red", ["gpt-4.1", "backup: OpenAI route"])
g += box(722, 52, 200, 108, ["Text to speech"], "", ["ElevenLabs v4 Turbo", "backup: Sarvam Bulbul"])
g += box(1002, 52, 150, 108, ["Caller"], "dark", ["hears Riya"])
for a, b in ((150, 229), (430, 475), (676, 721), (922, 1001)):
    g += line(f"M{a} 106H{b}")
g += line("M576 160V232", "r") + label(590, 212, "tool calls", "lb red", "start")
g += '<rect x="230" y="234" width="692" height="128" rx="12" class="n"/>' + label(250, 261, "6 CUSTOM TOOLS", "cap", "start")
for i, t in enumerate(["verify_customer", "check_warranty", "get_order_status", "get_pickup_slots", "book_replacement", "raise_ticket"]):
    bx, by = 250 + (i % 3) * 220, 274 + (i // 3) * 40
    g += f'<rect x="{bx}" y="{by}" width="212" height="32" rx="8" class="chip"/>' + label(bx + 106, by + 21, t, "mono")
g += line("M922 298H961") + box(962, 244, 190, 108, ["Mesa sandbox", "API"], "", ["mock orders"])
g += line("M576 362V410", "r") + label(590, 392, "escalation", "lb red", "start")
g += box(230, 412, 200, 78, ["raise_ticket"], "", ["TKT + callback time"]) + box(476, 412, 200, 78, ["Transfer Call"], "red", ["phone calls only¹"]) + box(722, 412, 200, 78, ["Human agent"], "dark", ["support desk"])
g += line("M430 451H475") + line("M676 451H721")
S.append(("UNDER THE HOOD", "Speech in, checked action out", svg(494, g),
  "¹ The transfer tool is configured but has never been tested on a phone. A provider outage has not been simulated. The agent speaks what the API returns, and says a filler line while a tool runs.", ""))

# 7: proof
def kind(i):
    s = status(i)
    if s.startswith("Partial"): return "part"
    if "previous version" in s and s.startswith("Pass on"): return "old"
    return "ok" if s.startswith("Pass") else "bad"
count = {k: sum(kind(c["id"]) == k for c in SC) for k in ("ok", "old", "part", "bad")}
mark = {"ok": "✓", "old": "✓", "part": "✕", "bad": "✕"}
grid = '<div class="tests">' + "".join(f'<div class="{kind(c["id"])}"><i>{mark[kind(c["id"])]}</i>{c["id"]} {c["name"]}</div>' for c in SC) + "</div>"
score = (f'<div class="score"><div><b>{count["ok"]}</b><span>pass: final version (text or voice)</span></div><div><b class="g">{count["old"]}</b><span>pass, previous version</span></div>'
         f'<div><b class="r">{count["part"] + count["bad"]}</b><span>partial: fixed, not re-run</span></div></div>')
lat = [("Call 1 · pass*", 1.96, 4.17), ("Call 2 · fail", 2.86, 4.60), ("Call 3 · pass*", 1.70, 5.14), ("Call 4 · pass*", 2.03, 3.79)]
chart = '<div class="lat"><h3>Reply delay on voice calls <small><i class="s1"></i>median <i class="s2"></i>worst</small></h3>' + "".join(
    f'<div class="lr"><span>{n}</span><i><u class="w" style="width:{w/5.5*100:.1f}%"></u><u class="m" style="width:{m/5.5*100:.1f}%"></u></i><b>{m:.2f} <em>/ {w:.2f} s</em></b></div>' for n, m, w in lat) + "</div>"
fails = [("Number said in pieces", "Kept restarting", "Join the pieces"), ("“Five zeros”", "Read as 9250000301", "Expand, then confirm ✓ retested"), ("“No, you do”", "Ticket without a clear yes", "Strict yes rule"),
         ("SMS promised", "No tool sends one", "Never promise messages"), ("“Thank you”", "Call did not end", "Hang-up rule, untested")]
tbl = '<table class="fx"><tr><th>Found on a real call</th><th>What happened</th><th>Fix</th></tr>' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in fails) + "</table>"
S.append(("PROOF", f"{len(SC)} test cases, 4 voice calls, failures shown",
  f'<div class="proof"><div>{score}{grid}</div><div>{chart}{tbl}</div></div>',
  '* Pass with problems. Delay = end of caller speech to agent audio, summed from Bolna per-turn timing; 7–10 turns a call, latest settings not re-measured. Most test cases are text simulations (same prompt, model and tools), not voice. <a href="https://github.com/amlanmahapatra-bit/bolna_voice_agent/blob/main/docs/eval-set.md">Full eval set</a>.', "tight"))

# 8: business case
percall = bars([("Human, low case³", 12, "₹12", "grey"), ("Human, estimate⁴", 32, "₹32", "ink"), ("AI, list price¹", 19, "₹19", "red"), ("AI, volume price²", 7, "₹7", "red")], 32)
monthly = bars([("Today, all human", 4.48, "₹4.48 L", "ink"), ("With Riya, list", 4.05, "₹4.05 L", "red"), ("With Riya, volume", 2.32, "₹2.32 L", "red")], 4.48)
S.append(("BUSINESS CASE", "Thin saving at list price, strong at volume price",
  f'<div class="split biz"><div><h3>Cost per call</h3>{percall}<h3>Monthly cost, 14,000 calls⁵</h3>{monthly}</div>'
  + '<div class="pay"><div><span>List price: monthly saving</span><b>₹0.43 L</b><em>pays back ₹3 lakh setup in ~7 months</em></div>'
  + '<div class="hl"><span>Volume price: monthly saving</span><b>₹2.16 L</b><em>pays back in under 2 months</em></div>'
  + '<p><strong>The honest low case:</strong> if a human call really costs ₹12, list price (₹19) does <strong>not</strong> save money.</p></div></div>'
  + '<p class="lead">Measured: <b>₹15</b> for a 2.8-minute call on the standard stack; <b>₹37</b> for 3.6 minutes on the premium demo voice. Production uses the standard stack.</p>',
  "¹ bolna.ai list ₹5.52/min × 3.5 min. ² ₹2/min, Bolna co-founder quoted by Inc42. ³ About ₹2.40 per paid minute, salary only (Acefone vendor blog), 5-minute call. ⁴ Estimate, see slide 2. ⁵ With Riya, 30% of calls also reach a human (70% containment is an estimate). Setup cost is an estimate. L = lakh. ₹90 per US dollar.", "tight"))

risks = [("Order details reach the wrong person", "Phone and pincode checked first. Nothing shared until verified. Stops after two failed tries.", "Add OTP: phone + pincode is weak proof."),
         ("A pickup the caller never agreed to", "Full read-back, then a clear yes. “Maybe” is not yes. A booking is never retried.", "Enforce consent on the server, not just in the prompt."),
         ("An invented date, rule or refund", "Speaks what tools return. No refunds or exceptions. The rest becomes a ticket for a human.", "Test Hindi and noisy lines before rollout.")]
S.append(("TOP 3 RISKS", "What could go wrong, and what stops it",
  '<div class="risks">' + "".join(f'<div><b class="num">{i+1}</b><h3>{a}</h3><label>Guardrail today</label><p>{b}</p><label>Before real rollout</label><p>{c}</p></div>' for i, (a, b, c) in enumerate(risks)) + "</div>",
  "Today the guardrails live in the prompt. The SMS the agent once invented shows why they need testing on every change.", ""))

weeks = [("Week 1", "Shadow", "Read-only verify and warranty check", "5% of calls"), ("Week 2", "Book", "In-warranty audio products only", "every booking audited"), ("Week 3", "Widen", "Hindi and English", "20% of warranty calls"), ("Week 4", "Decide", "Review the numbers", "go or no-go")]
S.append(("PILOT AND ASK", "Four weeks, one number decides",
  '<div class="weeks">' + "".join(f'<div><span>{a}</span><b>{b}</b><p>{c}</p><em>{d}</em></div>' for a, b, c, d in weeks) + "</div>"
  + '<div class="split gate"><div class="metric"><b>≥60%</b><span>of warranty calls resolved with no human. The one metric.</span></div>'
  + '<div class="rules"><p><strong>Go</strong> if 60% or more, with zero bookings without a yes and zero details shared before verification.</p><p><strong>No-go</strong> otherwise.</p></div></div>'
  + '<div class="ask"><b>Our ask</b><span>A sandbox of your order and courier APIs · 5% of warranty calls, 20% in week 3 · one support lead, one hour a week</span></div>', "", ""))

CSS = """@page{size:1280px 720px;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,'Liberation Sans',Arial,sans-serif;color:#161514;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:1280px;height:720px;padding:40px 64px 0;background:#f7f4ee;position:relative;overflow:hidden;page-break-after:always}
.k{color:#d4281c;font-weight:700;letter-spacing:2px;font-size:14px}h2{font-size:40px;letter-spacing:-1px;margin:8px 0 0;line-height:1.15}
main{height:524px;margin-top:20px;display:flex;flex-direction:column;justify-content:space-between}
h3{font-size:19px}strong{color:#d4281c}a{color:#d4281c}p{font-size:19px;line-height:1.45}
.src{position:absolute;left:64px;right:100px;bottom:16px;font-size:11px;line-height:1.45;color:#69645c}.pg{position:absolute;right:64px;bottom:16px;font-size:13px;color:#69645c}
.lead{font-size:21px;border-left:4px solid #d4281c;padding:4px 0 4px 18px}
.cover{padding:64px 72px;border-left:18px solid #d4281c}.cover h1{font-size:82px;line-height:1.04;letter-spacing:-3px;margin-top:54px}.cover h1 em{font-style:normal;color:#d4281c}
.cover .sub{font-size:25px;color:#55514a;margin-top:30px}.path{position:absolute;right:72px;top:140px;width:280px;list-style:none}.path li{position:relative;border:1.5px solid #161514;background:#fff;border-radius:14px;padding:14px 22px;margin-bottom:28px;font-size:16px;color:#55514a;height:82px}.path li b{display:block;font-size:24px;color:#161514}.path li+li:before{content:"";position:absolute;left:38px;top:-30px;height:28px;border-left:2px solid #d4281c}.path .on{background:#d4281c;border-color:#d4281c;color:#fff}.path .on b{color:#fff}
.foot{position:absolute;left:72px;right:72px;bottom:44px;border-top:2px solid #161514;padding-top:18px;display:flex;justify-content:space-between}
.foot b{display:block;font-size:19px}.foot span{font-size:14px;color:#55514a}.foot div+div{text-align:right}
.big{display:flex;gap:28px}.big div{flex:1;border-top:4px solid #161514;padding-top:14px}.big b{display:block;font-size:84px;letter-spacing:-3px;line-height:1.1}.big span{display:block;font-size:18px;color:#55514a;line-height:1.4}.big div:last-child{border-color:#d4281c}.big div:last-child b{color:#d4281c}
.steps{display:flex;gap:14px}.steps div{flex:1;background:#fff;border:1px solid #ddd8cd;border-radius:12px;padding:26px 20px;font-size:21px;font-weight:600;line-height:1.3;height:150px}.steps b{display:block;color:#d4281c;font-size:34px;margin-bottom:12px}
.split{display:flex;gap:48px}.split>*{flex:1}
.hero>b{display:block;font-size:190px;letter-spacing:-9px;line-height:1;color:#d4281c}.hero>span{display:block;font-size:24px;line-height:1.35;margin:8px 0 56px;max-width:460px}
.mini b{font-size:44px;letter-spacing:-1px}.mini span{font-size:15px}.big.mini div:last-child{border-color:#161514}.big.mini div:last-child b{color:#161514}
.jobs>div{background:#fff;border:1px solid #ddd8cd;border-radius:12px;padding:18px 22px;margin-bottom:14px;display:flex;align-items:center;gap:18px;height:92px}.jobs>div b{font-size:25px;width:140px;flex:none}.jobs span{font-size:17px;line-height:1.4}.jobs p{font-size:18px;margin-top:12px;color:#55514a}
.cta{display:flex;align-items:center;justify-content:space-between;background:#d4281c;color:#fff;text-decoration:none;border-radius:14px;padding:26px 32px}.cta span{font-size:22px;font-weight:600}.cta b{font-size:36px;letter-spacing:-.5px}
.demo{height:398px}.demo>div{background:#fff;border:1px solid #ddd8cd;border-radius:14px;padding:22px 28px}.demo h3{margin-bottom:8px}
.say{display:flex;gap:16px;align-items:baseline;border-top:1px solid #e8e4da;padding:13px 0}.say span{width:80px;flex:none;font-size:14px;color:#69645c}.say b{font-size:20px}
ol{list-style-position:inside}li{font-size:19px;border-top:1px solid #e8e4da;padding:14px 0}li::marker{color:#d4281c;font-weight:700}.tip{font-size:15px;color:#55514a;background:#f7f4ee;border-radius:8px;padding:12px 14px;margin-top:12px}
svg{display:block;margin:auto 0;font-family:inherit}.n{fill:#fff;stroke:#161514;stroke-width:1.5}.n.red{fill:#d4281c;stroke:#d4281c}.n.dark{fill:#161514}.n.edge{stroke:#d4281c;stroke-width:2}
.nt{font-size:18px;font-weight:700;text-anchor:middle;fill:#161514}.ns{font-size:14px;text-anchor:middle;fill:#55514a}.nt.red,.ns.red,.nt.dark,.ns.dark{fill:#fff}
.l{fill:none;stroke:#161514;stroke-width:2}.l.r{stroke:#d4281c}.cap{font-size:13px;font-weight:700;letter-spacing:2px;fill:#69645c}.cap.red,.lb.red{fill:#d4281c}.lb{font-size:14px;font-weight:600}
.et{font-size:18px;font-weight:700}.es{font-size:16px;fill:#3d3a35}.zone{fill:#eeeae1;stroke:#bdb7aa;stroke-dasharray:5 5}.chip{fill:#f7f4ee;stroke:#ddd8cd}.mono{font-family:'JetBrains Mono',monospace;font-size:14px}
.proof{display:flex;gap:36px}.proof>div:first-child{width:476px;flex:none}.proof>div+div{flex:1}
.score{display:flex;gap:14px;margin-bottom:16px}.score div{flex:1;border-top:4px solid #161514;padding-top:6px}.score b{display:block;font-size:52px;line-height:1.1}.score .g{color:#8a847a}.score .r{color:#d4281c}.score span{font-size:13px;color:#55514a}
.tests{display:grid;grid-template-columns:1fr 1fr;gap:5px 8px}.tests div{font-size:13px;background:#fff;border:1px solid #ddd8cd;border-radius:6px;padding:0 8px;height:29px;line-height:27px;white-space:nowrap}.tests div:last-child{grid-column:auto}.tests i{font-style:normal;font-weight:700;margin-right:7px}
.tests .old{color:#6d675e;background:transparent}.tests .part,.tests .bad{background:#d4281c;border-color:#d4281c;color:#fff}
.lat{background:#fff;border:1px solid #ddd8cd;border-radius:12px;padding:16px 20px}.lat h3{font-size:17px;display:flex;justify-content:space-between;margin-bottom:8px}small{font-size:13px;font-weight:400;color:#55514a}small i{display:inline-block;width:11px;height:11px;background:#161514;margin:0 5px 0 12px}small .s2{background:#efb3ac}
.lr{display:flex;align-items:center;gap:12px;height:32px}.lr span{width:104px;font-size:13px}.lr i{flex:1;height:18px;position:relative}.lr u{position:absolute;left:0;top:0;height:18px;border-radius:3px}.lr .w{background:#efb3ac}.lr .m{background:#161514}.lr b{width:110px;font-size:15px}.lr em{font-style:normal;font-weight:400;color:#d4281c}
.fx{width:100%;border-collapse:collapse;margin-top:14px;font-size:14px}.fx th{text-align:left;font-size:13px;color:#69645c;font-weight:600;padding:0 8px 6px;border-bottom:2px solid #161514}.fx td{padding:0 8px;height:40px;border-bottom:1px solid #ddd8cd}
.biz{gap:44px}.biz>div:first-child{flex:1.55}.biz h3{margin:0 0 8px}.bars{margin-bottom:18px}.bar{display:flex;align-items:center;gap:14px;height:37px}.bar span{width:178px;font-size:16px}.bar i{flex:1;height:28px}.bar u{display:block;height:28px;border-radius:4px}.bar b{width:92px;font-size:20px}
u.ink{background:#161514}u.red{background:#d4281c}u.grey{background:#a9a397}
.pay>div{background:#fff;border:1px solid #ddd8cd;border-radius:12px;padding:16px 22px;margin-bottom:14px}.pay span{display:block;font-size:15px}.pay b{display:block;font-size:56px;letter-spacing:-2px;line-height:1.2}.pay em{font-style:normal;font-size:15px;color:#55514a}.pay .hl{background:#161514;color:#fff;border-color:#161514}.pay .hl em{color:#d8d4cc}.pay p{font-size:16px;border:2px solid #d4281c;border-radius:12px;padding:14px 18px}
.biz+.lead{font-size:18px}
.risks{display:flex;gap:22px;height:100%;padding:8px 0 6px}.risks>div{flex:1;background:#fff;border:1px solid #ddd8cd;border-top:6px solid #d4281c;border-radius:12px;padding:24px 26px}.num{display:block;font-size:80px;line-height:1;color:#d4281c;margin-bottom:14px}.risks h3{font-size:24px;line-height:1.25;height:88px}
label{display:block;font-size:13px;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#69645c;border-top:1px solid #ddd8cd;padding-top:12px;margin:12px 0 6px}.risks p{font-size:19px}.risks>div{display:flex;flex-direction:column}.risks label:nth-of-type(2){margin-top:auto}.risks label+p{min-height:56px}
.weeks{display:flex;gap:14px}.weeks>div{flex:1;border-top:5px solid #161514;background:#fff;padding:16px 18px;height:178px;position:relative}.weeks>div:last-child{border-color:#d4281c}.weeks span{font-size:13px;color:#69645c}.weeks b{display:block;font-size:28px;margin:2px 0 8px}.weeks p{font-size:16px}.weeks em{position:absolute;left:18px;bottom:14px;font-style:normal;font-size:14px;font-weight:700;color:#d4281c}
.gate{align-items:center}.metric{display:flex;align-items:center;gap:22px}.metric b{font-size:108px;letter-spacing:-5px;color:#d4281c;line-height:1;white-space:nowrap}.metric span{font-size:19px;line-height:1.4}.rules p{font-size:19px;margin:6px 0}
.ask{background:#161514;color:#fff;border-radius:14px;padding:30px 32px;display:flex;align-items:center;gap:30px;margin-bottom:8px}.ask b{font-size:30px;white-space:nowrap}.ask span{font-size:20px;line-height:1.45}"""

body = ""
for i, (k, h, b, src, cls) in enumerate(S):
    if k:
        b = f'<div class="k">{i+1} · {k}</div><h2>{h}</h2><main>{b}</main>' + (f'<p class="src">{src}</p>' if src else "") + f'<span class="pg">{i+1}</span>'
    body += f'<section class="{cls}">{b}</section>'
(ROOT / "docs/pitch-deck.html").write_text(f'<!doctype html><meta charset="utf-8"><title>boAt warranty voice agent: pitch</title><style>{CSS}</style>{body}')
subprocess.run(["node", str(ROOT / "docs/render.js")], check=True)
