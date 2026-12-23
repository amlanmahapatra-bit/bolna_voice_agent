#!/usr/bin/env python3
"""Create or update the Bolna agent from the files in this folder. Usage: python3 agent/deploy.py
Reads MESA_API_KEY, TRANSFER_NUMBER (optional) and BOLNA_API_KEY from .env or the environment."""
import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = dict(os.environ)
if (ROOT / ".env").exists():
    ENV.update(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l)

def load(path):
    return json.loads(re.sub(r"\$\{(\w+)\}", lambda m: ENV[m.group(1)], path.read_text()))

def api(method, path, body=None):
    cmd = ["curl", "-sS", "-m", "60", "-X", method, "https://api.bolna.ai" + path, "-w", "\n%{http_code}"]
    if ENV.get("BOLNA_API_KEY"):
        cmd += ["-H", "Authorization: Bearer " + ENV["BOLNA_API_KEY"]]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
    out = subprocess.run(cmd, input=json.dumps(body) if body is not None else None, capture_output=True, text=True, check=True).stdout
    text, code = out.rsplit("\n", 1)
    if not code.startswith("2"):
        sys.exit(f"{method} {path} failed {code}: {text[:1500]}")
    return json.loads(text) if text else {}

cfg = load(ROOT / "agent/config.json")
tools, params = [], {}
for f in sorted((ROOT / "agent/tools").glob("*.json")):
    t = load(f)
    params[t["name"]] = t.pop("value")
    tools.append(t)
if ENV.get("TRANSFER_NUMBER"):
    name = "transfer_call_support"
    tools.append({"name": name, "key": "transfer_call",
                  "description": "Transfer the call to a human specialist. Use only AFTER raise_ticket has returned a ticket number and you have read it to the caller.",
                  "pre_call_message": {"en": "I am connecting you to a specialist now.", "hi": "मैं आपको specialist से connect कर रही हूँ।"},
                  "parameters": {"type": "object", "properties": {"call_sid": {"type": "string", "description": "unique call id"}}, "required": ["call_sid"]}})
    params[name] = {"method": "POST", "url": None, "api_token": None,
                    "param": json.dumps({"call_transfer_number": ENV["TRANSFER_NUMBER"], "call_sid": "%(call_sid)s"})}

io = {"provider": "plivo", "format": "wav"}
multi = {"multilingual_config": cfg["multilingual"]} if cfg.get("multilingual") else {}
body = {
    "agent_config": {
        "agent_name": cfg["agent_name"],
        "agent_welcome_message": cfg["welcome"],
        "tasks": [{
            "task_type": "conversation",
            "toolchain": {"execution": "parallel", "pipelines": [["transcriber", "llm", "synthesizer"]]},
            "tools_config": {
                "llm_agent": {"agent_type": "simple_llm_agent", "agent_flow_type": "streaming", "llm_config": cfg["llm"]},
                "transcriber": cfg["transcriber"],
                "synthesizer": cfg["synthesizer"],
                "input": io, "output": io,
                "api_tools": {"tools": tools, "tools_params": params},
                **multi,
            },
            "task_config": cfg["task_config"],
        }],
    },
    "agent_prompts": {"task_1": {"system_prompt": (ROOT / "agent/prompt.md").read_text()}},
}
idfile = ROOT / "agent/agent_id.txt"
if idfile.exists():
    aid = idfile.read_text().strip()
    api("PUT", f"/v2/agent/{aid}", body)
else:
    aid = api("POST", "/v2/agent", body)["agent_id"]
    idfile.write_text(aid + "\n")
print("agent", aid, "tools:", [t["name"] for t in tools])
