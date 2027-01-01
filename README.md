<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/hero-light.svg" />
  <img alt="MXCRO Kernel Telemetry HUD" src="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/hero-dark.svg" width="100%" />
</picture>

<br/>

<p align="center">
  <b>Naveen R (<code>NAVEEN X MXCRO</code>)</b> — B.E. Cybersecurity scholar building post-quantum crypto, autonomous AI firewalls, and local-first Windows/Android software. Zero cloud lock-in, zero bloat.
</p>

<p align="center">
  <a href="https://portfolio-smoky-phi-31.vercel.app/"><b>Portfolio</b></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/n%E1%B4%80%E1%B4%A0%E1%B4%87%E1%B4%87%C9%B4-r-83275b330">LinkedIn</a> &nbsp;·&nbsp;
  <a href="mailto:naveencys@gmail.com">naveencys@gmail.com</a> &nbsp;·&nbsp;
  <a href="https://t.me/mxcro_tel">Telegram</a> &nbsp;·&nbsp;
  <a href="https://discord.com/users/1544752428271013888">Discord</a>
</p>

<p align="center">
  <sub>📍 Salem, Tamil Nadu, India &nbsp;·&nbsp; EN / தமிழ் &nbsp;·&nbsp; Open to Cybersecurity Internships &amp; Full-Time Roles</sub>
</p>

<p align="center">
  <a href="#flagship-systems-dossier">Dossier</a> &nbsp;·&nbsp;
  <a href="#system-boundary-topology">Topology</a> &nbsp;·&nbsp;
  <a href="#commit-ohlc-momentum">OHLC Momentum</a> &nbsp;·&nbsp;
  <a href="#interactive-node-terminal">Interactive Terminal</a> &nbsp;·&nbsp;
  <a href="#live-ship-log">Ship Log</a> &nbsp;·&nbsp;
  <a href="#credentials--experience">Credentials</a>
</p>

---

### Flagship Systems Dossier

| System | Domain | Core Architecture & Measured Output | Stack |
| :--- | :--- | :--- | :--- |
| **[QUANT PQC](https://github.com/mxcro-exe/post-quantum-secure-communication)** | Cryptography | Hybrid `X25519 + ML-KEM-1024`, `ML-DSA-87`, `SLH-DSA`, Sealed Sender, `15m` TTL, ZK vault · **`73/73` pytest** | `Python` `Flask` `liboqs` `Web Crypto` |
| **[PatchShield](https://github.com/mxcro-exe/firewall)** | Kernel Defense | Autonomous *Prove-then-Patch* AI WAF · `20` defense modules · **`P99 < 0.84 ms`** · EN/தமிழ்/हिंदी UI | `FastAPI` `React 19` `WFP` `eBPF/XDP` |
| **[JARVIS](https://github.com/mxcro-exe/JARVIS-)** | Local AI Core | Offline-first desktop + Android assistant (`Ollama Qwen3` + CPU Whisper/Piper + `FLAG_SECURE` ADB guard) | `Python` `PySide6` `Ollama` `ADB` |
| **[MXCRO Desk](https://github.com/mxcro-exe/MXCRO-Desk)** | Native Suite | Cross-platform notes, NLP tasks, layered Win32 glass widgets & `UDP 47473` P2P LAN sync · `EN + தமிழ்` | `Flutter` `Riverpod 3` `Win32 C++` `Kotlin` |
| **[BatteryPulse](https://github.com/mxcro-exe/BatteryPulse)** | OS Utility | **Zero external deps** native WPF battery guard · Dual-role CoreAudio Mic-Guard · multi-channel alerts | `PowerShell 5.1` `.NET WPF` `CoreAudio` |
| **[ClearGram Studio](https://github.com/mxcro-exe/telegram-cleaner-)** | Privacy Tool | Local-first MTProto hygiene studio · Dry-Run → Quarantine → HTML/JSON Export → `YES DELETE` gate | `Telethon` `FastAPI` `PWA` |

---

### System Boundary Topology

```mermaid
flowchart LR
  subgraph Edge["Client & Native Hosts"]
    WIN["Win32 C++ · WFP · WPF · CoreAudio"]
    AND["Android Kotlin · Wireless ADB"]
    WEB["React 19 · Next.js 16 · PWA"]
  end
  subgraph Core["Local-First Engines"]
    PQC["QUANT PQC\nML-KEM-1024 · ML-DSA-87"]
    WAF["PatchShield\nDFA + ML + eBPF/XDP"]
    AI["JARVIS\nOllama + Whisper CPU"]
    DB["Drift SQLite\nWAL + FTS5 EN/TA"]
  end
  Edge --> Core
  WIN <-->|"UDP 47473 P2P"| AND
  WAF -->|"Prove-then-Patch"| WIN
```

---

### Commit OHLC Momentum

Weekly GitHub contribution flow rendered natively as financial OHLC candlesticks (a nod to my XAUUSD/SMC quant engines) — green for acceleration, rose for cooldown, gold curve for 4-week moving average.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/candles-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/candles-light.svg" />
  <img alt="MXCRO Commit OHLC Candlestick Chart" src="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/candles-dark.svg" width="100%" />
</picture>

---

### Interactive Node Terminal

Click any command below to execute it remotely via **GitHub Issues + GitHub Actions** — the output redraws right here on the `output` orphan branch and auto-closes the issue cleanly *(your profile handle stays credited as last visitor!)*.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/terminal-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/terminal-light.svg" />
  <img alt="MXCRO Interactive Terminal" src="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/terminal-dark.svg" width="100%" />
</picture>

<p align="center">
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Awhoami"><code>$ whoami</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Aprojects"><code>$ projects</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Astack"><code>$ stack</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Apqc"><code>$ pqc</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Awaf"><code>$ waf</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Ajarvis"><code>$ jarvis</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Adesk"><code>$ desk</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Acreds"><code>$ creds</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Acontact"><code>$ contact</code></a> &nbsp;·&nbsp;
  <a href="https://github.com/mxcro-exe/mxcro-exe/issues/new?template=terminal.yml&title=term%3Aping"><code>$ ping</code></a>
</p>

---

### Live Ship Log

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/activity-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/activity-light.svg" />
  <img alt="MXCRO Live Ship Log" src="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/activity-dark.svg" width="100%" />
</picture>

---

### Credentials &amp; Experience

| Track | Organization | Details |
| :--- | :--- | :--- |
| **Education** | Paavai Engineering College (`2023–2027`) | **B.E. Cybersecurity** · Namakkal, TN · **CGPA `7.83`** |
| **Internship** | Eduphoenix Solutions Pvt. Ltd. (`Jan–Feb 2026`) | Cybersecurity Intern — threat modeling, Kali Linux recon &amp; exploit labs |
| **Internship** | NUX Software Solutions (`2025–2026`) | Linux &amp; Cybersecurity Training — Coimbatore · Cert `NSS 09/RLSA/2061` |
| **Recognition** | Paavai Eng. College &amp; SNS College of Tech | **Project Expo Runner-Up (2nd Place)** · **HACKNEXT'25** 30-Hr National Hackathon |
| **Certifications** | **9 Verified Credentials** | 7 GUVI/HCL (Python, DB, ML, Scikit-Learn, AI, Chatbot) + Eduphoenix + NUX |

---

### Engineering Axioms

<details>
<summary><b>Expand operating principles &amp; full technical stack</b></summary>
<br/>

- **Local-first by default.** Keys, voice inference, SQLite stores, and sessions belong on the user's machine — never relayed blindly through third-party SaaS.
- **Prove before acting.** Sandbox virtual patches before kernel drop; Dry-Run before deleting chats; persist mute state before placing a call; test strategies on Demo first.
- **Zero-dependency discipline.** When native OS primitives (`PowerShell + WPF + CoreAudio`, `Win32 C++`, `WFP`, `eBPF`) solve the problem cleanly, skip Electron and runtime bloat.
- **Bilingual systems are first-class.** Engineering tools should serve English and Tamil (`Noto Sans Tamil` / Tanglish NLP / multilingual alerts) without second-rate UX.

| Domain | Technologies |
| :--- | :--- |
| **Security & Crypto** | `liboqs` (`ML-KEM-1024`, `ML-DSA-87`, `SLH-DSA`), `X25519`, `AES-256-GCM`, Windows `WFP`, Linux `eBPF/XDP`, `DFA`, Isolation Forest ML |
| **Languages** | `Python 3.11+`, `Dart 3`, `TypeScript`, `C++ (Win32)`, `Kotlin`, `PowerShell 5.1+`, `SQL`, `Pine Script` |
| **AI & Voice (Local)** | `Ollama (Qwen3)`, `faster-whisper (int8 CPU)`, `openWakeWord`, `Piper`, `edge-tts`, `MediaPipe`, `OpenCV`, `EasyOCR`, `LightGBM` |
| **Apps & Web** | `Flutter + Riverpod 3.x`, `Drift SQLite (WAL + FTS5)`, `PySide6`, `FastAPI`, `Flask + Socket.IO`, `Next.js 16`, `React 19`, `GSAP`, `Tailwind v4` |

</details>

<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/footer-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/footer-light.svg" />
  <img alt="MXCRO Footer" src="https://raw.githubusercontent.com/mxcro-exe/mxcro-exe/output/footer-dark.svg" width="100%" />
</picture>

<p align="center">
  <sub>Zero third-party stat cards · All SVGs generated by <a href="./scripts/generate_profile.py"><code>scripts/generate_profile.py</code></a> on an orphan <code>output</code> branch · <a href="./LICENSE">Proprietary © mxcro</a></sub>
</p>
