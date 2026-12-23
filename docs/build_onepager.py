#!/usr/bin/env python3
"""Builds docs/one-pager.{md,html,pdf} from the content below. Usage: python3 docs/build_onepager.py [preview.png]"""
import html, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DEMO = "https://boat-riya-voice-agent.vercel.app"
REPO = "https://github.com/amlanmahapatra-bit/bolna_voice_agent"

TITLE = "Riya: a warranty replacement booked in one call"
SUB = ("boAt warranty voice agent, inbound, English or Hindi (chosen at start) · Amlan Mahapatra, Section A, "
       "MSB_PGP27_018 · 23 Dec 2026 · Mesa case, mock sandbox API and data, not affiliated with boAt")

# Headline tiles: value, label
TILES = [
    ("2.03 s / 3.79 s", "Reply delay per turn, median / worst (latest call, 7 turns). Worst on any call: 5.14 s"),
    ("≈ ₹15", "Measured cost, 2.8-min call, standard stack (₹5.3/min). Premium demo: ≈ ₹29–37 per call"),
    ("₹0.43–2.16 lakh", "Estimated monthly saving, list to volume price. None at list if a human call costs only ₹12"),
]

# Blocks: ("h", heading) | ("p", text) | ("ul", [items]) | ("t", [header, *rows])
FLOW = [("flow", [("STT", "Deepgram Nova-3", "backup: Saaras"),
                  ("LLM", "gpt-4.1", "backup: OpenAI route"),
                  ("TTS", "ElevenLabs v4 Turbo", "backup: Bulbul"),
                  ("Tools", "6 custom (Bolna)", "Mesa sandbox API"),
                  ("Handoff", "Ticket + transfer", "never phone-tested")])]

LEFT = [
    ("h", "What the agent does"),
    ("p", "Verifies mobile + pincode, checks warranty, offers listed pickup slots, books **only after a clear yes**. "
          "Damage on arrival, wrong item, refund or angry caller: ticket, plus transfer on phone calls. "
          "Set to hang up after the closing thanks (not yet call-tested)."),
    ("h", "Latency per turn: caller stops → agent audio¹"),
    ("t", [["Web call", "Stack", "Turns", "Median", "Worst", "Result"],
           ["C1", "standard", "8", "1.96 s", "4.17 s", "Pass*"],
           ["C2", "standard", "9", "2.86 s", "4.60 s", "Fail"],
           ["C3", "premium", "10", "1.70 s", "5.14 s", "Pass*"],
           ["C4 (public)", "premium", "7", "2.03 s", "3.79 s", "Pass*"]]),
    ("p", "*with problems. Standard: gpt-4.1-mini + Sarvam voice. Premium: gpt-4.1 + ElevenLabs. Delay settings lowered after C4 are **not re-measured**."),
    ("h", "Where the time goes (C4, median per hop)"),
    ("t", [["Turn end + transcribe", "LLM", "Voice", "Tool API"],
           ["**1.05 s**", "0.72 s", "0.10 s", "0.52–0.55 s"]]),
    ("p", "A spoken filler covers tool calls (0.2–0.55 s over all calls). Hop medians need not add to the turn median."),
    ("h", "Cost per call (measured wallet)²"),
    ("t", [["Call", "Length", "USD", "≈ ₹"],
           ["C1, standard stack", "2.8 min", "$0.165", "15"],
           ["C4, premium demo stack", "2.8 min", "$0.323", "29"],
           ["C3, premium demo stack", "3.6 min", "$0.414", "37"]]),
    ("p", "Premium (≈ ₹10/min) can cost **more than a human call**. Production plan: standard stack."),
    ("h", "If a provider goes down"),
    ("ul", ["STT, LLM, voice: backups configured; **no outage simulated**.",
            "API lookup fails: one retry, then ticket. No retry on bookings or tickets.",
            "Transfer fails: callback promised. Bolna itself has no backup."]),
    ("h", "How invention is prevented"),
    ("ul", ["No order detail before mobile + pincode match; this caller's orders only.",
            "Dates, slots, IDs, eligibility only from tool replies; unknowns become a ticket.",
            "Read-back, then a clear yes (\u201cmaybe\u201d is not yes). No refund or exception promises.",
            "**Prompt rules only; the server does not enforce them.**"]),
]

RIGHT = [
    ("h", "Test results: 23 cases, 4 voice calls"),
    ("ul", ["14 pass in text simulation on the final version; T20 (grouped digits) passes on voice.",
            "6 passed on the previous version only; 2 partial (refund: no transfer; angry caller: two tickets), fixed, not re-run.",
            "Text tests skip speech, voice, language switch, latency, transfer."]),
    ("h", "What did not work"),
    ("p", "Number said in pieces: agent kept restarting. \u201cFive zeros\u201d read as 9250000301. Ticket raised without a clear yes. "
          "SMS promised that does not exist. Call did not end after \u201cthank you\u201d. Premium voice costs more than a human. "
          "Fixes are not all re-tested on calls."),
    ("h", "Known limits"),
    ("p", "Mobile + pincode is weak identity (needs OTP). Words spoken over a filler can be lost. No Telegram/email: sandbox has no notify endpoint. "
          "No logged voice test of Hindi. Standard stack predates later prompt fixes."),
    ("h", "Business case (estimates unless sourced)"),
    ("p", "**Buyer: Head of Customer Support.** boAt, FY25: 34 million+ units sold in India, revenue ₹3,070 crore³, warranty expense about ₹82.6 crore⁴. "
          "Replacement claims: 4.51% of sales orders (Apr–Sep 2021, 86 third-party service centres)⁵. "
          "76% of Indians prefer voice calls (vendor survey)⁶."),
    ("t", [["14,000 calls/month (est.)⁷", "List", "Volume"],
           ["AI cost per 3.5-min call⁸", "₹19", "₹7"],
           ["Human cost per call (est.)⁹", "₹32", "₹32"],
           ["Today, all human, per month", "₹4.48 lakh", "₹4.48 lakh"],
           ["AI on all + 30% to human (est.)", "₹4.05 lakh", "₹2.32 lakh"],
           ["**Monthly saving**", "**₹0.43 lakh**", "**₹2.16 lakh**"],
           ["Payback, ₹3 lakh setup (est.)", "≈ 7 months", "< 2 months"]]),
    ("p", "**Downside:** if a human call costs only ≈ ₹12 (salary only)¹⁰, the ₹19 list rate **does not save money**."),
    ("h", "At 10,000 calls a day (plan)"),
    ("p", "Smaller model, negotiated rate, server-side guardrails, OTP, more concurrency, monitoring, evals in CI."),
    ("h", "Pilot and ask"),
    ("p", "Week 1 read-only shadow on 5% of calls; 2 audited booking for in-warranty audio; 3 20% of warranty calls; 4 decide. "
          "**Go** only if ≥60% resolved without a human, zero bookings without a yes, zero details before verification."),
    ("p", "**Ask:** order + courier API sandbox, warranty calls for 4 weeks (5%, 20% in week 3), one support lead one hour a week."),
]

LINKS = [("Talk to Riya", DEMO), ("Code", REPO), ("Log", REPO + "/blob/main/docs/test-log.md"),
         ("Cases", REPO + "/blob/main/docs/eval-set.md"), ("Deck", REPO + "/blob/main/docs/pitch-deck.pdf")]

NOTES = [
    "¹ Bolna per-turn timing fields, summed; 23 Dec 2026; small sample.",
    "² ₹90/USD assumed.",
    "³ Outlook Business, Oct 2025 (updated DRHP).",
    "⁴ boAt Annual Report FY25, ₹825.77 million (mirror: drive.altiusinvestech.com).",
    "⁵ boAt DRHP, Jan 2022 (BSE).",
    "⁶ Truecaller/Kantar 2026, Business Today, n=1,000.",
    "⁷ 0.5% of 34M units a year, ÷12.",
    "⁸ bolna.ai list ₹5.52/min; ₹2/min volume, Bolna co-founder in Inc42.",
    "⁹ ₹37,500/month agent (caller.digital: ₹30–45k), ~1,190 five-min calls; 70% containment estimated.",
    "¹⁰ ₹2.40/paid min, Acefone vendor blog.",
]


def inline(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s, quote=False))


def to_html(blocks):
    out = []
    for kind, v in blocks:
        if kind == "h":
            out.append(f"<h2>{inline(v)}</h2>")
        elif kind == "p":
            out.append(f"<p>{inline(v)}</p>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in v) + "</ul>")
        elif kind == "t":
            head = "".join(f"<th>{inline(c)}</th>" for c in v[0])
            rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in v[1:])
            out.append(f"<table><tr>{head}</tr>{rows}</table>")
        elif kind == "flow":
            out.append('<div class="flow">' + "".join(
                f"<div><em>{a}</em><b>{b}</b><span>{c}</span></div>" for a, b, c in v) + "</div>")
    return "\n".join(out)


def to_md(blocks):
    out = []
    for kind, v in blocks:
        if kind == "h":
            out.append(f"## {v}")
        elif kind == "p":
            out.append(v)
        elif kind == "ul":
            out.append("\n".join(f"- {i}" for i in v))
        elif kind == "t":
            row = lambda r: "| " + " | ".join(r) + " |"
            out.append("\n".join([row(v[0]), "|" + "---|" * len(v[0])] + [row(r) for r in v[1:]]))
        elif kind == "flow":
            out.append(" → ".join(f"**{a}:** {b} ({c})" for a, b, c in v))
    return "\n\n".join(out)


CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{width:210mm;font-family:Inter,'Liberation Sans',Arial,sans-serif;color:#171a20;font-size:9pt;line-height:1.28;-webkit-print-color-adjust:exact}
.page{width:210mm;height:297mm;padding:7mm 8mm 6mm;display:flex;flex-direction:column;overflow:hidden}
h1{font-size:18pt;line-height:1.15;letter-spacing:-.3px}
.sub{color:#555c66;margin-top:.6mm}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin:2mm 0 1.6mm}
.tiles div{border-top:2.5pt solid #c9321f;background:#f5f3ee;padding:1mm 2.2mm}
.tiles b{display:block;font-size:15pt;line-height:1.2}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:5mm;flex:1;min-height:0}
h2{font-size:9.6pt;color:#a82a19;border-bottom:.6pt solid #d9d5cc;margin:1.7mm 0 .8mm}
p{margin-bottom:.6mm}
ul{padding-left:3.2mm}
table{width:100%;border-collapse:collapse;margin-bottom:.7mm;font-variant-numeric:tabular-nums}
th{text-align:left;font-weight:600;color:#555c66;background:#f5f3ee}
th,td{padding:.3mm 1mm;border-bottom:.5pt solid #e2dfd7;white-space:nowrap}
.flow{display:grid;grid-template-columns:repeat(5,1fr);gap:3.4mm}
.flow div{border-top:2.5pt solid #171a20;background:#f5f3ee;padding:.8mm 1.4mm;position:relative}
.flow div:not(:last-child)::after{content:'→';position:absolute;right:-3.2mm;top:3.4mm;color:#555}
.flow em{display:block;font-style:normal;font-weight:700;color:#a82a19}
.flow b,.flow span{display:block}.flow span{color:#555c66}
.foot{border-top:.8pt solid #171a20;padding-top:1mm;margin-top:1mm}
.links{margin-bottom:.6mm}a{color:#1553a5;text-decoration:none}
.notes{font-size:9pt;line-height:1.2;color:#60666f}
"""


def main():
    links = " · ".join(f'<b>{t}</b> <a href="{u}">{u.split("//")[1]}</a>' if t in ("Talk to Riya", "Code")
                       else f'<a href="{u}">{t}</a>' for t, u in LINKS)
    tiles = "".join(f"<div><b>{a}</b>{inline(b)}</div>" for a, b in TILES)
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{CSS}</style></head><body>
<div class="page"><h1>{TITLE}</h1><p class="sub">{SUB}</p><div class="tiles">{tiles}</div>
{to_html(FLOW)}
<div class="cols"><div>{to_html(LEFT)}</div><div>{to_html(RIGHT)}</div></div>
<div class="foot"><p class="links">{links}</p><p class="notes">{html.escape("  ".join(NOTES), quote=False)}</p></div></div></body></html>
"""
    (DOCS / "one-pager.html").write_text(page)
    md = [f"# {TITLE}", SUB, "\n".join(f"- **{a}**: {b}" for a, b in TILES), "## Architecture", to_md(FLOW), to_md(LEFT), to_md(RIGHT),
          "## Links", "\n".join(f"- {t}: {u}" for t, u in LINKS), "## Sources and assumptions", "\n".join(f"- {n}" for n in NOTES)]
    (DOCS / "one-pager.md").write_text("\n\n".join(md) + "\n")

    js = """
const { chromium } = require('playwright');
(async () => {
  const [src, pdf, png] = process.argv.slice(1);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
  await pg.goto('file://' + src);
  await pg.evaluate(() => document.fonts.ready);
  const m = await pg.evaluate(() => {
    const foot = document.querySelector('.foot').getBoundingClientRect();
    const cols = [...document.querySelectorAll('.cols > div')].map(d => d.lastElementChild.getBoundingClientRect().bottom);
    return { footTop: foot.top, footBottom: foot.bottom, cols, height: innerHeight };
  });
  console.log(JSON.stringify(m));
  if (png) await pg.screenshot({ path: png });
  await pg.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true });
  await b.close();
  if (Math.max(...m.cols) > m.footTop || m.footBottom > m.height) { console.error('OVERFLOW'); process.exit(1); }
})();
"""
    pdf = DOCS / "one-pager.pdf"
    subprocess.run(["node", "-e", js, str(DOCS / "one-pager.html"), str(pdf), *sys.argv[1:2]], check=True)
    pages = len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))
    print("pages", pages)
    if pages != 1:
        sys.exit("one-pager is not exactly one page")


if __name__ == "__main__":
    main()
