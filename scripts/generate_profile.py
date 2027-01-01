"""Custom zero-dependency Python SVG engine for mxcro-exe/mxcro-exe.
Generates 10 bespoke Dark/Light adaptive animated SVGs directly from real GitHub GraphQL data:
  - hero-{dark,light}.svg       (Kernel & Security Telemetry neofetch HUD)
  - candles-{dark,light}.svg    (52-Week Contribution OHLC Candlestick Chart)
  - terminal-{dark,light}.svg   (Live Interactive Issue-Driven Terminal)
  - activity-{dark,light}.svg   (Auto-Updated Ship Log & Releases Feed)
  - footer-{dark,light}.svg     (Minimalist Horizon Divider)

Runs both inside GitHub Actions (using GITHUB_TOKEN) and locally (using a JSON snapshot).
Zero third-party stat APIs. Pure Python 3 stdlib.
"""
import datetime as dt
import html
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

OWNER = os.environ.get("GH_PROFILE_OWNER", "mxcro-exe")
OUT_DIR = os.environ.get("OUT_DIR", "output_assets")
STATE_PATH = os.environ.get("TERMINAL_STATE_PATH", "data/terminal_state.json")
SNAPSHOT_PATH = os.environ.get("PROFILE_SNAPSHOT_PATH", "")

THEMES = {
    "dark": dict(
        bg="#080B10",
        card="#0D1219",
        card2="#111824",
        border="#1E293B",
        accent="#0A84FF",
        accent2="#10B981",
        gold="#F59E0B",
        red="#F43F5E",
        text="#F1F5F9",
        muted="#94A3B8",
        dim="#475569",
        grid="#162030",
        cursor="#10B981",
        chip_bg="#0F172A",
    ),
    "light": dict(
        bg="#F6F8FA",
        card="#FFFFFF",
        card2="#F0F3F6",
        border="#D0D7DE",
        accent="#0969DA",
        accent2="#1A7F37",
        gold="#9A6700",
        red="#CF222E",
        text="#1F2328",
        muted="#57606A",
        dim="#8C959F",
        grid="#E8ECEF",
        cursor="#1A7F37",
        chip_bg="#F3F4F6",
    ),
}

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    createdAt
    followers { totalCount }
    repositories(first: 50, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        pushedAt
        releases(first: 5) { totalCount }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalRepositoryContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          firstDay
          contributionDays { contributionCount date }
        }
      }
    }
  }
}
"""

def esc(s):
    return html.escape(str(s), quote=True)

def fetch_profile_data():
    if SNAPSHOT_PATH and os.path.exists(SNAPSHOT_PATH):
        raw = json.load(open(SNAPSHOT_PATH, encoding="utf-8-sig"))
        node = raw.get("data", {}).get("viewer") or raw.get("data", {}).get("user")
        if node:
            return node
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("No SNAPSHOT_PATH and no GITHUB_TOKEN/GH_TOKEN available.")
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": OWNER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mxcro-profile-engine/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]

def load_terminal_state():
    default = {
        "runs": 1,
        "last_user": "mxcro-exe",
        "last_cmd": "whoami",
        "last_time": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "output_lines": [
            "NAVEEN X MXCRO (mxcro-exe) — B.E. Cybersecurity · Salem, TN",
            "focus : ML-KEM-1024 · Kernel WAF (WFP/eBPF) · Offline AI · Flutter C++",
            "creds : 2 Internships · 9 Verified Certs · Project Expo Runner-Up",
            "web   : portfolio-smoky-phi-31.vercel.app  |  Open for Roles",
        ],
        "history": [
            "whoami  -> @mxcro-exe",
        ],
    }
    if os.path.exists(STATE_PATH):
        try:
            loaded = json.load(open(STATE_PATH, encoding="utf-8"))
            if isinstance(loaded, dict):
                default.update(loaded)
        except Exception:
            pass
    return default

def compute_metrics(user):
    repos = user["repositories"]["nodes"]
    pub_count = user["repositories"]["totalCount"]
    stars = sum(r.get("stargazerCount", 0) for r in repos)
    releases = sum((r.get("releases") or {}).get("totalCount", 0) for r in repos)
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    commits = cc.get("totalCommitContributions", 0)
    followers = (user.get("followers") or {}).get("totalCount", 0)

    created = dt.datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days_alive = max(1, (now - created).days)

    # Aggregate real language bytes across public repos
    lang_bytes = {}
    lang_colors = {}
    for r in repos:
        edges = (r.get("languages") or {}).get("edges") or []
        for e in edges:
            name = e["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + e["size"]
            if e["node"].get("color"):
                lang_colors[name] = e["node"]["color"]
    total_bytes = max(1, sum(lang_bytes.values()))
    top_langs = sorted(lang_bytes.items(), key=lambda x: -x[1])[:5]
    lang_stats = [
        (name, round(sz * 100 / total_bytes, 1), lang_colors.get(name, "#0A84FF"))
        for name, sz in top_langs
    ]

    # Recent pushed repos (excluding profile repo itself for flagship ship log)
    recent = sorted(
        [r for r in repos if r["name"] != OWNER],
        key=lambda x: x.get("pushedAt") or "",
        reverse=True,
    )[:6]

    # Group contribution days into bi-weekly/weekly candles (last 26 weeks -> 26 candles)
    all_weeks = cal.get("weeks", [])
    # Keep non-empty trailing window up to 26 weeks (always show at least 16 weeks)
    weeks = all_weeks[-26:] if len(all_weeks) >= 26 else all_weeks
    candles = []
    prev_close = 0
    for w in weeks:
        days = [d["contributionCount"] for d in w["contributionDays"]]
        if not days:
            continue
        w_sum = sum(days)
        w_max = max(days)
        w_min = min(days)
        open_v = prev_close
        close_v = w_sum
        high_v = max(open_v, close_v, w_max * 2 if w_sum > 0 else 0)
        low_v = min(open_v, close_v, w_min)
        # Keep realistic wick proportion
        if high_v == low_v:
            high_v = low_v + 0.4
        candles.append({
            "date": w["firstDay"],
            "open": open_v,
            "close": close_v,
            "high": high_v,
            "low": low_v,
            "vol": w_sum,
            "peak_day": w_max,
        })
        prev_close = close_v

    return {
        "login": user["login"],
        "name": user.get("name") or user["login"],
        "pub_count": pub_count,
        "stars": stars,
        "releases": releases,
        "total_contrib": total_contrib,
        "commits": commits,
        "followers": followers,
        "days_alive": days_alive,
        "lang_stats": lang_stats,
        "recent": recent,
        "candles": candles,
        "updated": now.strftime("%Y-%m-%d %H:%M UTC"),
    }

# ------------------------------------------------------------------------------
# 1. HERO SVG — MXCRO // Kernel & Security Telemetry OS
# ------------------------------------------------------------------------------
def render_hero(m, mode):
    t = THEMES[mode]
    # Language bar segments
    bar_x, bar_y, bar_w, bar_h = 466, 266, 650, 12
    segs = ""
    legend = ""
    cx = bar_x
    total_pct = sum(p for _, p, _ in m["lang_stats"]) or 1.0
    lx = bar_x
    for i, (name, pct, col) in enumerate(m["lang_stats"]):
        sw = max(8, (pct / total_pct) * bar_w)
        if i == len(m["lang_stats"]) - 1:
            sw = max(4, bar_x + bar_w - cx)
        segs += f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>'
        cx += sw
        legend += (
            f'<circle cx="{lx+5}" cy="298" r="4" fill="{col}"/>'
            f'<text x="{lx+14}" y="302" font-family="JetBrains Mono, Consolas, monospace" font-size="11" fill="{t["muted"]}">{esc(name)} {pct:.1f}%</text>'
        )
        lx += 130

    scan_opacity = "0.14" if mode == "dark" else "0.08"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 356" width="1160" height="356" role="img" aria-label="MXCRO Kernel Telemetry HUD">
  <defs>
    <pattern id="g_{mode}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0 L0 0 0 28" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
    <linearGradient id="rim_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="50%" stop-color="{t['accent2']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <clipPath id="hc_{mode}"><rect x="2" y="2" width="1156" height="352" rx="18"/></clipPath>
    <clipPath id="bc_{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>
  </defs>
  <g clip-path="url(#hc_{mode})">
    <rect x="2" y="2" width="1156" height="352" fill="{t['bg']}"/>
    <rect x="2" y="2" width="1156" height="352" fill="url(#g_{mode})"/>
    <!-- Subtle vertical scan beam -->
    <rect x="2" y="2" width="3" height="352" fill="{t['accent2']}" opacity="{scan_opacity}">
      <animate attributeName="x" values="2;1156;2" dur="11s" repeatCount="indefinite"/>
    </rect>
    <!-- Top Window Chrome -->
    <rect x="2" y="2" width="1156" height="38" fill="{t['card2']}"/>
    <line x1="2" y1="40" x2="1158" y2="40" stroke="{t['border']}" stroke-width="1"/>
    <circle cx="28" cy="21" r="5" fill="#FF5F56"/>
    <circle cx="46" cy="21" r="5" fill="#FFBD2E"/>
    <circle cx="64" cy="21" r="5" fill="#27C93F"/>
    <text x="90" y="25" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" font-weight="600" fill="{t['muted']}">mxcro@kernel-node01 — telemetry.py --live</text>
    <circle cx="1018" cy="21" r="4" fill="{t['accent2']}">
      <animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="1030" y="25" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" fill="{t['muted']}">LIVE SYNC · 12H</text>

    <!-- Left Architectural Geometric MXCRO Crest -->
    <g transform="translate(46,72)">
      <rect width="380" height="248" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
      <!-- Rotating precision reticle -->
      <g transform="translate(190,104)">
        <circle r="70" fill="none" stroke="{t['border']}" stroke-width="1"/>
        <circle r="58" fill="none" stroke="{t['accent']}" stroke-width="1.6" stroke-dasharray="18 10" opacity="0.85">
          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/>
        </circle>
        <circle r="44" fill="none" stroke="{t['accent2']}" stroke-width="1.4" stroke-dasharray="8 6" opacity="0.85">
          <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="16s" repeatCount="indefinite"/>
        </circle>
        <!-- Crisp M geometric monogram -->
        <path d="M-24,18 L-24,-18 L0,6 L24,-18 L24,18" fill="none" stroke="{t['text']}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
      <text x="190" y="198" text-anchor="middle" font-family="Segoe UI, Inter, system-ui, sans-serif" font-size="22.5" font-weight="900" letter-spacing="2.2" fill="{t['text']}">NAVEEN X MXCRO</text>
      <text x="190" y="220" text-anchor="middle" font-family="JetBrains Mono, Consolas, monospace" font-size="10" letter-spacing="1.4" fill="{t['accent']}">SALEM, TN · SYSTEMS · PQC · AI</text>
    </g>

    <!-- Right Neofetch Telemetry Panel -->
    <g transform="translate(466,74)" font-family="JetBrains Mono, Consolas, monospace">
      <text x="0" y="14" font-size="14" font-weight="800" fill="{t['accent']}">mxcro-exe</text>
      <text x="82" y="14" font-size="14" fill="{t['dim']}">@</text>
      <text x="96" y="14" font-size="14" font-weight="800" fill="{t['accent2']}">github.com</text>
      <line x1="0" y1="26" x2="650" y2="26" stroke="{t['border']}" stroke-width="1"/>

      <text x="0" y="50" font-size="12" fill="{t['muted']}">ROLE     :</text><text x="96" y="50" font-size="12" font-weight="700" fill="{t['text']}">Naveen R · B.E. Cybersecurity (CGPA 7.83) · PQC &amp; Local AI</text>
      <text x="0" y="72" font-size="12" fill="{t['muted']}">FOCUS    :</text><text x="96" y="72" font-size="12" fill="{t['text']}">ML-KEM-1024 · WFP/eBPF WAF · Ollama + ADB · Flutter C++</text>
      <text x="0" y="94" font-size="12" fill="{t['muted']}">TRACK    :</text><text x="96" y="94" font-size="12" fill="{t['text']}">2 Internships · 9 Certs · HACKNEXT'25 · Expo Runner-Up</text>
      <text x="0" y="116" font-size="12" fill="{t['muted']}">UPTIME   :</text><text x="96" y="116" font-size="12" font-weight="700" fill="{t['accent2']}">{m['days_alive']} days active</text><text x="234" y="116" font-size="11.5" fill="{t['dim']}">| updated {esc(m['updated'])}</text>

      <!-- Live Stat Tiles -->
      <g transform="translate(0,132)">
        <rect x="0" y="0" width="152" height="46" rx="9" fill="{t['card']}" stroke="{t['border']}"/>
        <text x="14" y="18" font-size="9.5" letter-spacing="1.2" fill="{t['muted']}">CONTRIBUTIONS</text>
        <text x="14" y="37" font-size="17" font-weight="800" fill="{t['text']}">{m['total_contrib']}</text>

        <rect x="166" y="0" width="152" height="46" rx="9" fill="{t['card']}" stroke="{t['border']}"/>
        <text x="180" y="18" font-size="9.5" letter-spacing="1.2" fill="{t['muted']}">COMMITS (YR)</text>
        <text x="180" y="37" font-size="17" font-weight="800" fill="{t['accent']}">{m['commits']}</text>

        <rect x="332" y="0" width="152" height="46" rx="9" fill="{t['card']}" stroke="{t['border']}"/>
        <text x="346" y="18" font-size="9.5" letter-spacing="1.2" fill="{t['muted']}">PUBLIC REPOS</text>
        <text x="346" y="37" font-size="17" font-weight="800" fill="{t['text']}">{m['pub_count']}</text>

        <rect x="498" y="0" width="152" height="46" rx="9" fill="{t['card']}" stroke="{t['border']}"/>
        <text x="512" y="18" font-size="9.5" letter-spacing="1.2" fill="{t['muted']}">RELEASES LIVE</text>
        <text x="512" y="37" font-size="17" font-weight="800" fill="{t['gold']}">{m['releases']}</text>
      </g>
    </g>

    <!-- Computed Language Bar -->
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t['card2']}"/>
    <g clip-path="url(#bc_{mode})">{segs}</g>
    {legend}
    <text x="1116" y="330" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="10" fill="{t['dim']}">custom python graphql svg engine · zero third-party stat apis</text>
  </g>
  <rect x="2" y="2" width="1156" height="352" rx="18" fill="none" stroke="url(#rim_{mode})" stroke-width="1.6" stroke-opacity="0.72"/>
</svg>'''

# ------------------------------------------------------------------------------
# 2. CANDLES SVG — Real 26-Week Contribution OHLC Candlestick Chart
# ------------------------------------------------------------------------------
def render_candles(m, mode):
    t = THEMES[mode]
    candles = m["candles"]
    if not candles:
        candles = [{"date": "2026-05", "open": 0, "close": 1, "high": 2, "low": 0, "vol": 1, "peak_day": 1}]
    max_h = max(max(c["high"] for c in candles), 4)
    chart_x, chart_y, chart_w, chart_h = 68, 66, 1044, 152
    n = len(candles)
    step = chart_w / max(n, 1)
    bw = max(8, min(22, step * 0.56))

    def y_of(v):
        return chart_y + chart_h - (v / max_h) * chart_h

    grid_lines = ""
    for i in range(5):
        gy = chart_y + (chart_h / 4) * i
        gv = int(round(max_h * (1 - i / 4)))
        grid_lines += f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x+chart_w}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-dasharray="4 4"/>'
        grid_lines += f'<text x="{chart_x-10}" y="{gy+4:.1f}" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="{t["dim"]}">{gv}</text>'

    c_svg = ""
    ma_pts = []
    peak_c = max(candles, key=lambda x: x["vol"])
    closes = []
    for i, c in enumerate(candles):
        cx = chart_x + i * step + step / 2
        closes.append(c["close"])
        ma = sum(closes[max(0, i-3):i+1]) / len(closes[max(0, i-3):i+1])
        ma_pts.append(f"{cx:.1f},{y_of(ma):.1f}")
        bull = c["close"] >= c["open"]
        col = t["accent2"] if bull else t["red"]
        yh, yl = y_of(c["high"]), y_of(c["low"])
        yo, yc = y_of(c["open"]), y_of(c["close"])
        top = min(yo, yc)
        bh = max(3, abs(yc - yo))
        c_svg += f'<line x1="{cx:.1f}" y1="{yh:.1f}" x2="{cx:.1f}" y2="{yl:.1f}" stroke="{col}" stroke-width="1.8" opacity="0.88"/>'
        pulse = f'<animate attributeName="opacity" values="0.72;1;0.72" dur="1.8s" repeatCount="indefinite"/>' if i == n - 1 else ""
        c_svg += f'<rect x="{cx-bw/2:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{col}" opacity="0.92">{pulse}</rect>'
        # Volume bar at bottom
        vh = (c["vol"] / max(peak_c["vol"], 1)) * 26
        c_svg += f'<rect x="{cx-bw/2:.1f}" y="{252-vh:.1f}" width="{bw:.1f}" height="{max(1,vh):.1f}" rx="1" fill="{col}" opacity="0.28"/>'
        if i in (0, n // 2, n - 1):
            c_svg += f'<text x="{cx:.1f}" y="270" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="{t["dim"]}">{esc(c["date"][5:])}</text>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 288" width="1160" height="288" role="img" aria-label="MXCRO Commit OHLC Candlestick Chart">
  <rect x="2" y="2" width="1156" height="284" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>
  <text x="28" y="34" font-family="JetBrains Mono, Consolas, monospace" font-size="12" font-weight="800" letter-spacing="1.4" fill="{t['gold']}">MXCRO / COMMITS</text>
  <text x="176" y="34" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" fill="{t['muted']}">1W OHLC MOMENTUM · {m['total_contrib']} TOTAL · PEAK WEEK: {peak_c['vol']} ({esc(peak_c['date'])})</text>
  <text x="1132" y="34" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="11" fill="{t['accent2']}">● SMA-4 ACTIVE</text>
  {grid_lines}
  {c_svg}
  <polyline points="{' '.join(ma_pts)}" fill="none" stroke="{t['gold']}" stroke-width="2" stroke-linejoin="round" opacity="0.88"/>
</svg>'''

# ------------------------------------------------------------------------------
# 3. TERMINAL SVG — Interactive Issue-Driven Terminal Screen
# ------------------------------------------------------------------------------
def render_terminal(state, mode):
    t = THEMES[mode]
    out_lines = (state.get("output_lines") or [])[:5]
    out_svg = ""
    for i, line in enumerate(out_lines):
        out_svg += f'<text x="34" y="{126 + i*22}" font-family="JetBrains Mono, Consolas, monospace" font-size="12.5" fill="{t["text"]}">{esc(line[:92])}</text>'
    hist = "  ·  ".join(state.get("history", [])[-3:])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 278" width="1160" height="278" role="img" aria-label="MXCRO Interactive Terminal">
  <rect x="2" y="2" width="1156" height="274" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>
  <rect x="2" y="2" width="1156" height="36" rx="16" fill="{t['card2']}"/>
  <rect x="2" y="22" width="1156" height="16" fill="{t['card2']}"/>
  <line x1="2" y1="38" x2="1158" y2="38" stroke="{t['border']}"/>
  <circle cx="26" cy="20" r="4.5" fill="#FF5F56"/><circle cx="42" cy="20" r="4.5" fill="#FFBD2E"/><circle cx="58" cy="20" r="4.5" fill="#27C93F"/>
  <text x="84" y="24" font-family="JetBrains Mono, Consolas, monospace" font-size="11" font-weight="600" fill="{t['muted']}">interactive-shell — powered by GitHub Actions (runs: {int(state.get('runs', 1))})</text>
  <text x="1132" y="24" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" fill="{t['accent']}">last visitor: @{esc(state.get('last_user', 'mxcro-exe'))}</text>

  <text x="34" y="76" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="700" fill="{t['accent2']}">visitor@mxcro-node</text>
  <text x="178" y="76" font-family="JetBrains Mono, Consolas, monospace" font-size="13" fill="{t['muted']}">:~$</text>
  <text x="210" y="76" font-family="JetBrains Mono, Consolas, monospace" font-size="13" font-weight="700" fill="{t['text']}">{esc(state.get('last_cmd', 'whoami'))}</text>
  <rect x="216" y="84" width="10" height="3" fill="{t['cursor']}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
  <line x1="34" y1="98" x2="1126" y2="98" stroke="{t['border']}" stroke-dasharray="4 4"/>
  {out_svg}
  <line x1="34" y1="234" x2="1126" y2="234" stroke="{t['border']}"/>
  <text x="34" y="256" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" fill="{t['dim']}">RECENT: {esc(hist[:112])}</text>
  <text x="1126" y="256" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" fill="{t['muted']}">{esc(state.get('last_time', ''))}</text>
</svg>'''

# ------------------------------------------------------------------------------
# 4. ACTIVITY SVG — Live Auto-Updated Ship Log (zero commit spam on main!)
# ------------------------------------------------------------------------------
def render_activity(m, mode):
    t = THEMES[mode]
    rows = ""
    for i, r in enumerate(m["recent"][:6]):
        y = 76 + i * 31
        name = r["name"]
        rels = (r.get("releases") or {}).get("totalCount", 0)
        pushed = (r.get("pushedAt") or "")[:10]
        langs = (r.get("languages") or {}).get("edges") or []
        lang_name = langs[0]["node"]["name"] if langs else "Code"
        lang_col = langs[0]["node"].get("color") or t["accent"]
        tag = f"v1.0 ({rels} rel)" if rels else "active"
        rows += f'<circle cx="38" cy="{y-4}" r="4" fill="{lang_col}"/>'
        rows += f'<text x="54" y="{y}" font-family="JetBrains Mono, Consolas, monospace" font-size="12.5" font-weight="700" fill="{t["text"]}">{esc(name)}</text>'
        rows += f'<text x="480" y="{y}" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" fill="{t["muted"]}">{esc(lang_name)}</text>'
        rows += f'<text x="690" y="{y}" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" fill="{t["accent2"] if rels else t["accent"]}">{esc(tag)}</text>'
        rows += f'<text x="1124" y="{y}" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" fill="{t["dim"]}">pushed {esc(pushed)}</text>'
        if i < 5:
            rows += f'<line x1="34" y1="{y+10}" x2="1126" y2="{y+10}" stroke="{t["grid"]}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 264" width="1160" height="264" role="img" aria-label="MXCRO Live Ship Log">
  <rect x="2" y="2" width="1156" height="260" rx="16" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.4"/>
  <text x="34" y="36" font-family="JetBrains Mono, Consolas, monospace" font-size="12" font-weight="800" letter-spacing="1.6" fill="{t['accent']}">LIVE SHIP LOG</text>
  <text x="158" y="36" font-family="JetBrains Mono, Consolas, monospace" font-size="11" fill="{t['muted']}">auto-synced from public repositories via GitHub Actions orphan branch</text>
  <line x1="2" y1="48" x2="1158" y2="48" stroke="{t['border']}"/>
  {rows}
</svg>'''

# ------------------------------------------------------------------------------
# 5. FOOTER SVG — Minimalist Architectural Horizon
# ------------------------------------------------------------------------------
def render_footer(mode):
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 54" width="1160" height="54" role="img" aria-label="MXCRO Footer">
  <rect x="2" y="2" width="1156" height="50" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="32" cy="27" r="4" fill="{t['accent2']}"><animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/></circle>
  <text x="580" y="31" text-anchor="middle" font-family="JetBrains Mono, Consolas, monospace" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{t['muted']}">NAVEEN X MXCRO  ·  SYSTEMS  ·  POST-QUANTUM CRYPTO  ·  LOCAL-FIRST AI</text>
  <text x="1128" y="31" text-anchor="end" font-family="JetBrains Mono, Consolas, monospace" font-size="10.5" fill="{t['dim']}">© 2026–2027 mxcro</text>
</svg>'''

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    user = fetch_profile_data()
    metrics = compute_metrics(user)
    term_state = load_terminal_state()

    outputs = {}
    for mode in ("dark", "light"):
        outputs[f"hero-{mode}.svg"] = render_hero(metrics, mode)
        outputs[f"candles-{mode}.svg"] = render_candles(metrics, mode)
        outputs[f"terminal-{mode}.svg"] = render_terminal(term_state, mode)
        outputs[f"activity-{mode}.svg"] = render_activity(metrics, mode)
        outputs[f"footer-{mode}.svg"] = render_footer(mode)

    for fname, svg in outputs.items():
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        ET.parse(path)  # Strict XML check

    print(f"Generated & XML-validated {len(outputs)} live SVGs into {OUT_DIR}/")

if __name__ == "__main__":
    main()
