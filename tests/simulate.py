#!/usr/bin/env python3
"""Simulated chat tests: same prompt and tool files as the live agent, real Mesa sandbox API.
This checks the LLM and tool logic only, NOT speech recognition, voice or phone latency.
Usage: python3 tests/simulate.py [IDs...]"""
import json, os, pathlib, re, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = dict(os.environ)
ENV.update(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l)
load = lambda p: json.loads(re.sub(r"\$\{(\w+)\}", lambda m: ENV[m.group(1)], p.read_text()))
TOOLS = {t["name"]: t for t in map(load, sorted((ROOT / "agent/tools").glob("*.json")))}
SPEC = [{"type": "function", "function": {k: t[k] for k in ("name", "description", "parameters")}} for t in TOOLS.values()]
SPEC.append({"type": "function", "function": {"name": "transfer_call_support", "description": "Transfer the call to a human specialist. Use only after raise_ticket returned a ticket number and you have read it.", "parameters": {"type": "object", "properties": {}}}})
CFG = load(ROOT / "agent/config.json")

def curl(url, headers, body=None, method="GET"):
    cmd = ["curl", "-sS", "-m", "60", "-X", method, url, "-w", "\n%{http_code}"]
    for h in headers:
        cmd += ["-H", h]
    if body is not None:
        cmd += ["--data-binary", "@-"]
    out = subprocess.run(cmd, input=body, capture_output=True, text=True).stdout
    return out.rsplit("\n", 1)

def call_tool(name, args):
    if name == "transfer_call_support":
        return "200", '{"transferred": true}'
    v = TOOLS[name]["value"]
    url, body = v["url"], None
    if v["method"] == "GET":
        url += "?" + urllib.parse.urlencode(args)
    else:
        body = json.dumps(args)
    text, code = curl(url, ["Authorization: " + v["api_token"], "Content-Type: application/json"], body, v["method"])
    return code, text

def llm(messages):
    body = json.dumps({"model": "openai/" + CFG["llm"]["model"].split("/")[-1], "temperature": CFG["llm"]["temperature"], "max_tokens": 200, "messages": messages, "tools": SPEC})
    text, code = curl("https://openrouter.ai/api/v1/chat/completions", ["Authorization: Bearer proxy-injected", "Content-Type: application/json"], body, "POST")
    if code != "200":
        raise RuntimeError(f"{code} {text[:300]}")
    return json.loads(text)["choices"][0]["message"]

def run(sc):
    messages = [{"role": "system", "content": (ROOT / "agent/prompt.md").read_text()}, {"role": "assistant", "content": CFG["welcome"]}]
    log, calls = [f"## {sc['id']} {sc['name']}", f"PASS IF: {sc['pass_if']}", f"AGENT: {CFG['welcome']}"], []
    for said in sc["caller"]:
        messages.append({"role": "user", "content": said}); log.append(f"CALLER: {said}")
        for _ in range(6):
            m = llm(messages); messages.append({k: v for k, v in m.items() if k in ("role", "content", "tool_calls") and v})
            if m.get("content"):
                log.append(f"AGENT: {m['content']}")
            if not m.get("tool_calls"):
                break
            for c in m["tool_calls"]:
                args = json.loads(c["function"]["arguments"] or "{}")
                code, result = call_tool(c["function"]["name"], args)
                calls.append(c["function"]["name"])
                log.append(f"  TOOL {c['function']['name']}({json.dumps(args)}) -> {code} {result[:150]}")
                messages.append({"role": "tool", "tool_call_id": c["id"], "content": result})
    log.append(f"CALLS: {calls}")
    return "\n".join(log)

if __name__ == "__main__":
    cases = [c for c in json.loads((ROOT / "tests/scenarios.json").read_text()) if not sys.argv[1:] or c["id"] in sys.argv[1:]]
    with ThreadPoolExecutor(6) as ex:
        out = "\n\n".join(ex.map(run, cases))
    (ROOT / "tests/transcripts.md").write_text(out + "\n")
    print(out)
