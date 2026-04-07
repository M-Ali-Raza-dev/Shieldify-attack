# =============================================================================
# attacker/dashboard.py — Live Credential Dashboard (Attacker's Browser Only)
# =============================================================================
#
# FOR EDUCATIONAL / FYP DEMO PURPOSES ONLY.
#
# Runs on port 9000 on the attacker's machine.
# Open http://127.0.0.1:9000/ in the attacker's browser.
# Auto-refreshes every 3 seconds to show newly stolen credentials live.
#
# Run:
#   python dashboard.py
#
# Dependencies: flask
# =============================================================================

from pathlib import Path
from flask import Flask

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent
LOGS_DIR    = BASE_DIR.parent / "logs"
CREDS_LOG   = LOGS_DIR / "stolen_creds.txt"
ATTACK_FLAG = LOGS_DIR / "attack_active.flag"

app = Flask(__name__)


def parse_creds_log() -> list[dict]:
    """Parse stolen_creds.txt and return list of {roll, password, time} dicts."""
    entries = []
    if not CREDS_LOG.exists():
        return entries

    try:
        lines = CREDS_LOG.read_text(encoding="utf-8").splitlines()
    except OSError:
        return entries

    for line in lines:
        if "[STOLEN]" not in line:
            continue
        try:
            # Format: [STOLEN] Roll: X | Pass: Y | Time: Z
            after_tag  = line.split("[STOLEN]", 1)[1]
            roll_part  = after_tag.split("Roll:", 1)[1].split("|")[0].strip()
            pass_part  = after_tag.split("Pass:", 1)[1].split("|")[0].strip()
            time_part  = after_tag.split("Time:", 1)[1].strip()
            entries.append({"roll": roll_part, "password": pass_part, "time": time_part})
        except (IndexError, ValueError):
            # Skip malformed lines
            continue

    return list(reversed(entries))  # newest first


@app.route("/")
def dashboard():
    entries     = parse_creds_log()
    count       = len(entries)
    attack_on   = ATTACK_FLAG.exists()
    proxy_class = "status-active" if attack_on  else "status-waiting"
    proxy_text  = "ATTACK ON — stealing credentials" if attack_on else "ATTACK OFF — forwarding only"

    # ── Build table rows ──────────────────────────────────────────────────────
    if entries:
        row_html = ""
        for i, e in enumerate(entries):
            row_class = "row-new" if i == 0 else ""
            row_html += f"""
            <tr class="{row_class}">
              <td class="td-index">{count - i}</td>
              <td class="td-roll">{e['roll']}</td>
              <td class="td-pass">{e['password']}</td>
              <td class="td-time">{e['time']}</td>
            </tr>"""
    else:
        row_html = """
        <tr>
          <td colspan="4" class="td-empty">
            No credentials captured yet. Waiting for victims...
          </td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="refresh" content="3" />
  <title>Shieldify — MITM Dashboard</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');

    *, *::before, *::after {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    :root {{
      --bg:        #0a0a0f;
      --surface:   #0f1117;
      --border:    #1a1f2e;
      --red:       #ff2b2b;
      --red-dim:   #8b0000;
      --red-glow:  rgba(255, 43, 43, 0.15);
      --green:     #00ff41;
      --green-dim: #003b0f;
      --amber:     #ffa500;
      --text:      #c8c8d0;
      --text-dim:  #5a5a70;
      --mono:      'Share Tech Mono', monospace;
      --sans:      'Rajdhani', 'Segoe UI', sans-serif;
    }}

    html, body {{
      height: 100%;
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
    }}

    /* ── Scanline overlay ── */
    body::before {{
      content: '';
      position: fixed;
      inset: 0;
      background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(0,0,0,0.08) 2px,
        rgba(0,0,0,0.08) 4px
      );
      pointer-events: none;
      z-index: 9999;
    }}

    /* ── Header ── */
    header {{
      background: var(--surface);
      border-bottom: 2px solid var(--red);
      padding: 18px 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      box-shadow: 0 4px 30px var(--red-glow);
    }}

    .header-left {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}

    .skull {{
      font-size: 2rem;
      line-height: 1;
      filter: drop-shadow(0 0 8px var(--red));
    }}

    .header-title h1 {{
      font-size: 1.5rem;
      font-weight: 700;
      color: var(--red);
      text-shadow: 0 0 12px var(--red);
      letter-spacing: 2px;
      text-transform: uppercase;
    }}

    .header-title p {{
      font-size: 0.78rem;
      color: var(--text-dim);
      font-family: var(--mono);
      margin-top: 2px;
      letter-spacing: 1px;
    }}

    .header-right {{
      text-align: right;
    }}

    .status-badge {{
      display: inline-block;
      padding: 5px 14px;
      border-radius: 4px;
      font-family: var(--mono);
      font-size: 0.82rem;
      font-weight: 600;
      letter-spacing: 1px;
      border: 1px solid;
    }}

    .status-active {{
      background: var(--red-glow);
      border-color: var(--red);
      color: var(--red);
      text-shadow: 0 0 6px var(--red);
      animation: pulse 1.5s ease-in-out infinite;
    }}

    .status-waiting {{
      background: rgba(0, 255, 65, 0.07);
      border-color: var(--green);
      color: var(--green);
    }}

    @keyframes pulse {{
      0%, 100% {{ box-shadow: 0 0 6px var(--red); }}
      50%       {{ box-shadow: 0 0 18px var(--red); }}
    }}

    .refresh-note {{
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--text-dim);
      margin-top: 6px;
    }}

    /* ── Main content ── */
    .container {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 32px 24px;
    }}

    /* ── Counter strip ── */
    .counter-strip {{
      display: flex;
      gap: 16px;
      margin-bottom: 28px;
    }}

    .counter-card {{
      flex: 1;
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 3px solid var(--red);
      border-radius: 6px;
      padding: 16px 20px;
      text-align: center;
    }}

    .counter-card .num {{
      font-family: var(--mono);
      font-size: 2.4rem;
      font-weight: 700;
      color: var(--red);
      text-shadow: 0 0 10px var(--red);
      line-height: 1;
    }}

    .counter-card .label {{
      font-size: 0.78rem;
      color: var(--text-dim);
      text-transform: uppercase;
      letter-spacing: 1.5px;
      margin-top: 6px;
    }}

    /* ── Table ── */
    .table-wrapper {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 0 40px rgba(0,0,0,0.5);
    }}

    .table-header {{
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .table-header .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--red);
      box-shadow: 0 0 8px var(--red);
      animation: pulse 1.5s infinite;
    }}

    .table-header span {{
      font-family: var(--mono);
      font-size: 0.82rem;
      color: var(--text-dim);
      letter-spacing: 1px;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
    }}

    thead th {{
      background: #0d1020;
      padding: 12px 18px;
      text-align: left;
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: var(--text-dim);
      border-bottom: 1px solid var(--border);
    }}

    tbody tr {{
      border-bottom: 1px solid var(--border);
      transition: background 0.15s;
    }}

    tbody tr:hover {{
      background: rgba(255, 43, 43, 0.04);
    }}

    tbody tr:last-child {{
      border-bottom: none;
    }}

    .row-new {{
      background: rgba(255, 43, 43, 0.08) !important;
      animation: flash-in 0.6s ease-out;
    }}

    @keyframes flash-in {{
      from {{ background: rgba(255, 43, 43, 0.35); }}
      to   {{ background: rgba(255, 43, 43, 0.08); }}
    }}

    td {{
      padding: 13px 18px;
      font-family: var(--mono);
      font-size: 0.88rem;
    }}

    .td-index   {{ color: var(--text-dim); width: 50px; text-align: center; }}
    .td-roll    {{ color: var(--amber); font-size: 0.92rem; }}
    .td-pass    {{ color: var(--red); text-shadow: 0 0 4px var(--red-dim); font-size: 0.92rem; }}
    .td-time    {{ color: var(--text-dim); font-size: 0.80rem; }}
    .td-empty   {{
      text-align: center;
      padding: 60px 20px;
      color: var(--green);
      font-family: var(--mono);
      font-size: 0.9rem;
      letter-spacing: 1px;
    }}

    /* ── Footer ── */
    footer {{
      text-align: center;
      padding: 24px 16px;
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--text-dim);
      letter-spacing: 1px;
      border-top: 1px solid var(--border);
      margin-top: 40px;
    }}

    footer span {{
      color: var(--red);
    }}
  </style>
</head>
<body>

  <header>
    <div class="header-left">
      <div class="skull">&#9760;</div>
      <div class="header-title">
        <h1>Shieldify MITM</h1>
        <p>credential interception dashboard &mdash; attacker view</p>
      </div>
    </div>
    <div class="header-right">
      <div class="status-badge {proxy_class}">{proxy_text}</div>
      <div class="refresh-note">auto-refresh: 3s</div>
    </div>
  </header>

  <div class="container">

    <div class="counter-strip">
      <div class="counter-card">
        <div class="num">{count}</div>
        <div class="label">Total Stolen</div>
      </div>
      <div class="counter-card">
        <div class="num" style="color:var(--green);text-shadow:0 0 10px var(--green);">0</div>
        <div class="label">Victims Detected</div>
      </div>
      <div class="counter-card">
        <div class="num" style="color:var(--amber);text-shadow:0 0 10px var(--amber);">&#9679;</div>
        <div class="label">Proxy Status — Active</div>
      </div>
    </div>

    <div class="table-wrapper">
      <div class="table-header">
        <div class="dot"></div>
        <span>LIVE FEED &mdash; stolen_creds.txt &mdash; newest first</span>
      </div>
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Roll Number</th>
            <th>Password</th>
            <th>Time Stolen</th>
          </tr>
        </thead>
        <tbody>
          {row_html}
        </tbody>
      </table>
    </div>

  </div>

  <footer>
    Shieldify Phase 1 &mdash; FYP Demo &mdash;
    <span>FOR EDUCATIONAL USE ONLY</span>
  </footer>

</body>
</html>"""

    return html


if __name__ == "__main__":
    print("="*50)
    print("  Shieldify Dashboard")
    print("="*50)
    print(f"  Open: http://127.0.0.1:9000/")
    print(f"  Reading from: {CREDS_LOG}")
    print("="*50)
    app.run(host="127.0.0.1", port=9000, debug=False)
