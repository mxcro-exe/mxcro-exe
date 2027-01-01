"""Seamless monochrome ASCII-portrait + dotted-leader GitHub telemetry SVG engine.
Pure Python 3 stdlib (zero pip dependencies required in GitHub Actions).
Renders seamlessly into GitHub Dark (#0d1117) and GitHub Light (#ffffff) canvases:
  - hero-{dark,light}.svg      (Real ASCII avatar + dotted-leader spec sheet)
  - candles-{dark,light}.svg   (Hairline 26-week OHLC commit momentum)
  - terminal-{dark,light}.svg  (Borderless interactive Issue-driven shell)
"""
import datetime as dt
import html
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

OWNER = os.environ.get("GH_PROFILE_OWNER", "mxcro-exe")
OUT_DIR = os.environ.get("OUT_DIR", "output_assets")
STATE_PATH = os.environ.get("TERMINAL_STATE_PATH", "data/terminal_state.json")
SNAPSHOT_PATH = os.environ.get("PROFILE_SNAPSHOT_PATH", "")

# Exact GitHub canvas palettes so SVGs blend seamlessly (zero floating neon boxes!)
THEMES = {
    "dark": dict(
        bg="#0d1117",
        fg="#c9d1d9",
        strong="#f0f6fc",
        muted="#8b949e",
        dot="#30363d",
        rule="#21262d",
        key="#d29922",      # calm warm amber (single subtle accent)
        green="#3fb950",
        red="#f85149",
        blue="#58a6ff",
        ascii_main="#c9d1d9",
        ascii_dim="#484f58",
        ascii_red="#e5534b",
    ),
    "light": dict(
        bg="#ffffff",
        fg="#1f2328",
        strong="#0e1116",
        muted="#57606a",
        dot="#d0d7de",
        rule="#d8dee4",
        key="#9a6700",
        green="#1a7f37",
        red="#cf222e",
        blue="#0969da",
        ascii_main="#24292f",
        ascii_dim="#8c959f",
        ascii_red="#cf222e",
    ),
}

# Precomputed circular ASCII silhouette of Naveen's real hooded-cyber-warrior avatar
# (pure text — zero Pillow dependency required inside GitHub Actions!)
AVATAR_RLE = [[["                        ..'''''.", 0], [":+", 3], ["                        ", 0]], [["                           . ...'", 0], ["++", 3], ["'.", 0], [":'", 3], [".                  ", 0]], [["              '''", 0], [":::::':''''", 3], [".'.. .'.. '", 0], ["::;:+", 3], ["              ", 0]], [["           .  ..", 0], [";++++++;;+***+::", 3], ["'......'", 0], [";::;;:;", 3], ["           ", 0]], [["          ..  .", 0], ["'", 3], ["#", 2], ["+'';+;::;++;*++", 3], ["+", 1], ["..''.'..     .'", 0], ["+", 3], ["         ", 0]], [["       :....  .", 0], [".*+.:", 3], ["#", 2], ["+", 3], ["*", 2], ["++++*+;", 3], ["*", 2], ["+", 3], ["+", 1], ["':", 3], ["::", 1], ["''.        '", 0], ["+;", 3], ["       ", 0]], [["      ", 0], ["';;;;;;;;;*+':", 3], ["#*#", 2], ["+", 3], ["+*", 2], ["+", 3], ["**", 2], [";+**';", 3], [":", 1], ["':", 0], [";", 1], ["         '", 0], ["*", 3], ["**", 2], ["      ", 0]], [["    ", 0], [":*:+;;;;;;;;*;';", 3], ["#*%#", 2], ["+", 3], ["*#*", 2], ["+;;*", 3], ["*", 2], [":;;;", 3], [";", 1], [": .       .", 0], ["*", 1], ["***", 2], ["+", 3], ["    ", 0]], [["   ", 0], ["';*;;:::::;;;*;';", 3], ["*", 2], ["+", 3], ["##****", 2], ["+;", 3], ["*", 2], ["+++", 3], ["+*", 2], ["+", 3], ["*+", 1], ["          .'", 0], ["':;+", 3], ["   ", 0]], [["  ", 0], ["#", 2], [":;", 3], ["*", 2], ["*;", 3], ["...", 0], ["'", 3], ["'", 0], ["'''*;:;", 3], ["#", 2], ["::;", 3], ["*+", 2], [";+", 3], ["*", 2], [";", 3], ["*", 2], ["++++++", 3], ["*", 1], ["'            ", 0], [":", 1], [". :", 0], [";", 3], ["  ", 0]], [["  ", 0], [";", 3], ["*", 2], ["+", 3], ["**", 2], [";''':::::", 3], ["*", 2], [";:;", 3], ["*", 2], ["++;++;", 3], ["+*", 2], [";", 3], ["*", 2], ["+", 3], ["*", 2], [";;;;", 3], [":", 0], ["+", 3], ["'..         . '", 0], [";;", 3], ["  ", 0]], [[" ", 0], ["::;", 3], ["*+*", 2], ["*::::::::", 3], ["***", 2], ["**", 3], ["************++", 2], ["*;", 3], [".:.'.           .::", 0], ["+", 3], [" ", 0]], [[" ", 0], [";", 3], ["**", 2], ["+", 3], ["+", 2], ["++;;;;;;;;;+", 3], ["+++", 2], ["+", 3], ["+++++++***", 2], ["**", 3], ["*;", 1], ["'                 ..' ", 0]], [[" ", 0], [":;;;;;;;;;", 1], [":;;;;;;;;;;:;;;;;;;", 3], ["+", 1], [":'''.  .                   ", 0]], [[" ", 0], ["**#*#*#**#*:*", 1], [".", 0], [";******++++*+::", 1], ["                            ", 0]], [[" ", 0], ["+++;+;;:", 1], ["'", 0], [";#", 1], ["'", 0], ["#", 1], [":", 0], [";**#**+++++**", 1], [";", 3], ["                             ", 0]], [[" ", 0], ["++;;;;:", 1], [":''", 0], ["#", 1], ["'", 0], ["+", 3], ["::#*#+++;;;;:;", 1], [";", 3], [".     .                      ", 0]], [[" ", 0], ["+++:;;", 1], [":''.", 0], ["#;", 1], [":", 0], [";", 3], ["'", 0], ["*+#+;+;;;;;", 1], [":       ...                    ", 0]], [["  ", 0], [";;", 1], ["'':", 0], [";", 1], [":..", 0], ["+*", 1], [":", 0], ["+", 3], ["'", 0], ["*+#+++++;;;", 1], ["                               ", 0]], [["  ", 0], ["*#", 1], ["#", 2], ["#*#**+*#", 1], ["'", 0], ["+", 3], [".", 0], ["++#*;+++;", 1], [";", 3], [".             .             ..  ", 0]], [["   ", 0], ["######**##", 1], ["'", 0], [":", 1], [".", 0], ["+###+**;", 1], [";", 3], ["''            ", 0], ["+:", 1], ["                 ", 0]], [["    ", 0], ["+++++++;+", 1], [":", 0], [":", 1], ["'.:''''::", 0], [":", 3], ["             '", 0], ["+", 3], ["                  ", 0]], [["      ", 0], [":::::::;;;:;++;", 3], ["'", 0], [":", 1], ["..             ", 0], ["+", 3], ["'                  ", 0]], [["       ", 0], [":;;;;;;:", 3], [":", 0], [";", 3], [":", 1], [";+;", 3], [".", 0], [":", 1], ["        ::'.  :'                   ", 0]], [["         ", 0], ["+;+;;:", 1], [".", 0], [":", 3], ["'''.          ", 0], [":", 1], [".'. .:                    ", 0]], [["           '.''....           ''.'. :.                    ", 0]], [["                                .", 0], [":", 1], ["'.", 0], [":", 1], ["                     ", 0]], [["                               ' '.''                     ", 0]], [["                              .'..                        ", 0]]]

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
            "User-Agent": "mxcro-profile-engine/2.0",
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
            "focus : PQC (ML-KEM-1024) · Kernel WAF (WFP/eBPF) · Offline AI · Native Win/Android",
            "creds : Paavai Eng. College (7.83) · 2 Internships · 9 Certs · Project Expo Runner-Up",
        ],
        "history": ["whoami -> @mxcro-exe"],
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
    pub_releases = sum((r.get("releases") or {}).get("totalCount", 0) for r in repos)
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    total_contrib = cal["totalContributions"]
    commits = cc.get("totalCommitContributions", 0)
    created = dt.datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days_alive = max(1, (now - created).days)

    lang_bytes = {}
    lang_colors = {}
    for r in repos:
        for e in (r.get("languages") or {}).get("edges") or []:
            nm = e["node"]["name"]
            lang_bytes[nm] = lang_bytes.get(nm, 0) + e["size"]
            if e["node"].get("color"):
                lang_colors[nm] = e["node"]["color"]
    tot_b = max(1, sum(lang_bytes.values()))
    lang_stats = [
        (nm, round(sz * 100 / tot_b, 1), lang_colors.get(nm, "#8b949e"))
        for nm, sz in sorted(lang_bytes.items(), key=lambda x: -x[1])[:5]
    ]

    all_weeks = cal.get("weeks", [])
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
        o, c = prev_close, w_sum
        hi = max(o, c, w_max * 2 if w_sum > 0 else 0)
        lo = min(o, c, w_min)
        if hi == lo:
            hi = lo + 0.4
        candles.append({"date": w["firstDay"], "open": o, "close": c, "high": hi, "low": lo, "vol": w_sum})
        prev_close = w_sum

    return {
        "pub_count": pub_count,
        "pub_releases": pub_releases,
        "total_contrib": total_contrib,
        "commits": commits,
        "days_alive": days_alive,
        "lang_stats": lang_stats,
        "candles": candles,
        "updated": now.strftime("%Y-%m-%d"),
    }

def dotted_row(label, value, width_chars=60):
    pad = max(2, width_chars - len(label) - len(value) - 2)
    dots = " " + ("." * pad) + " "
    return label, dots, value

def render_hero(m, mode):
    t = THEMES[mode]
    # Left ASCII portrait of Naveen's real crimson coding avatar (4-tone RLE, seamless canvas)
    tone_colors = {0: t["ascii_dim"], 1: t["ascii_main"], 2: t["strong"], 3: t["ascii_red"]}
    ascii_svg = ""
    for i, spans in enumerate(AVATAR_RLE):
        y = 28 + i * 13.1
        tspans = "".join(f'<tspan fill="{tone_colors[tn]}">{esc(txt)}</tspan>' for txt, tn in spans)
        ascii_svg += (
            f'<text x="16" y="{y:.1f}" xml:space="preserve" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
            f'font-size="10.8" font-weight="600">{tspans}</text>'
        )

    # Right dotted-leader spec rows (aligned to exact 62-char grid!)
    W = 62
    sections = [
        ("HEADER", "naveen@mxcro-exe"),
        ("ROW", ("Identity", "Naveen R (NAVEEN X MXCRO)", t["strong"])),
        ("ROW", ("Degree", "B.E. Cybersecurity · Paavai (7.83)", t["fg"])),
        ("ROW", ("Location", "Salem, Tamil Nadu, India", t["fg"])),
        ("ROW", ("Focus", "PQC · Kernel WAF · Local AI · Native", t["fg"])),
        ("ROW", ("Languages", "Python · Dart · TS · C++ · PS1 · TA", t["fg"])),
        ("ROW", ("Track", "Eduphoenix · NUX · 9 Certs · Expo 2nd", t["fg"])),
        ("BLANK", ""),
        ("SEC", "Contact"),
        ("ROW", ("Portfolio", "portfolio-smoky-phi-31.vercel.app", t["blue"])),
        ("ROW", ("Email", "naveencys@gmail.com", t["fg"])),
        ("ROW", ("Social", "@mxcro_tel (TG) · mxcro__ (Discord)", t["fg"])),
        ("BLANK", ""),
        ("SEC", "GitHub Telemetry"),
        ("ROW", ("Repos", f"{m['pub_count']} Public (10 Private)", t["fg"])),
        ("ROW", ("Activity", f"{m['total_contrib']} contrib · {m['commits']} commits (yr)", t["fg"])),
        ("ROW", ("Releases", f"{m['pub_releases']} public (+2 private) · v1.0", t["fg"])),
        ("ROW", ("Uptime", f"{m['days_alive']} days · synced {m['updated']}", t["green"])),
    ]

    rx = 424
    y = 32
    right_svg = ""
    for kind, payload in sections:
        if kind == "HEADER":
            rule = "─" * (W - len(payload) - 1)
            right_svg += (
                f'<text x="{rx}" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" font-weight="700" fill="{t["strong"]}">{esc(payload)}</text>'
                f'<text x="{rx + len(payload)*7.8 + 8:.1f}" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" fill="{t["rule"]}">{rule[:38]}</text>'
            )
            y += 22
        elif kind == "SEC":
            right_svg += (
                f'<text x="{rx}" y="{y}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12.5" font-weight="700" fill="{t["key"]}">— {esc(payload)}</text>'
                f'<line x1="{rx + (len(payload)+3)*7.8:.1f}" y1="{y-4}" x2="964" y2="{y-4}" stroke="{t["rule"]}" stroke-width="1"/>'
            )
            y += 21
        elif kind == "BLANK":
            y += 10
        elif kind == "ROW":
            lbl, val, vcol = payload
            lb, dots, va = dotted_row(lbl, val, W)
            right_svg += (
                f'<text x="{rx}" y="{y}" xml:space="preserve" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12.6">'
                f'<tspan fill="{t["key"]}" font-weight="600">{esc(lb)}</tspan>'
                f'<tspan fill="{t["dot"]}">{esc(dots)}</tspan>'
                f'<tspan fill="{vcol}">{esc(va)}</tspan>'
                f'</text>'
            )
            y += 19.5

    # Razor-sharp 4px hairline language bar spanning right column
    bar_x, bar_y, bar_w, bar_h = rx, 376, 544, 4
    tot_p = sum(p for _, p, _ in m["lang_stats"]) or 1.0
    segs = ""
    cx = bar_x
    legend = []
    for i, (nm, pct, col) in enumerate(m["lang_stats"]):
        sw = max(6, (pct / tot_p) * bar_w)
        if i == len(m["lang_stats"]) - 1:
            sw = max(4, bar_x + bar_w - cx)
        segs += f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>'
        cx += sw
        legend.append(f"{nm} {pct:.1f}%")
    leg_txt = "  ·  ".join(legend)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 416" width="990" height="416" role="img" aria-label="NAVEEN X MXCRO — GitHub Profile">
  <rect width="990" height="416" fill="{t['bg']}"/>
  <!-- Crisp ASCII Portrait (zero box border, seamless canvas) -->
  {ascii_svg}
  <!-- Quiet hairline divider -->
  <line x1="402" y1="22" x2="398" y2="396" stroke="{t['rule']}" stroke-width="1"/>
  <!-- Right Dotted-Leader Telemetry -->
  {right_svg}
  <!-- Hairline Language Proportion Bar -->
  {segs}
  <text x="{bar_x}" y="396" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10.8" fill="{t['muted']}">{esc(leg_txt)}</text>
</svg>'''

def render_candles(m, mode):
    t = THEMES[mode]
    candles = m["candles"] or [{"date": "2026-05-05", "open": 0, "close": 1, "high": 1, "low": 0, "vol": 1}]
    max_h = max(max(c["high"] for c in candles), 4)
    cx0, cy0, cw, ch = 46, 40, 916, 134
    n = len(candles)
    step = cw / max(n, 1)
    bw = max(6, min(16, step * 0.5))

    def y_of(v):
        return cy0 + ch - (v / max_h) * ch

    peak = max(candles, key=lambda x: x["vol"])
    grid = ""
    for i in (0, 2, 4):
        gy = cy0 + (ch / 4) * i
        gv = int(round(max_h * (1 - i / 4)))
        grid += f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0+cw}" y2="{gy:.1f}" stroke="{t["rule"]}" stroke-dasharray="2 4"/>'
        grid += f'<text x="{cx0-8}" y="{gy+3:.1f}" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="9.5" fill="{t["muted"]}">{gv}</text>'

    bars = ""
    ma_pts = []
    closes = []
    for i, c in enumerate(candles):
        x = cx0 + i * step + step / 2
        closes.append(c["close"])
        ma = sum(closes[max(0, i-3):i+1]) / len(closes[max(0, i-3):i+1])
        ma_pts.append(f"{x:.1f},{y_of(ma):.1f}")
        col = t["green"] if c["close"] >= c["open"] else t["red"]
        yh, yl, yo, yc = y_of(c["high"]), y_of(c["low"]), y_of(c["open"]), y_of(c["close"])
        bars += f'<line x1="{x:.1f}" y1="{yh:.1f}" x2="{x:.1f}" y2="{yl:.1f}" stroke="{col}" stroke-width="1.3"/>'
        bars += f'<rect x="{x-bw/2:.1f}" y="{min(yo,yc):.1f}" width="{bw:.1f}" height="{max(2, abs(yc-yo)):.1f}" fill="{col}" opacity="0.9"/>'
        if i in (0, n // 2, n - 1):
            bars += f'<text x="{x:.1f}" y="196" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" fill="{t["muted"]}">{esc(c["date"][5:])}</text>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 210" width="990" height="210" role="img" aria-label="26-Week Commit OHLC Momentum">
  <rect width="990" height="210" fill="{t['bg']}"/>
  <line x1="16" y1="1" x2="974" y2="1" stroke="{t['rule']}" stroke-width="1"/>
  <text x="16" y="22" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="700" fill="{t['key']}">COMMIT OHLC · 1W</text>
  <text x="148" y="22" font-family="ui-monospace, Menlo, monospace" font-size="10.8" fill="{t['muted']}">{m['total_contrib']} total · peak {peak['vol']} ({esc(peak['date'])})</text>
  <text x="974" y="22" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="10.5" fill="{t['muted']}">sma-4</text>
  <line x1="922" y1="18" x2="936" y2="18" stroke="{t['key']}" stroke-width="1.6"/>
  {grid}
  {bars}
  <polyline points="{' '.join(ma_pts)}" fill="none" stroke="{t['key']}" stroke-width="1.5" opacity="0.88"/>
</svg>'''

def render_terminal(state, mode):
    t = THEMES[mode]
    out_svg = ""
    for i, line in enumerate((state.get("output_lines") or [])[:4]):
        out_svg += f'<text x="18" y="{78 + i*20}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12.2" fill="{t["fg"]}">{esc(line[:98])}</text>'
    hist = "  ·  ".join(state.get("history", [])[-3:])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 184" width="990" height="184" role="img" aria-label="Interactive Profile Shell">
  <rect width="990" height="184" fill="{t['bg']}"/>
  <line x1="16" y1="1" x2="974" y2="1" stroke="{t['rule']}" stroke-width="1"/>
  <text x="18" y="24" font-family="ui-monospace, Menlo, monospace" font-size="10.5" fill="{t['muted']}">remote shell · run #{int(state.get('runs', 1))} · last: @{esc(state.get('last_user', 'mxcro-exe'))}</text>
  <text x="974" y="24" text-anchor="end" font-family="ui-monospace, Menlo, monospace" font-size="10.5" fill="{t['muted']}">{esc(state.get('last_time', ''))}</text>
  <text x="18" y="52" font-family="ui-monospace, Menlo, monospace" font-size="12.8" font-weight="700" fill="{t['green']}">guest@mxcro-exe</text>
  <text x="136" y="52" font-family="ui-monospace, Menlo, monospace" font-size="12.8" fill="{t['muted']}">:~$</text>
  <text x="166" y="52" font-family="ui-monospace, Menlo, monospace" font-size="12.8" font-weight="700" fill="{t['strong']}">{esc(state.get('last_cmd', 'whoami'))}</text>
  <rect x="{174 + len(state.get('last_cmd','whoami'))*7.8:.1f}" y="40" width="7" height="14" fill="{t['green']}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>
  {out_svg}
  <line x1="16" y1="154" x2="974" y2="154" stroke="{t['rule']}" stroke-width="1"/>
  <text x="18" y="172" font-family="ui-monospace, Menlo, monospace" font-size="10.2" fill="{t['muted']}">recent: {esc(hist[:112])}</text>
</svg>'''

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    user = fetch_profile_data()
    metrics = compute_metrics(user)
    state = load_terminal_state()
    outs = {}
    for mode in ("dark", "light"):
        outs[f"hero-{mode}.svg"] = render_hero(metrics, mode)
        outs[f"candles-{mode}.svg"] = render_candles(metrics, mode)
        outs[f"terminal-{mode}.svg"] = render_terminal(state, mode)
    for fn, svg in outs.items():
        p = os.path.join(OUT_DIR, fn)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(svg)
        ET.parse(p)
    print(f"Generated & XML-validated {len(outs)} seamless SVGs into {OUT_DIR}/")

if __name__ == "__main__":
    main()
