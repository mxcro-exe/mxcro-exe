"""Safe whitelist-only command processor for the interactive GitHub Issues terminal."""
import datetime as dt
import json
import os
import re
import sys

# Import renderer directly from sibling module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_profile import render_terminal  # noqa: E402
import xml.etree.ElementTree as ET

STATE_PATH = os.environ.get("TERMINAL_STATE_PATH", "data/terminal_state.json")
OUT_DIR = os.environ.get("OUT_DIR", "output_assets")
REPLY_PATH = os.environ.get("REPLY_PATH", "reply.md")

COMMANDS = {
    "whoami": [
        "NAVEEN X MXCRO (mxcro-exe) — B.E. Cybersecurity · Salem, TN",
        "stack  : Python · Dart/Flutter · Win32 C++ · Kotlin · PowerShell WPF · Next.js",
        "creds  : Paavai Eng. College (7.83 CGPA) · 2 Internships · 9 Verified Certs",
        "status : Open to Cybersecurity Internships & Full-Time Roles",
    ],
    "creds": [
        "EDU    : B.E. Cybersecurity · Paavai Eng. College (2023-2027) · CGPA 7.83",
        "EXP 01 : Cybersecurity Intern — Eduphoenix Solutions (Jan-Feb 2026)",
        "EXP 02 : Linux & Security Intern — NUX Software Solutions (NSS 09/RLSA/2061)",
        "AWARDS : Project Expo Runner-Up · HACKNEXT'25 30-Hr National Hackathon · 9 Certs",
    ],
    "contact": [
        "WEB      : https://portfolio-smoky-phi-31.vercel.app/",
        "EMAIL    : naveencys@gmail.com",
        "DISCORD  : mxcro__   |   TELEGRAM: @mxcro_tel",
        "GITHUB   : https://github.com/mxcro-exe",
    ],
    "projects": [
        "01. QUANT PQC      -> ML-KEM-1024 + ML-DSA-87 + SLH-DSA (73 pytest pass)",
        "02. PATCHSHIELD    -> Autonomous AI WAF · Windows WFP + Linux eBPF (P99 <0.84ms)",
        "03. JARVIS AI      -> Ollama Qwen3 + CPU Whisper/Piper + Wireless ADB",
        "04. MXCRO DESK     -> Flutter + Win32 C++ + Kotlin · UDP 47473 LAN Sync",
        "05. BATTERYPULSE   -> Zero-dep PS1/WPF · Dual-role CoreAudio Mic-Guard",
        "06. CLEARGRAM      -> Local-first Telethon MTProto hygiene studio",
    ],
    "stack": [
        "crypto   : liboqs, ML-KEM-1024, ML-DSA-87, SLH-DSA, X25519, AES-256-GCM",
        "defense  : FastAPI, DFA, Isolation Forest ML, Windows WFP, Linux eBPF/XDP",
        "local-ai : Ollama (Qwen3), faster-whisper int8 CPU, Piper, edge-tts, MediaPipe",
        "native   : Flutter/Riverpod 3.x, Drift SQLite FTS5, Win32 C++, PowerShell WPF",
    ],
    "pqc": [
        "QUANT — defeating Harvest-Now-Decrypt-Later:",
        "Hybrid X25519 + ML-KEM-1024 | Signed ML-DSA-87 | Sealed Sender | 15m TTL",
        "repo: github.com/mxcro-exe/post-quantum-secure-communication",
    ],
    "waf": [
        "PATCHSHIELD — closing the 60-day zero-day patch gap in < 2 min:",
        "Prove-then-Patch sandbox | 20 defense modules | EN / Tamil / Hindi UI",
        "repo: github.com/mxcro-exe/firewall",
    ],
    "jarvis": [
        "JARVIS — offline-first Windows + Android AI core (16GB RAM / 4GB VRAM):",
        "CPU voice loop keeps GPU free for Ollama | PySide6 Orb | FLAG_SECURE ADB guard",
        "repo: github.com/mxcro-exe/JARVIS-",
    ],
    "desk": [
        "MXCRO DESK — titanium glass productivity suite (Windows EXE + Android APK):",
        "Zero-Load Off-Switch | FTS5 EN/Tamil search | Layered Win32 HWND widgets",
        "repo: github.com/mxcro-exe/MXCRO-Desk",
    ],
    "ping": [
        "PING mxcro-node01 (127.0.0.1): 56 data bytes",
        "64 bytes from mxcro-node01: status=ONLINE ttl=64 time=0.42 ms",
        "thanks for visiting! drop a star on any flagship repo you like.",
    ],
}

def main():
    raw_title = os.environ.get("ISSUE_TITLE", "").strip()
    raw_user = os.environ.get("ISSUE_USER", "guest").strip()
    user = raw_user if re.match(r"^[A-Za-z0-9-]{1,39}$", raw_user) else "guest"

    m = re.match(r"^(?:term:\s*)?([a-z]{2,16})$", raw_title.lower().strip())
    cmd = m.group(1) if m else "whoami"
    if cmd not in COMMANDS:
        cmd = "whoami"

    state = {"runs": 0, "history": []}
    if os.path.exists(STATE_PATH):
        try:
            state = json.load(open(STATE_PATH, encoding="utf-8"))
        except Exception:
            pass

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    runs = int(state.get("runs", 0)) + 1
    history = list(state.get("history", []))
    history.append(f"{cmd} -> @{user}")
    history = history[-5:]

    new_state = {
        "runs": runs,
        "last_user": user,
        "last_cmd": cmd,
        "last_time": now,
        "output_lines": COMMANDS[cmd],
        "history": history,
    }

    os.makedirs(os.path.dirname(STATE_PATH) or ".", exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as fh:
        json.dump(new_state, fh, indent=2)

    os.makedirs(OUT_DIR, exist_ok=True)
    for mode in ("dark", "light"):
        p = os.path.join(OUT_DIR, f"terminal-{mode}.svg")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(render_terminal(new_state, mode))
        ET.parse(p)

    reply = (
        f"Executed **`{cmd}`** for **@{user}** (run `#{runs}` at `{now}`):\n\n"
        "```text\n" + "\n".join(COMMANDS[cmd]) + "\n```\n\n"
        "Your command is now live on the [mxcro-exe profile terminal](https://github.com/mxcro-exe) "
        "(auto-updated on the `output` branch; this issue will now close automatically)."
    )
    with open(REPLY_PATH, "w", encoding="utf-8") as fh:
        fh.write(reply)
    print(f"Processed command '{cmd}' for @{user} (run #{runs})")

if __name__ == "__main__":
    main()
