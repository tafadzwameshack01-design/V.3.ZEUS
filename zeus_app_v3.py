"""
╔══════════════════════════════════════════════════════════════════════╗
║   ZEUS ⚽ NEURAL FOOTBALL INTELLIGENCE SYSTEM v3.0                  ║
║   Kelly Criterion Staking · Auto Results · CSV Storage              ║
║   Poisson Model · Venue Splits · H2H · 51 Leagues · Profit Tracker  ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import requests
import sqlite3
import json
import pandas as pd
import numpy as np
import math
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple, Any
import time
import hashlib

# ── Must be the very first Streamlit call ────────────────────────
st.set_page_config(
    page_title="ZEUS ⚽ Neural Football AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "ZEUS Neural Football AI v3.0 — Kelly Criterion · Profit Tracker · 51 Leagues"}
)

# ═════════════════════════════════════════════════════════════════
#  CSS — Stadium-at-Night (full original + v3.0 additions)
# ═════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow+Condensed:wght@400;600;700&family=Barlow:wght@400;500&display=swap');

:root {
  --bg:       #050b05;
  --surface:  #0b170b;
  --card:     #0e1c0e;
  --border:   #1a361a;
  --green:    #39ff14;
  --green2:   #00c853;
  --gold:     #ffb300;
  --gold2:    #ff8f00;
  --cyan:     #00e5ff;
  --text:     #d4f0d4;
  --muted:    #587a58;
  --red:      #ff1744;
  --purple:   #ea80fc;
}

html, body, .stApp { background: var(--bg) !important; font-family: 'Barlow', sans-serif; }

.stApp::before {
  content: '';
  position: fixed; inset: 0;
  background-image:
    linear-gradient(rgba(57,255,20,0.025) 1px, transparent 1px),
    linear-gradient(90deg, rgba(57,255,20,0.025) 1px, transparent 1px);
  background-size: 60px 60px;
  animation: gridMove 25s linear infinite;
  pointer-events: none; z-index: 0;
}
@keyframes gridMove { 0%{background-position:0 0,0 0;} 100%{background-position:60px 60px,60px 60px;} }

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0.5rem !important; max-width: 1300px; position: relative; z-index: 1; }

/* ── Hero ───────────────────────────────────────── */
.zeus-hero { text-align: center; padding: 24px 0 10px; }
.zeus-logo {
  font-family: 'Bebas Neue', cursive; font-size: 5.5rem;
  line-height: 1; letter-spacing: 12px;
  background: linear-gradient(135deg, #39ff14 0%, #69ff47 40%, #ffb300 100%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text; display: block;
  animation: logoGlow 4s ease-in-out infinite;
}
@keyframes logoGlow {
  0%,100% { filter: drop-shadow(0 0 8px rgba(57,255,20,0.4)); }
  50%      { filter: drop-shadow(0 0 28px rgba(57,255,20,0.9)); }
}
.zeus-tagline {
  font-family: 'Barlow Condensed', sans-serif; font-size: 0.8rem;
  letter-spacing: 4px; text-transform: uppercase; color: var(--muted); margin-top: 4px;
}
.zeus-version {
  font-family: 'Barlow Condensed', sans-serif; font-size: 0.68rem;
  letter-spacing: 3px; text-transform: uppercase; color: var(--cyan); margin-top: 2px; opacity: 0.7;
}
.zeus-bar {
  width: 80px; height: 2px;
  background: linear-gradient(90deg, transparent, var(--green), transparent);
  margin: 14px auto 0; animation: barPulse 2s ease-in-out infinite;
}
@keyframes barPulse { 0%,100%{width:80px;opacity:0.6;} 50%{width:200px;opacity:1;} }

/* ── Metrics row ───────────────────────────────── */
.metrics-row { display: flex; gap: 10px; margin: 14px 0; flex-wrap: wrap; }
.metric-box {
  flex: 1; min-width: 100px;
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 12px; padding: 12px 14px; text-align: center; transition: border-color 0.3s;
}
.metric-box:hover { border-color: var(--green); }
.metric-val { font-family: 'Bebas Neue', cursive; font-size: 2rem; color: var(--green); line-height:1; display:block; }
.metric-val.gold   { color: var(--gold); }
.metric-val.cyan   { color: var(--cyan); }
.metric-val.purple { color: var(--purple); }
.metric-val.red    { color: var(--red); }
.metric-lbl { font-family: 'Barlow Condensed', sans-serif; font-size: 0.68rem; color: var(--muted); text-transform: uppercase; letter-spacing: 1.5px; }

/* ── Scan indicator ────────────────────────────── */
.scan-line {
  font-family: 'Barlow Condensed', sans-serif; font-size: 0.78rem;
  color: var(--green); letter-spacing: 3px; text-transform: uppercase;
  text-align: center; padding: 8px; animation: scanFade 0.9s ease-in-out infinite;
}
@keyframes scanFade { 0%,100%{opacity:1;} 50%{opacity:0.2;} }

/* ── Pick cards ────────────────────────────────── */
.pick-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 18px; padding: 22px 26px; margin: 14px 0;
  position: relative; overflow: hidden;
  opacity: 0; animation: cardReveal 0.5s ease forwards;
  transition: transform 0.25s, box-shadow 0.25s;
}
.pick-card:hover { transform: translateY(-4px); box-shadow: 0 14px 44px rgba(57,255,20,0.14); }
.pick-card:nth-child(1){animation-delay:0.04s;} .pick-card:nth-child(2){animation-delay:0.12s;}
.pick-card:nth-child(3){animation-delay:0.20s;} .pick-card:nth-child(4){animation-delay:0.28s;}
.pick-card:nth-child(5){animation-delay:0.36s;} .pick-card:nth-child(6){animation-delay:0.44s;}
.pick-card:nth-child(7){animation-delay:0.52s;}
@keyframes cardReveal { from{opacity:0;transform:translateY(18px);} to{opacity:1;transform:translateY(0);} }

.pick-card.elite {
  border-color: var(--gold);
  background: linear-gradient(135deg, #0e1c0e 0%, #1a1400 100%);
  animation: cardReveal 0.5s ease forwards, eliteGlow 3s ease-in-out infinite;
}
@keyframes eliteGlow {
  0%,100%{box-shadow:0 0 16px rgba(255,179,0,0.1);}
  50%{box-shadow:0 0 44px rgba(255,179,0,0.32),0 0 90px rgba(255,179,0,0.07);}
}
.pick-card.strong { border-color: var(--green2); }

.rank-badge {
  position: absolute; top: 14px; right: 20px;
  font-family: 'Bebas Neue', cursive; font-size: 4rem; line-height: 1;
  color: rgba(57,255,20,0.05); pointer-events: none; user-select: none;
}
.rank-badge.elite-rank { color: rgba(255,179,0,0.07); }

.card-league { font-family: 'Barlow Condensed', sans-serif; font-size: 0.7rem; letter-spacing: 3px; text-transform: uppercase; color: var(--muted); margin-bottom: 6px; }
.card-teams  { font-family: 'Bebas Neue', cursive; font-size: 2rem; letter-spacing: 3px; color: var(--text); line-height: 1.1; margin-bottom: 10px; }
.card-vs     { color: var(--muted); font-size: 1rem; padding: 0 8px; }
.card-bet    { font-family: 'Barlow Condensed', sans-serif; font-weight: 700; font-size: 1.5rem; letter-spacing: 1px; margin-bottom: 12px; }
.card-bet.elite  { color: var(--gold); }
.card-bet.strong { color: var(--green); }
.card-bet.good   { color: #69ff47; }

.conf-track  { background: rgba(255,255,255,0.06); border-radius: 999px; height: 6px; margin: 8px 0 10px; overflow: hidden; }
.conf-fill   { height: 100%; border-radius: 999px; animation: fillBar 1.2s cubic-bezier(0.22,1,0.36,1) forwards; transform-origin: left; }
.conf-fill.elite  { background: linear-gradient(90deg, var(--gold2), var(--gold)); }
.conf-fill.strong { background: linear-gradient(90deg, var(--green2), var(--green)); }
.conf-fill.good   { background: linear-gradient(90deg, #00b341, #39ff14); }
@keyframes fillBar { from { width: 0 !important; } }

.conf-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.conf-pct  { font-family: 'Bebas Neue', cursive; font-size: 1.6rem; letter-spacing: 2px; }
.conf-pct.elite  { color: var(--gold); }
.conf-pct.strong { color: var(--green); }
.conf-pct.good   { color: #69ff47; }

.tier-chip { font-family: 'Barlow Condensed', sans-serif; font-size: 0.7rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; padding: 3px 10px; border-radius: 999px; }
.tier-chip.elite  { background: rgba(255,179,0,0.15); color: var(--gold); border: 1px solid rgba(255,179,0,0.4); }
.tier-chip.strong { background: rgba(57,255,20,0.1);  color: var(--green); border: 1px solid rgba(57,255,20,0.3); }
.tier-chip.good   { background: rgba(105,255,71,0.08); color: #69ff47; border: 1px solid rgba(105,255,71,0.25); }

/* Pills */
.pills-row { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 10px; }
.pill { font-family: 'Barlow Condensed', sans-serif; font-size: 0.73rem; letter-spacing: 1px; padding: 3px 9px; border-radius: 6px; white-space: nowrap; }
.pill-time   { background: rgba(57,255,20,0.08);  color: var(--green);  border: 1px solid rgba(57,255,20,0.2); }
.pill-xg     { background: rgba(255,179,0,0.08);  color: var(--gold);   border: 1px solid rgba(255,179,0,0.2); }
.pill-pois   { background: rgba(0,229,255,0.08);  color: var(--cyan);   border: 1px solid rgba(0,229,255,0.2); }
.pill-over   { background: rgba(0,200,83,0.08);   color: #00c853;       border: 1px solid rgba(0,200,83,0.2); }
.pill-btts   { background: rgba(41,182,246,0.08); color: #29b6f6;       border: 1px solid rgba(41,182,246,0.2); }
.pill-form   { background: rgba(234,128,252,0.08);color: var(--purple); border: 1px solid rgba(234,128,252,0.2); }
.pill-h2h    { background: rgba(255,64,64,0.08);  color: #ff6464;       border: 1px solid rgba(255,64,64,0.2); }
.pill-games  { background: rgba(255,255,255,0.04);color: var(--muted);  border: 1px solid rgba(255,255,255,0.08); }

/* AI factor grid */
.ai-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 10px; }
.ai-factor { background: rgba(57,255,20,0.04); border: 1px solid rgba(57,255,20,0.1); border-radius: 8px; padding: 6px 8px; text-align: center; }
.ai-factor-val { font-family: 'Bebas Neue', cursive; font-size: 1.1rem; color: var(--green); display: block; line-height: 1; }
.ai-factor-val.gold   { color: var(--gold); }
.ai-factor-val.cyan   { color: var(--cyan); }
.ai-factor-val.purple { color: var(--purple); }
.ai-factor-lbl { font-family: 'Barlow Condensed', sans-serif; font-size: 0.62rem; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; }

/* ── v3.0 — Kelly Criterion section ────────────── */
.kelly-section {
  margin-top: 14px; padding: 12px 14px;
  background: rgba(0,229,255,0.03); border: 1px solid rgba(0,229,255,0.12);
  border-radius: 12px;
}
.kelly-title {
  font-family: 'Barlow Condensed', sans-serif; font-size: 0.68rem;
  letter-spacing: 3px; text-transform: uppercase; color: var(--cyan);
  margin-bottom: 8px; opacity: 0.8;
}
.kelly-row { display: flex; gap: 8px; flex-wrap: wrap; }
.kelly-item {
  flex: 1; min-width: 70px;
  background: rgba(0,229,255,0.04); border: 1px solid rgba(0,229,255,0.1);
  border-radius: 8px; padding: 6px 8px; text-align: center;
}
.kelly-val { font-family: 'Bebas Neue', cursive; font-size: 1.15rem; color: var(--cyan); display: block; line-height: 1; }
.kelly-val.stake   { color: var(--gold); }
.kelly-val.edge-ok { color: var(--green); }
.kelly-val.edge-no { color: var(--red); }
.kelly-lbl { font-family: 'Barlow Condensed', sans-serif; font-size: 0.6rem; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; margin-top: 1px; }

/* ── v3.0 — Result badge ───────────────────────── */
.result-badge {
  display: inline-block; margin-top: 10px;
  font-family: 'Barlow Condensed', sans-serif; font-size: 0.78rem;
  font-weight: 700; letter-spacing: 2px; text-transform: uppercase;
  padding: 4px 14px; border-radius: 999px;
}
.result-pending { background: rgba(255,179,0,0.1);  color: var(--gold);  border: 1px solid rgba(255,179,0,0.3); }
.result-win     { background: rgba(57,255,20,0.12); color: var(--green); border: 1px solid rgba(57,255,20,0.4); }
.result-loss    { background: rgba(255,23,68,0.1);  color: var(--red);   border: 1px solid rgba(255,23,68,0.3); }

/* Reasoning & H2H */
.card-reason { font-family: 'Barlow', sans-serif; font-size: 0.8rem; color: var(--muted); margin-top: 10px; line-height: 1.55; border-left: 2px solid var(--border); padding-left: 10px; }
.h2h-note    { font-family: 'Barlow Condensed', sans-serif; font-size: 0.75rem; color: #ff6464; letter-spacing: 1px; margin-top: 6px; }

/* Countdown */
.countdown { font-family: 'Bebas Neue', cursive; font-size: 0.9rem; letter-spacing: 3px; }

/* No picks */
.no-picks { text-align: center; padding: 52px 24px; font-family: 'Barlow Condensed', sans-serif; font-size: 1.1rem; color: var(--muted); letter-spacing: 2px; }
.no-picks-icon { font-size: 3rem; display: block; margin-bottom: 12px; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: var(--surface); border-radius: 12px; padding: 4px; gap: 2px; border: 1px solid var(--border); }
.stTabs [data-baseweb="tab"]      { border-radius: 8px; font-family: 'Barlow Condensed', sans-serif; letter-spacing: 1px; color: var(--muted); font-size: 0.9rem; }
.stTabs [aria-selected="true"]    { background: rgba(57,255,20,0.12) !important; color: var(--green) !important; }

hr { border-color: rgba(57,255,20,0.08) !important; }
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════
#  CONSTANTS
# ═════════════════════════════════════════════════════════════════
ESPN_SOCCER   = "https://site.api.espn.com/apis/site/v2/sports/soccer"
CAT_OFFSET    = timedelta(hours=2)   # Central Africa Time = UTC+2
WINDOW_HOURS  = 6                    # Scan games kicking off within N hours
MIN_GAMES     = 5                    # Min completed games required per team
HISTORY_GAMES = 38                   # Max historical games fetched per team
OVER_LINE     = 2.5
TOP_N         = 7                    # Max picks to show

TIER_ELITE  = 72   # 🔥 ELITE threshold
TIER_STRONG = 60   # ⚡ STRONG threshold

# ── v3.0 Betting quality gates ────────────────────────────────
MIN_EDGE        = 5.0    # Minimum edge % = model_prob - implied_prob
MIN_CONFIDENCE  = 55.0   # Minimum model confidence to consider a bet
MAX_KELLY_PCT   = 5.0    # Hard cap: maximum Kelly stake as % of bankroll

# Default settings (user can override in sidebar)
DEFAULT_ODDS     = 1.85
DEFAULT_BANKROLL = 100.0

# CSV file path for bet/results log
BETS_CSV = "zeus_bets.csv"
CSV_COLUMNS = [
    "id", "match", "league", "league_id", "market", "odds",
    "confidence", "implied_prob", "edge", "kelly_pct", "stake_amount",
    "kickoff_utc", "kickoff_cat", "actual_score", "result", "profit", "logged_at"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
}

# ── 51-League universe ────────────────────────────────────────
LEAGUES: List[Tuple[str, str, str]] = [
    # Top 5 Europe
    ("eng.1",                 "Premier League",          "🏴󠁧󠁢󠁥󠁮󠁧󠁿"),
    ("eng.2",                 "Championship",            "🏴󠁧󠁢󠁥󠁮󠁧󠁿"),
    ("eng.3",                 "League One",              "🏴󠁧󠁢󠁥󠁮󠁧󠁿"),
    ("esp.1",                 "La Liga",                 "🇪🇸"),
    ("esp.2",                 "Segunda División",        "🇪🇸"),
    ("ger.1",                 "Bundesliga",              "🇩🇪"),
    ("ger.2",                 "2. Bundesliga",           "🇩🇪"),
    ("ita.1",                 "Serie A",                 "🇮🇹"),
    ("ita.2",                 "Serie B",                 "🇮🇹"),
    ("fra.1",                 "Ligue 1",                 "🇫🇷"),
    ("fra.2",                 "Ligue 2",                 "🇫🇷"),
    # Wider Europe
    ("ned.1",                 "Eredivisie",              "🇳🇱"),
    ("ned.2",                 "Eerste Divisie",          "🇳🇱"),
    ("por.1",                 "Primeira Liga",           "🇵🇹"),
    ("sco.1",                 "Scottish Premiership",    "🏴󠁧󠁢󠁳󠁣󠁴󠁿"),
    ("tur.1",                 "Süper Lig",               "🇹🇷"),
    ("bel.1",                 "Belgian Pro League",      "🇧🇪"),
    ("gre.1",                 "Super League Greece",     "🇬🇷"),
    ("ukr.1",                 "Ukrainian Premier",       "🇺🇦"),
    ("den.1",                 "Superligaen",             "🇩🇰"),
    ("swe.1",                 "Allsvenskan",             "🇸🇪"),
    ("nor.1",                 "Eliteserien",             "🇳🇴"),
    ("aut.1",                 "Austrian Bundesliga",     "🇦🇹"),
    ("sui.1",                 "Swiss Super League",      "🇨🇭"),
    ("cze.1",                 "Czech First League",      "🇨🇿"),
    ("pol.1",                 "Ekstraklasa",             "🇵🇱"),
    ("rou.1",                 "Liga 1 Romania",          "🇷🇴"),
    ("srb.1",                 "Serbian SuperLiga",       "🇷🇸"),
    # Americas
    ("usa.1",                 "MLS",                     "🇺🇸"),
    ("mex.1",                 "Liga MX",                 "🇲🇽"),
    ("bra.1",                 "Brasileirão",             "🇧🇷"),
    ("arg.1",                 "Primera División",        "🇦🇷"),
    ("col.1",                 "Liga Betplay",            "🇨🇴"),
    ("chi.1",                 "Primera Chile",           "🇨🇱"),
    ("ecu.1",                 "Liga Pro Ecuador",        "🇪🇨"),
    ("per.1",                 "Liga 1 Peru",             "🇵🇪"),
    # Asia / Pacific
    ("jpn.1",                 "J1 League",               "🇯🇵"),
    ("kor.1",                 "K League 1",              "🇰🇷"),
    ("chn.1",                 "Chinese Super League",    "🇨🇳"),
    ("aus.1",                 "A-League",                "🇦🇺"),
    ("ind.1",                 "Indian Super League",     "🇮🇳"),
    # Middle East / Africa
    ("sau.1",                 "Saudi Pro League",        "🇸🇦"),
    ("uae.1",                 "UAE Pro League",          "🇦🇪"),
    ("egy.1",                 "Egyptian Premier",        "🇪🇬"),
    ("rsa.1",                 "PSL South Africa",        "🇿🇦"),
    ("mar.1",                 "Botola Pro Morocco",      "🇲🇦"),
    ("nga.1",                 "NPFL Nigeria",            "🇳🇬"),
    # Continental / Cups
    ("uefa.champions",        "Champions League",        "🏆"),
    ("uefa.europa",           "Europa League",           "🟠"),
    ("uefa.europaconference", "Conference League",       "🟢"),
    ("conmebol.libertadores", "Copa Libertadores",       "🏆"),
    ("concacaf.champions",    "CONCACAF Champions",      "🌎"),
]


# ═════════════════════════════════════════════════════════════════
#  POISSON MATHEMATICS ENGINE
# ═════════════════════════════════════════════════════════════════

def _pois_pmf(k: int, lam: float) -> float:
    """P(X = k) for Poisson(λ)."""
    if lam <= 0.0:
        return 1.0 if k == 0 else 0.0
    try:
        return (lam ** k) * math.exp(-lam) / math.factorial(k)
    except Exception:
        return 0.0


def poisson_over_25(lam_home: float, lam_away: float) -> float:
    """
    P(home + away goals > 2.5) using independent bivariate Poisson.
    Iterates 0–11 goals per side (covers 99.9%+ of probability mass).
    """
    p_under = 0.0
    for h in range(11):
        for a in range(11):
            if h + a <= 2:
                p_under += _pois_pmf(h, max(0.01, lam_home)) * _pois_pmf(a, max(0.01, lam_away))
    return max(0.0, min(1.0, 1.0 - p_under))


def safe_mean(lst: list) -> float:
    return float(np.mean(lst)) if lst else 0.0


# ═════════════════════════════════════════════════════════════════
#  SQLITE — API CACHE ONLY (fast key-value store for ESPN data)
# ═════════════════════════════════════════════════════════════════

@st.cache_resource
def get_db() -> sqlite3.Connection:
    """SQLite connection used only for API response caching."""
    conn = sqlite3.connect("zeus_api_cache.db", check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS api_cache (
            cache_key TEXT PRIMARY KEY,
            data      TEXT,
            ts        REAL
        )
    """)
    conn.commit()
    return conn


def cache_get(key: str, ttl: int) -> Optional[Any]:
    try:
        row = get_db().execute(
            "SELECT data, ts FROM api_cache WHERE cache_key=?", (key,)
        ).fetchone()
        if row and (time.time() - row[1]) < ttl:
            return json.loads(row[0])
    except Exception:
        pass
    return None


def cache_set(key: str, data: Any):
    try:
        conn = get_db()
        conn.execute(
            "INSERT OR REPLACE INTO api_cache VALUES (?,?,?)",
            (key, json.dumps(data, default=str), time.time())
        )
        conn.commit()
    except Exception:
        pass


# ═════════════════════════════════════════════════════════════════
#  CSV HELPERS — Bet Log Storage
# ═════════════════════════════════════════════════════════════════

def load_bets_csv() -> pd.DataFrame:
    """Load bets from CSV. Creates empty file if it doesn't exist yet."""
    try:
        df = pd.read_csv(BETS_CSV, dtype={"actual_score": object, "result": object})
        # Ensure all columns exist (handles CSV from older versions)
        for col in CSV_COLUMNS:
            if col not in df.columns:
                df[col] = None
        # Always ensure these stay object so string scores ("1-3") never crash
        df["actual_score"] = df["actual_score"].astype(object)
        df["result"]       = df["result"].astype(object)
        return df
    except FileNotFoundError:
        return pd.DataFrame(columns=CSV_COLUMNS)
    except Exception:
        return pd.DataFrame(columns=CSV_COLUMNS)


def save_bet_to_csv(bet: Dict):
    """
    Append a new bet row to CSV.
    Skips silently if the bet ID already exists (prevents duplicates).
    """
    df = load_bets_csv()
    if str(bet.get("id", "")) in df["id"].astype(str).values:
        return  # Already logged — skip
    new_row = pd.DataFrame([{col: bet.get(col, "") for col in CSV_COLUMNS}])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(BETS_CSV, index=False)


def update_bet_result(bet_id: str, result: str, actual_score: str, profit: float):
    """Update the result, actual score and profit for a settled bet in CSV."""
    df = load_bets_csv()
    mask = df["id"].astype(str) == str(bet_id)
    if mask.any():
        # Ensure object dtype before string assignment (pandas 3.x safety)
        df["actual_score"] = df["actual_score"].astype(object)
        df["result"]       = df["result"].astype(object)
        df.loc[mask, "result"]       = result
        df.loc[mask, "actual_score"] = actual_score
        df.loc[mask, "profit"]       = round(profit, 2)
        df.to_csv(BETS_CSV, index=False)


def get_current_bankroll(starting: float) -> float:
    """
    Current bankroll = starting bankroll + sum of all settled profits.
    Pending bets don't count yet.
    """
    df = load_bets_csv()
    settled = df[df["result"].isin(["Win", "Loss"])]
    if settled.empty:
        return round(starting, 2)
    total_profit = pd.to_numeric(settled["profit"], errors="coerce").fillna(0).sum()
    return round(starting + total_profit, 2)


# ═════════════════════════════════════════════════════════════════
#  KELLY CRITERION STAKING (PRO LEVEL)
# ═════════════════════════════════════════════════════════════════

def kelly_stake(probability: float, odds: float, bankroll: float) -> Tuple[float, float]:
    """
    Calculates the optimal stake using the Half-Kelly Criterion.

    Formula:
        b = odds - 1          (net profit per unit)
        p = probability / 100 (model probability as decimal)
        q = 1 - p             (probability of loss)
        kelly = (b * p - q) / b

    Safety rules applied:
        • If kelly <= 0  → return 0 (NO BET — negative expected value)
        • Half-Kelly     → kelly / 2  (reduces variance)
        • Cap at 5%      → never risk more than 5% of bankroll

    Args:
        probability: Model confidence in % (e.g. 65.0 means 65%)
        odds:        Decimal bookmaker odds (e.g. 1.85)
        bankroll:    Current bankroll in units

    Returns:
        (kelly_pct, stake_amount) — kelly as % of bankroll, stake in units
    """
    # Guard against invalid inputs
    if odds <= 1.0 or probability <= 0 or probability >= 100 or bankroll <= 0:
        return 0.0, 0.0

    b = odds - 1          # Net odds (profit per unit staked)
    p = probability / 100  # Convert % to decimal
    q = 1.0 - p            # Probability of losing

    # Full Kelly formula
    kelly = (b * p - q) / b

    # Negative Kelly = negative edge → no bet
    if kelly <= 0:
        return 0.0, 0.0

    # Apply Half-Kelly for safety (reduces recommended stake by 50%)
    half_kelly = kelly / 2.0

    # Hard cap at MAX_KELLY_PCT% of bankroll
    capped = min(half_kelly, MAX_KELLY_PCT / 100.0)

    stake      = round(bankroll * capped, 2)
    kelly_pct  = round(capped * 100, 2)

    return kelly_pct, stake


# ═════════════════════════════════════════════════════════════════
#  BET EVALUATION — Win / Loss determination
# ═════════════════════════════════════════════════════════════════

def evaluate_bet(market: str, actual_score: str) -> str:
    """
    Determine if a bet won or lost based on actual match score.

    Examples:
        market="Over 2.5", actual_score="2-1" → total=3 ≥ 3 → "Win"
        market="BTTS",     actual_score="1-0" → away didn't score → "Loss"
        market="Home Win", actual_score="2-1" → home goals > away → "Win"

    Args:
        market:       Bet market string (e.g. "Over 2.5")
        actual_score: Score string in "home-away" format (e.g. "2-1")

    Returns:
        "Win" or "Loss"
    """
    try:
        parts     = actual_score.strip().replace(" ", "").split("-")
        home_g    = int(parts[0])
        away_g    = int(parts[1])
        total     = home_g + away_g
        m         = market.lower().strip()

        if "over 2.5" in m:
            return "Win" if total >= 3 else "Loss"
        elif "btts" in m or "both teams" in m:
            return "Win" if home_g > 0 and away_g > 0 else "Loss"
        elif "home win" in m:
            return "Win" if home_g > away_g else "Loss"
        elif "away win" in m:
            return "Win" if away_g > home_g else "Loss"
        elif "draw" in m:
            return "Win" if home_g == away_g else "Loss"
        else:
            return "Loss"  # Unknown market — fail safe
    except Exception:
        return "Loss"


# ═════════════════════════════════════════════════════════════════
#  AUTO RESULT FETCHING
# ═════════════════════════════════════════════════════════════════

def fetch_match_results() -> int:
    """
    Fetches completed match results from the ESPN API and updates the CSV.

    Process:
        1. Load all bets with result = "Pending" from CSV
        2. For each pending bet that kicked off 100+ minutes ago:
           - Fetch the ESPN scoreboard for that league + date
           - Match by home and away team names
           - Parse actual score (e.g. "2-1")
           - Call evaluate_bet() to determine Win / Loss
           - Calculate profit or loss
           - Update the CSV row
    
    Returns:
        Number of bets updated in this run.
    """
    df = load_bets_csv()
    if df.empty:
        return 0

    pending_mask = df["result"] == "Pending"
    if not pending_mask.any():
        return 0

    # ── PANDAS 3.x FIX ──────────────────────────────────────────────────────
    # Columns inferred as float64 when all values are NaN/empty.
    # Assigning a string like "1-3" crashes with TypeError in pandas 3.x.
    # Cast to object dtype BEFORE any string writes to these columns.
    df["actual_score"] = df["actual_score"].astype(object)
    df["result"]       = df["result"].astype(object)
    # ────────────────────────────────────────────────────────────────────────

    updated = 0

    for idx, row in df[pending_mask].iterrows():
        # Parse kickoff time
        ko = parse_utc(str(row.get("kickoff_utc", "")))
        if not ko:
            continue

        # Only grade once match is finished (approx 100 mins = 6000 sec after kickoff)
        elapsed = (now_utc() - ko).total_seconds()
        if elapsed < 6000:
            continue

        league_id = str(row.get("league_id", "")).strip()
        if not league_id or league_id in ("", "nan"):
            continue

        # Parse team names from match string (format: "Home vs Away")
        match_str = str(row.get("match", ""))
        parts = match_str.split(" vs ")
        if len(parts) != 2:
            continue
        home_name = parts[0].strip()
        away_name = parts[1].strip()

        # Fetch scoreboard for match date
        date_str = ko.strftime("%Y%m%d")
        data = safe_get(
            f"{ESPN_SOCCER}/{league_id}/scoreboard",
            params={"dates": date_str}
        )
        if not data:
            continue

        # Search through events for our match
        for ev in data.get("events", []):
            comps = ev.get("competitions", [])
            if not comps:
                continue
            comp = comps[0]

            # Skip if not completed
            if not comp.get("status", {}).get("type", {}).get("completed", False):
                continue

            competitors = comp.get("competitors", [])
            if len(competitors) < 2:
                continue

            # Match by team names — both must appear
            ev_names = {c.get("team", {}).get("displayName", "") for c in competitors}
            if home_name not in ev_names or away_name not in ev_names:
                continue

            # Parse final score
            hc = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
            ac = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])
            hg = _parse_score(hc.get("score"))
            ag = _parse_score(ac.get("score"))
            actual_score = f"{hg}-{ag}"

            # Evaluate the bet
            market = str(row.get("market", "Over 2.5"))
            result = evaluate_bet(market, actual_score)

            # Calculate profit or loss
            try:
                stake = float(row.get("stake_amount", 0) or 0)
                odds  = float(row.get("odds", DEFAULT_ODDS) or DEFAULT_ODDS)
            except (ValueError, TypeError):
                stake, odds = 0.0, DEFAULT_ODDS

            profit = round(stake * (odds - 1), 2) if result == "Win" else round(-stake, 2)

            # Write result back to DataFrame
            df.loc[idx, "result"]       = result
            df.loc[idx, "actual_score"] = actual_score
            df.loc[idx, "profit"]       = profit
            updated += 1
            break  # Found this match — move on to next bet

    if updated > 0:
        df.to_csv(BETS_CSV, index=False)

    return updated


# ═════════════════════════════════════════════════════════════════
#  ESPN API HELPERS
# ═════════════════════════════════════════════════════════════════

def safe_get(url: str, params: Dict = None, timeout: int = 10) -> Optional[Dict]:
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def to_cat(utc_str: str) -> str:
    try:
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        return (dt + CAT_OFFSET).strftime("%d %b · %H:%M CAT")
    except Exception:
        return "—"


def parse_utc(utc_str: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
    except Exception:
        return None


def in_window(utc_str: str) -> bool:
    dt = parse_utc(utc_str)
    if not dt:
        return False
    n = now_utc()
    return n <= dt <= n + timedelta(hours=WINDOW_HOURS)


def minutes_to_kickoff(utc_str: str) -> int:
    dt = parse_utc(utc_str)
    if not dt:
        return 9999
    return max(0, int((dt - now_utc()).total_seconds() / 60))


# ═════════════════════════════════════════════════════════════════
#  ESPN DATA FETCHERS
# ═════════════════════════════════════════════════════════════════

def fetch_scoreboard(league_id: str) -> List[Dict]:
    """Fetch today's and tomorrow's fixtures for a league (cached 5 min)."""
    result = []
    for delta in [0, 1]:
        date_str = (now_utc() + timedelta(days=delta)).strftime("%Y%m%d")
        key = f"sb_{league_id}_{date_str}"
        cached = cache_get(key, ttl=300)
        if cached is not None:
            result.extend(cached)
            continue

        data = safe_get(f"{ESPN_SOCCER}/{league_id}/scoreboard", params={"dates": date_str})
        if not data:
            continue

        events = []
        for ev in data.get("events", []):
            comps = ev.get("competitions", [])
            if not comps:
                continue
            comp = comps[0]
            competitors = comp.get("competitors", [])
            if len(competitors) < 2:
                continue
            home_c = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
            away_c = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])
            status_type = comp.get("status", {}).get("type", {})
            events.append({
                "event_id":  ev.get("id", ""),
                "date":      ev.get("date", ""),
                "home_id":   str(home_c.get("team", {}).get("id", "")),
                "home_name": home_c.get("team", {}).get("displayName", ""),
                "away_id":   str(away_c.get("team", {}).get("id", "")),
                "away_name": away_c.get("team", {}).get("displayName", ""),
                "status":    status_type.get("name", ""),
                "completed": status_type.get("completed", False),
                "league_id": league_id,
            })
        cache_set(key, events)
        result.extend(events)
    return result


def _parse_score(raw) -> int:
    if raw is None:
        return 0
    if isinstance(raw, dict):
        raw = raw.get("value", raw.get("displayValue", 0))
    try:
        return int(float(str(raw)))
    except (ValueError, TypeError):
        return 0


def fetch_team_schedule(league_id: str, team_id: str) -> List[Dict]:
    """Fetch last HISTORY_GAMES completed games for a team (cached 1 hour)."""
    date_tag = now_utc().strftime("%Y%m%d")
    key = f"sched_{league_id}_{team_id}_{date_tag}"
    cached = cache_get(key, ttl=3600)
    if cached is not None:
        return cached

    data = safe_get(f"{ESPN_SOCCER}/{league_id}/teams/{team_id}/schedule")
    if not data:
        return []

    games = []
    for ev in data.get("events", []):
        comps = ev.get("competitions", [])
        if not comps:
            continue
        comp = comps[0]
        if not comp.get("status", {}).get("type", {}).get("completed", False):
            continue
        competitors = comp.get("competitors", [])
        if len(competitors) < 2:
            continue
        home_c = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
        away_c = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])
        hs  = _parse_score(home_c.get("score"))
        as_ = _parse_score(away_c.get("score"))
        games.append({
            "date":       ev.get("date", ""),
            "home_name":  home_c.get("team", {}).get("displayName", ""),
            "away_name":  away_c.get("team", {}).get("displayName", ""),
            "home_score": hs,
            "away_score": as_,
            "total":      hs + as_,
        })

    games.sort(key=lambda g: g["date"])
    games = games[-HISTORY_GAMES:]
    cache_set(key, games)
    return games


# ═════════════════════════════════════════════════════════════════
#  ZEUS STATISTICS ENGINE v2.0
# ═════════════════════════════════════════════════════════════════

def team_stats(games: List[Dict], team_name: str) -> Optional[Dict]:
    """
    Computes advanced venue-split statistics for a team.
    Returns None if fewer than MIN_GAMES completed fixtures found.
    """
    completed = [
        g for g in games
        if g.get("home_score", 0) + g.get("away_score", 0) >= 0
        and (g.get("total", 0) > 0 or g.get("home_score", 0) > 0 or g.get("away_score", 0) > 0)
    ]
    if len(completed) < MIN_GAMES:
        return None

    home_games = [g for g in completed if g.get("home_name", "") == team_name]
    away_games = [g for g in completed if g.get("away_name", "") == team_name]

    # Home-specific stats
    if home_games:
        h_sc  = [g["home_score"] for g in home_games]
        h_co  = [g["away_score"] for g in home_games]
        h_tot = [g["home_score"] + g["away_score"] for g in home_games]
        nh = len(home_games)
        home_avg_sc = safe_mean(h_sc)
        home_avg_co = safe_mean(h_co)
        home_over25 = sum(1 for t in h_tot if t > 2.5) / nh
        home_btts   = sum(1 for s, c in zip(h_sc, h_co) if s > 0 and c > 0) / nh
    else:
        home_avg_sc = home_avg_co = home_over25 = home_btts = None

    # Away-specific stats
    if away_games:
        a_sc  = [g["away_score"] for g in away_games]
        a_co  = [g["home_score"] for g in away_games]
        a_tot = [g["home_score"] + g["away_score"] for g in away_games]
        na = len(away_games)
        away_avg_sc = safe_mean(a_sc)
        away_avg_co = safe_mean(a_co)
        away_over25 = sum(1 for t in a_tot if t > 2.5) / na
        away_btts   = sum(1 for s, c in zip(a_sc, a_co) if s > 0 and c > 0) / na
    else:
        away_avg_sc = away_avg_co = away_over25 = away_btts = None

    # Overall stats (all games combined)
    all_sc, all_co, all_tot = [], [], []
    for g in completed:
        is_home = g.get("home_name", "") == team_name
        sc  = g["home_score"] if is_home else g["away_score"]
        co  = g["away_score"] if is_home else g["home_score"]
        all_sc.append(sc)
        all_co.append(co)
        all_tot.append(sc + co)

    n           = len(completed)
    avg_sc      = safe_mean(all_sc)
    avg_co      = safe_mean(all_co)
    avg_tot     = safe_mean(all_tot)
    over25_rate = sum(1 for t in all_tot if t > 2.5) / n
    btts_rate   = sum(1 for s, c in zip(all_sc, all_co) if s > 0 and c > 0) / n

    # Form momentum — recent 5 vs older games
    recent5   = all_tot[-5:] if n >= 5 else all_tot
    older     = all_tot[:-5] if n > 5 else all_tot
    recent_avg = safe_mean(recent5)
    older_avg  = safe_mean(older)
    form_score = max(0.0, min(1.0, 0.5 + (recent_avg - older_avg) / 4.0))
    last3_avg  = safe_mean(all_tot[-3:]) if n >= 3 else avg_tot

    # Active OVER streak (consecutive games with 3+ goals)
    streak_over = 0
    for t in reversed(all_tot):
        if t > 2.5:
            streak_over += 1
        else:
            break

    return {
        "n":                n,
        "n_home":           len(home_games),
        "n_away":           len(away_games),
        "avg_scored":       avg_sc,
        "avg_conceded":     avg_co,
        "avg_total":        avg_tot,
        "over25_rate":      over25_rate,
        "btts_rate":        btts_rate,
        "home_avg_scored":   home_avg_sc  if home_avg_sc  is not None else avg_sc,
        "home_avg_conceded": home_avg_co  if home_avg_co  is not None else avg_co,
        "home_over25_rate":  home_over25  if home_over25  is not None else over25_rate,
        "home_btts_rate":    home_btts    if home_btts    is not None else btts_rate,
        "away_avg_scored":   away_avg_sc  if away_avg_sc  is not None else avg_sc,
        "away_avg_conceded": away_avg_co  if away_avg_co  is not None else avg_co,
        "away_over25_rate":  away_over25  if away_over25  is not None else over25_rate,
        "away_btts_rate":    away_btts    if away_btts    is not None else btts_rate,
        "form_score":       form_score,
        "recent_avg":       recent_avg,
        "last3_avg":        last3_avg,
        "streak_over":      streak_over,
    }


def get_h2h_over_rate(home_sched: List[Dict], away_sched: List[Dict],
                       home_name: str, away_name: str) -> Optional[float]:
    """
    Extract OVER 2.5 rate from H2H meetings.
    Returns None if fewer than 3 head-to-head games found.
    """
    seen, h2h_totals = set(), []
    for g in home_sched + away_sched:
        gkey = f"{g.get('date','')}_{g.get('home_name','')}_{g.get('away_name','')}"
        if gkey in seen:
            continue
        seen.add(gkey)
        names = {g.get("home_name", ""), g.get("away_name", "")}
        if {home_name, away_name} == names:
            h2h_totals.append(g["home_score"] + g["away_score"])
    if len(h2h_totals) >= 3:
        return sum(1 for t in h2h_totals if t > 2.5) / len(h2h_totals)
    return None


def get_tier(conf: float) -> str:
    if conf >= TIER_ELITE:  return "elite"
    if conf >= TIER_STRONG: return "strong"
    return "good"


def get_tier_label(conf: float) -> str:
    if conf >= TIER_ELITE:  return "🔥 ELITE"
    if conf >= TIER_STRONG: return "⚡ STRONG"
    return "✅ CONFIDENT"


# ═════════════════════════════════════════════════════════════════
#  ZEUS NEURAL CONFIDENCE ENGINE v2.0
# ═════════════════════════════════════════════════════════════════

def compute_confidence(home_st: Dict, away_st: Dict,
                        h2h_over: Optional[float] = None
                        ) -> Tuple[float, float, float, int, str]:
    """
    Returns (confidence%, xG_total, poisson_prob, h2h_count, reasoning).

    6-factor weighted composite:
        35% — Poisson P(total > 2.5)
        25% — Venue-split historical OVER rate
        20% — xG normalised score
        10% — BTTS rate
         5% — Form momentum
         5% — H2H OVER rate
    """
    # 1. Venue-split xG (Dixon-Coles style)
    xg_home = (0.55 * home_st["home_avg_scored"] + 0.45 * away_st["away_avg_conceded"])
    xg_away = (0.55 * away_st["away_avg_scored"] + 0.45 * home_st["home_avg_conceded"])
    total_xg = xg_home + xg_away

    # 2. Poisson probability P(OVER 2.5)
    poisson_p = poisson_over_25(max(0.05, xg_home), max(0.05, xg_away))

    # 3. Venue-split historical OVER rate
    combined_over = (home_st["home_over25_rate"] * 0.5 + away_st["away_over25_rate"] * 0.5)

    # 4. Normalised xG score (range 1.0–4.5 mapped to 0–100)
    xg_norm = max(0.0, min(100.0, (total_xg - 1.0) / 3.5 * 100.0))

    # 5. BTTS rate (open attacking signal)
    combined_btts = (home_st["home_btts_rate"] + away_st["away_btts_rate"]) / 2

    # 6. Form momentum
    form_combined = (home_st["form_score"] + away_st["form_score"]) / 2

    # 7. H2H (fallback to combined OVER rate if no H2H)
    h2h_score = h2h_over if h2h_over is not None else combined_over
    h2h_cnt   = 1 if h2h_over is not None else 0

    # Composite confidence score
    confidence = (
        poisson_p      * 100 * 0.35 +
        combined_over  * 100 * 0.25 +
        xg_norm              * 0.20 +
        combined_btts  * 100 * 0.10 +
        form_combined  * 100 * 0.05 +
        h2h_score      * 100 * 0.05
    )
    confidence = max(0.0, min(99.9, confidence))

    # Build reasoning text
    reasons = [
        f"Poisson P(OVER 2.5): {poisson_p*100:.1f}% · xG model: {total_xg:.2f} combined expected goals",
        (f"Venue OVER rate: {home_st['home_over25_rate']*100:.0f}% (home at home) / "
         f"{away_st['away_over25_rate']*100:.0f}% (away away)"),
        f"BTTS: {combined_btts*100:.0f}% · xG home {xg_home:.2f} + away {xg_away:.2f}",
    ]
    if home_st["form_score"] > 0.6:
        reasons.append(f"Home team HOT — last-5 avg {home_st['recent_avg']:.2f} goals/game ↑")
    if away_st["form_score"] > 0.6:
        reasons.append(f"Away team HOT — last-5 avg {away_st['recent_avg']:.2f} goals/game ↑")
    if home_st.get("streak_over", 0) >= 3:
        reasons.append(f"Home: {home_st['streak_over']}-game OVER streak 🔥")
    if away_st.get("streak_over", 0) >= 3:
        reasons.append(f"Away: {away_st['streak_over']}-game OVER streak 🔥")
    if h2h_over is not None:
        reasons.append(f"H2H OVER 2.5 rate: {h2h_over*100:.0f}% from recent meetings")

    return (round(confidence, 1), round(total_xg, 2), round(poisson_p, 4),
            h2h_cnt, " · ".join(reasons))


# ═════════════════════════════════════════════════════════════════
#  SCANNER — Cached core scan (no side effects, no bankroll needed)
# ═════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner=False)
def _scan_leagues_cached(odds: float) -> Tuple[List[Dict], int, int, int]:
    """
    Pure scan across all 51 leagues.
    Returns candidates with kelly_pct (fraction, not dollar amount).
    Cached for 5 minutes; re-runs when odds changes.
    """
    candidates: List[Dict] = []
    leagues_hit = 0
    games_eval  = 0
    data_pts    = 0

    # Implied probability from bookmaker's odds
    implied_prob = round(1.0 / odds * 100, 2) if odds > 1.0 else 100.0

    for league_id, league_name, flag in LEAGUES:
        events = fetch_scoreboard(league_id)
        if not events:
            continue

        window_games = [
            e for e in events
            if not e.get("completed", False) and in_window(e.get("date", ""))
        ]
        if not window_games:
            continue

        leagues_hit += 1

        for ev in window_games:
            home_sched = fetch_team_schedule(league_id, ev["home_id"])
            away_sched = fetch_team_schedule(league_id, ev["away_id"])
            data_pts  += len(home_sched) + len(away_sched)

            home_st = team_stats(home_sched, ev["home_name"])
            away_st = team_stats(away_sched, ev["away_name"])
            if home_st is None or away_st is None:
                continue

            games_eval += 1

            h2h_over = get_h2h_over_rate(
                home_sched, away_sched, ev["home_name"], ev["away_name"]
            )
            conf, xg_total, poisson_p, h2h_cnt, reasoning = compute_confidence(
                home_st, away_st, h2h_over
            )

            # ── Quality Gates ────────────────────────────────────
            # Gate 1: xG model must predict OVER is likely
            if xg_total <= OVER_LINE:
                continue
            # Gate 2: Model confidence floor
            if conf < MIN_CONFIDENCE:
                continue
            # Gate 3: Must have positive edge vs bookmaker
            edge = round(conf - implied_prob, 2)
            if edge < MIN_EDGE:
                continue
            # Gate 4: Kelly must be positive (confirmed positive EV)
            # We check with bankroll=100 as a proxy — only the % matters
            kpct, _ = kelly_stake(conf, odds, 100.0)
            if kpct <= 0:
                continue

            candidates.append({
                "rank":         0,
                "match":        f"{ev['home_name']} vs {ev['away_name']}",
                "home":         ev["home_name"],
                "away":         ev["away_name"],
                "league":       f"{flag} {league_name}",
                "league_id":    league_id,
                "kickoff_utc":  ev["date"],
                "kickoff_cat":  to_cat(ev["date"]),
                "mins_away":    minutes_to_kickoff(ev["date"]),
                "market":       f"Over {OVER_LINE}",
                "bet":          f"Over {OVER_LINE}",
                "odds":         odds,
                "implied_prob": implied_prob,
                "edge":         edge,
                "kelly_pct":    kpct,           # % of bankroll (bankroll-independent)
                "xg_total":     xg_total,
                "xg_home":      round(0.55 * home_st["home_avg_scored"] + 0.45 * away_st["away_avg_conceded"], 2),
                "xg_away":      round(0.55 * away_st["away_avg_scored"] + 0.45 * home_st["home_avg_conceded"], 2),
                "confidence":   conf,
                "poisson_p":    poisson_p,
                "tier":         get_tier(conf),
                "tier_label":   get_tier_label(conf),
                "reasoning":    reasoning,
                "home_over":    round(home_st["home_over25_rate"] * 100, 0),
                "home_btts":    round(home_st["home_btts_rate"] * 100, 0),
                "home_n":       home_st["n"],
                "home_form":    home_st["form_score"],
                "home_streak":  home_st.get("streak_over", 0),
                "home_last3":   home_st.get("last3_avg", 0),
                "away_over":    round(away_st["away_over25_rate"] * 100, 0),
                "away_btts":    round(away_st["away_btts_rate"] * 100, 0),
                "away_n":       away_st["n"],
                "away_form":    away_st["form_score"],
                "away_streak":  away_st.get("streak_over", 0),
                "away_last3":   away_st.get("last3_avg", 0),
                "h2h_over":     round(h2h_over * 100, 0) if h2h_over is not None else None,
                "h2h_cnt":      h2h_cnt,
            })

    candidates.sort(key=lambda x: x["confidence"], reverse=True)
    top = candidates[:TOP_N]
    for i, p in enumerate(top, 1):
        p["rank"] = i

    return top, leagues_hit, games_eval, data_pts


def scan_all_leagues(odds: float, bankroll: float) -> Tuple[List[Dict], int, int, int]:
    """
    Wrapper that adds bankroll-dependent stake amounts and saves new picks to CSV.
    The heavy scan is cached; only stake calculation and CSV write happen here.
    """
    picks, leagues_hit, games_eval, data_pts = _scan_leagues_cached(odds)

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for p in picks:
        # Calculate actual stake from kelly_pct and current bankroll
        stake = round(bankroll * p["kelly_pct"] / 100.0, 2)
        p["stake_amount"] = stake

        # Generate stable bet ID from match + kickoff
        p["id"] = hashlib.md5(f"{p['match']}{p['kickoff_utc']}".encode()).hexdigest()[:12]
        p["logged_at"]    = now_str
        p["actual_score"] = ""
        p["result"]       = "Pending"
        p["profit"]       = 0.0

        # Persist to CSV (skips if already saved)
        save_bet_to_csv(p)

    return picks, leagues_hit, games_eval, data_pts


# ═════════════════════════════════════════════════════════════════
#  COUNTDOWN COMPONENT
# ═════════════════════════════════════════════════════════════════

def countdown_html(kickoff_utc: str, pick_id: str) -> str:
    return f"""
<div id="cd_{pick_id}" class="countdown" style="color:#39ff14;font-size:0.85rem;letter-spacing:2px;">
  ⏱ Calculating...
</div>
<script>
(function() {{
  var target = new Date("{kickoff_utc}");
  var el = document.getElementById("cd_{pick_id}");
  function tick() {{
    var now = new Date(); var diff = target - now;
    if (diff <= 0) {{ el.innerHTML = "🔴 LIVE NOW"; el.style.color = "#ff1744"; return; }}
    var h = Math.floor(diff / 3600000);
    var m = Math.floor((diff % 3600000) / 60000);
    var s = Math.floor((diff % 60000) / 1000);
    var parts = [];
    if (h > 0) parts.push(h + "h");
    parts.push(("0"+m).slice(-2) + "m");
    parts.push(("0"+s).slice(-2) + "s");
    el.innerHTML = "⏱ KICKOFF IN " + parts.join(" ");
  }}
  tick(); setInterval(tick, 1000);
}})();
</script>
"""


# ═════════════════════════════════════════════════════════════════
#  PICK CARD RENDERER — v3.0 (with Kelly + Result badge)
# ═════════════════════════════════════════════════════════════════

def _form_bar(score: float) -> str:
    if score >= 0.65:   return "🔥 HOT"
    elif score <= 0.35: return "❄️ COLD"
    return "➡️ STABLE"


def render_pick_card(pick: Dict):
    tier  = pick["tier"]
    conf  = pick["confidence"]
    elite = tier == "elite"

    card_cls = f"pick-card {tier}"
    pick_id  = hashlib.md5(pick["match"].encode()).hexdigest()[:6]
    bar_width    = min(99, int(conf))
    poisson_pct  = pick["poisson_p"] * 100
    home_form_str = _form_bar(pick["home_form"])
    away_form_str = _form_bar(pick["away_form"])

    h2h_html = ""
    if pick["h2h_over"] is not None:
        h2h_html = f'<span class="pill pill-h2h">H2H OVER: {pick["h2h_over"]:.0f}%</span>'

    streak_html = ""
    if pick.get("home_streak", 0) >= 3:
        streak_html += f'<span class="pill pill-form">🔥 {pick["home"][:12]} {pick["home_streak"]}x OVER</span>'
    if pick.get("away_streak", 0) >= 3:
        streak_html += f'<span class="pill pill-form">🔥 {pick["away"][:12]} {pick["away_streak"]}x OVER</span>'

    # Result badge
    result     = pick.get("result", "Pending")
    result_cls = result.lower() if result in ("Win", "Loss") else "pending"
    result_icon = {"Win": "✅ WIN", "Loss": "❌ LOSS", "Pending": "⏳ PENDING"}.get(result, "⏳ PENDING")

    # Score display
    score_str = pick.get("actual_score", "")
    score_html = f' · Score: <strong>{score_str}</strong>' if score_str else ""

    # Edge color
    edge = pick.get("edge", 0)
    edge_cls = "edge-ok" if edge >= MIN_EDGE else "edge-no"

    card_html = f"""
<div class="{card_cls}">
  <div class="rank-badge {'elite-rank' if elite else ''}">#{pick["rank"]}</div>

  <div class="card-league">{pick["league"]}</div>
  <div class="card-teams">{pick["home"]} <span class="card-vs">vs</span> {pick["away"]}</div>
  <div class="card-bet {tier}">⚽ {pick["market"].upper()}</div>

  <div class="conf-row">
    <span class="conf-pct {tier}">{conf:.1f}%</span>
    <span class="tier-chip {tier}">{pick["tier_label"]}</span>
  </div>
  <div class="conf-track">
    <div class="conf-fill {tier}" style="width:{bar_width}%;"></div>
  </div>

  <!-- AI Factor Grid -->
  <div class="ai-grid">
    <div class="ai-factor">
      <span class="ai-factor-val cyan">{poisson_pct:.1f}%</span>
      <div class="ai-factor-lbl">Poisson P(OVR)</div>
    </div>
    <div class="ai-factor">
      <span class="ai-factor-val gold">{pick["xg_total"]:.2f}</span>
      <div class="ai-factor-lbl">xG Total</div>
    </div>
    <div class="ai-factor">
      <span class="ai-factor-val">{pick["home_over"]:.0f} / {pick["away_over"]:.0f}%</span>
      <div class="ai-factor-lbl">Venue OVR%</div>
    </div>
    <div class="ai-factor">
      <span class="ai-factor-val purple">{pick["home_btts"]:.0f} / {pick["away_btts"]:.0f}%</span>
      <div class="ai-factor-lbl">BTTS%</div>
    </div>
    <div class="ai-factor">
      <span class="ai-factor-val">{home_form_str}</span>
      <div class="ai-factor-lbl">Home Form</div>
    </div>
    <div class="ai-factor">
      <span class="ai-factor-val">{away_form_str}</span>
      <div class="ai-factor-lbl">Away Form</div>
    </div>
  </div>

  <!-- v3.0 Kelly Criterion Section -->
  <div class="kelly-section">
    <div class="kelly-title">💸 Kelly Criterion Staking</div>
    <div class="kelly-row">
      <div class="kelly-item">
        <span class="kelly-val">{pick['odds']:.2f}</span>
        <div class="kelly-lbl">Odds</div>
      </div>
      <div class="kelly-item">
        <span class="kelly-val">{pick['implied_prob']:.1f}%</span>
        <div class="kelly-lbl">Implied Prob</div>
      </div>
      <div class="kelly-item">
        <span class="kelly-val {edge_cls}">{edge:+.1f}%</span>
        <div class="kelly-lbl">Edge</div>
      </div>
      <div class="kelly-item">
        <span class="kelly-val">{pick['kelly_pct']:.2f}%</span>
        <div class="kelly-lbl">Kelly %</div>
      </div>
      <div class="kelly-item">
        <span class="kelly-val stake">{pick['stake_amount']:.2f}</span>
        <div class="kelly-lbl">Stake (units)</div>
      </div>
    </div>
  </div>

  <div class="pills-row">
    <span class="pill pill-time">{pick["kickoff_cat"]}</span>
    <span class="pill pill-xg">xG: {pick["xg_home"]:.2f} + {pick["xg_away"]:.2f}</span>
    <span class="pill pill-games">{pick["home_n"]}+{pick["away_n"]} games analysed</span>
    {h2h_html}
    {streak_html}
  </div>

  <div class="card-reason">{pick["reasoning"]}</div>

  <!-- Result badge -->
  <div>
    <span class="result-badge result-{result_cls}">{result_icon}{score_html}</span>
  </div>
</div>
"""
    st.markdown(card_html, unsafe_allow_html=True)
    st.iframe(countdown_html(pick["kickoff_utc"], pick_id), height=28)


# ═════════════════════════════════════════════════════════════════
#  MAIN APP
# ═════════════════════════════════════════════════════════════════

def main():
    # ── Auto-refresh every 60 seconds ────────────────────────
    # Increment a session counter so pick cards get stable IDs across refreshes
    if "scan_count" not in st.session_state:
        st.session_state.scan_count = 0
    st.session_state.scan_count += 1
    count = st.session_state.scan_count

    # Try streamlit-autorefresh first; fall back to a zero-height JS iframe
    try:
        from streamlit_autorefresh import st_autorefresh
        count = st_autorefresh(interval=60_000, key="zeus_refresh_60s")
    except ImportError:
        # Native JS reload — works on Streamlit Cloud without extra packages
        st.iframe(
            """<script>
            (function(){
              var t=60;
              function tick(){
                if(t<=0){window.parent.location.reload();return;}
                t--;setTimeout(tick,1000);
              }
              tick();
            })();
            </script>""",
            height=0,
        )

    # ── Sidebar — Settings & Bankroll ────────────────────────
    with st.sidebar:
        st.markdown("""
<div style="font-family:'Bebas Neue',cursive;font-size:1.8rem;color:#39ff14;
            letter-spacing:6px;text-align:center;margin-bottom:8px;">
  ⚽ ZEUS v3.0
</div>
<div style="font-family:'Barlow Condensed',sans-serif;font-size:0.7rem;
            color:#587a58;letter-spacing:2px;text-align:center;margin-bottom:18px;">
  SETTINGS & BANKROLL
</div>
""", unsafe_allow_html=True)

        st.markdown("**💰 Bankroll**")
        starting_bankroll = st.number_input(
            "Starting Bankroll (units)",
            min_value=1.0, max_value=1_000_000.0,
            value=100.0, step=10.0,
            help="Your total betting bankroll in units (e.g. 100 = 100 units or $100)"
        )

        st.markdown("**📈 Odds Settings**")
        odds = st.number_input(
            "Over 2.5 Odds (decimal)",
            min_value=1.01, max_value=10.0,
            value=DEFAULT_ODDS, step=0.05, format="%.2f",
            help="The decimal bookmaker odds you can get for Over 2.5 goals"
        )

        # Calculate current bankroll from settled profits
        current_bankroll = get_current_bankroll(starting_bankroll)
        implied_prob = round(1.0 / odds * 100, 2) if odds > 1.0 else 100.0

        st.divider()
        st.markdown("**📊 Bankroll Status**")

        profit_to_date = round(current_bankroll - starting_bankroll, 2)
        roi_pct = round((profit_to_date / starting_bankroll) * 100, 1) if starting_bankroll > 0 else 0.0
        profit_sign = "+" if profit_to_date >= 0 else ""
        profit_color = "#39ff14" if profit_to_date >= 0 else "#ff1744"

        st.markdown(f"""
<div style="text-align:center;padding:10px;background:rgba(57,255,20,0.04);
            border:1px solid rgba(57,255,20,0.12);border-radius:10px;margin-bottom:8px;">
  <div style="font-family:'Bebas Neue',cursive;font-size:2rem;color:#39ff14;">{current_bankroll:.2f}</div>
  <div style="font-family:'Barlow Condensed',sans-serif;font-size:0.68rem;color:#587a58;">CURRENT BANKROLL</div>
</div>
<div style="text-align:center;padding:8px;background:rgba(0,229,255,0.04);
            border:1px solid rgba(0,229,255,0.12);border-radius:10px;">
  <div style="font-family:'Bebas Neue',cursive;font-size:1.4rem;color:{profit_color};">{profit_sign}{profit_to_date:.2f}</div>
  <div style="font-family:'Barlow Condensed',sans-serif;font-size:0.65rem;color:#587a58;">P&L ({profit_sign}{roi_pct}% ROI)</div>
</div>
""", unsafe_allow_html=True)

        st.divider()
        st.markdown(f"""
<div style="font-family:'Barlow Condensed',sans-serif;font-size:0.7rem;color:#587a58;letter-spacing:1px;">
📌 Implied Prob @ {odds:.2f} odds: <strong style="color:#00e5ff;">{implied_prob:.1f}%</strong><br>
📌 Min Edge Required: <strong style="color:#39ff14;">{MIN_EDGE:.0f}%</strong><br>
📌 Max Kelly Stake: <strong style="color:#ffb300;">{MAX_KELLY_PCT:.0f}% of bankroll</strong><br>
📌 Min Confidence: <strong style="color:#39ff14;">{MIN_CONFIDENCE:.0f}%</strong>
</div>
""", unsafe_allow_html=True)

    # ── Hero ──────────────────────────────────────────────────
    st.markdown("""
<div class="zeus-hero">
  <span class="zeus-logo">⚽ ZEUS</span>
  <div class="zeus-tagline">Neural Football Intelligence · Kelly Criterion · Auto Results · 51 Leagues</div>
  <div class="zeus-version">v3.0 · Poisson · Venue Splits · H2H · CSV Storage · Profit Tracker</div>
  <div class="zeus-bar"></div>
</div>
""", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────
    tab_picks, tab_results, tab_dashboard, tab_about = st.tabs([
        "🎯 Top Picks",
        "🏆 Results",
        "📊 Dashboard",
        "🌍 System Info",
    ])

    # ══════════════════════════════════════════════════════════
    #  TAB 1 — TOP PICKS
    # ══════════════════════════════════════════════════════════
    with tab_picks:
        now_cat = (now_utc() + CAT_OFFSET).strftime("%d %b %Y · %H:%M CAT")
        st.caption(
            f"🕐 {now_cat}  ·  Scanning games in the next {WINDOW_HOURS}h  ·  "
            f"Auto-refresh every 60s  ·  Scan #{count if count else '—'}"
        )

        with st.spinner(""):
            st.markdown('<div class="scan-line">⚡ ZEUS NEURAL ENGINE SCANNING 51 LEAGUES ⚡</div>',
                        unsafe_allow_html=True)
            picks, leagues_hit, games_eval, data_pts = scan_all_leagues(odds, current_bankroll)

        elite_cnt  = sum(1 for p in picks if p["tier"] == "elite")
        strong_cnt = sum(1 for p in picks if p["tier"] == "strong")

        # Top metrics row
        st.markdown(f"""
<div class="metrics-row">
  <div class="metric-box">
    <span class="metric-val">{len(picks)}</span>
    <div class="metric-lbl">Value Picks</div>
  </div>
  <div class="metric-box">
    <span class="metric-val gold">{elite_cnt}</span>
    <div class="metric-lbl">🔥 Elite</div>
  </div>
  <div class="metric-box">
    <span class="metric-val">{strong_cnt}</span>
    <div class="metric-lbl">⚡ Strong</div>
  </div>
  <div class="metric-box">
    <span class="metric-val">{leagues_hit}</span>
    <div class="metric-lbl">Leagues Hit</div>
  </div>
  <div class="metric-box">
    <span class="metric-val">{games_eval}</span>
    <div class="metric-lbl">Games Evaluated</div>
  </div>
  <div class="metric-box">
    <span class="metric-val cyan">{data_pts:,}</span>
    <div class="metric-lbl">Data Points</div>
  </div>
</div>
""", unsafe_allow_html=True)

        st.markdown("---")

        if not picks:
            st.markdown("""
<div class="no-picks">
  <span class="no-picks-icon">⏳</span>
  No games pass all quality gates right now.<br>
  Edge ≥ 5% + Confidence ≥ 55% + Positive Kelly required.<br>
  ZEUS prefers fewer, higher-quality bets. Check back soon.
</div>
""", unsafe_allow_html=True)
        else:
            col_a, col_b, col_c = st.columns(3)
            col_a.markdown(
                '<span style="font-family:Barlow Condensed;color:#ffb300;font-size:0.85rem;">'
                '🔥 ELITE ≥72% — Exceptional multi-model edge</span>', unsafe_allow_html=True)
            col_b.markdown(
                '<span style="font-family:Barlow Condensed;color:#39ff14;font-size:0.85rem;">'
                '⚡ STRONG 60–71% — Clear Poisson + historical signal</span>', unsafe_allow_html=True)
            col_c.markdown(
                '<span style="font-family:Barlow Condensed;color:#69ff47;font-size:0.85rem;">'
                '✅ CONFIDENT 55–59% — Positive xG + edge confirmed</span>', unsafe_allow_html=True)
            st.markdown("---")

            for pick in picks:
                render_pick_card(pick)

    # ══════════════════════════════════════════════════════════
    #  TAB 2 — RESULTS & AUTO UPDATE
    # ══════════════════════════════════════════════════════════
    with tab_results:
        st.subheader("🏆 Results — Bet History & Auto Update")

        # ── Auto Update Button ────────────────────────────────
        col_btn, col_info = st.columns([1, 3])
        with col_btn:
            if st.button("📡 Auto Update Results", type="primary", use_container_width=True):
                with st.spinner("Fetching results from ESPN API..."):
                    newly_graded = fetch_match_results()
                if newly_graded:
                    st.toast(f"✅ Updated {newly_graded} bet(s) with results!", icon="⚽")
                    st.success(f"✅ **{newly_graded} bet(s) updated!** Results fetched from ESPN API.")
                else:
                    st.info("ℹ️ No new results available. Matches must finish before grading (check back 100+ mins after kickoff).")
        with col_info:
            st.caption(
                "Fetches finished match results from the ESPN API, matches them with your saved picks "
                "by team name + date, calculates Win/Loss, updates profit/loss in the CSV automatically."
            )

        st.divider()

        # ── Load and display CSV ──────────────────────────────
        df = load_bets_csv()

        if df.empty:
            st.info("No bets logged yet — visit 🎯 Top Picks to generate predictions.")
        else:
            # Convert numeric columns safely
            df["confidence"]   = pd.to_numeric(df["confidence"],   errors="coerce").fillna(0)
            df["edge"]         = pd.to_numeric(df["edge"],         errors="coerce").fillna(0)
            df["stake_amount"] = pd.to_numeric(df["stake_amount"], errors="coerce").fillna(0)
            df["profit"]       = pd.to_numeric(df["profit"],       errors="coerce").fillna(0)
            df["kelly_pct"]    = pd.to_numeric(df["kelly_pct"],    errors="coerce").fillna(0)

            won  = df[df["result"] == "Win"]
            lost = df[df["result"] == "Loss"]
            pend = df[df["result"] == "Pending"]
            tot  = len(won) + len(lost)
            wr   = f"{len(won)/tot*100:.1f}%" if tot > 0 else "—"
            total_profit = df[df["result"].isin(["Win", "Loss"])]["profit"].sum()

            # Summary metrics
            m1, m2, m3, m4, m5, m6 = st.columns(6)
            m1.metric("✅ Won",      len(won))
            m2.metric("❌ Lost",     len(lost))
            m3.metric("⏳ Pending",  len(pend))
            m4.metric("Graded",     tot)
            m5.metric("Win Rate",   wr)
            m6.metric("P&L",        f"{'+' if total_profit >= 0 else ''}{total_profit:.2f}")

            st.divider()

            # ── Won ──────────────────────────────────────────
            st.markdown("### ✅ Winning Bets")
            if won.empty:
                st.info("No winning bets graded yet.")
            else:
                for _, r in won.iterrows():
                    score_txt = f" · Score: {r['actual_score']}" if str(r.get("actual_score","")) not in ("", "nan") else ""
                    st.markdown(
                        f"⚽ **{r['match']}** · {r['league']} · **{r['market']}** @ {r['odds']:.2f} · "
                        f"Stake: **{r['stake_amount']:.2f}** · Edge: **{r['edge']:.1f}%** · "
                        f"Conf: **{r['confidence']:.1f}%**{score_txt} · "
                        f"<span style='color:#39ff14;font-weight:700;'>WIN ✅ +{r['profit']:.2f}</span>",
                        unsafe_allow_html=True
                    )
                    st.divider()

            # ── Lost ──────────────────────────────────────────
            st.markdown("### ❌ Losing Bets")
            if lost.empty:
                st.info("No losing bets graded yet.")
            else:
                for _, r in lost.iterrows():
                    score_txt = f" · Score: {r['actual_score']}" if str(r.get("actual_score","")) not in ("", "nan") else ""
                    st.markdown(
                        f"⚽ **{r['match']}** · {r['league']} · **{r['market']}** @ {r['odds']:.2f} · "
                        f"Stake: **{r['stake_amount']:.2f}** · Edge: **{r['edge']:.1f}%** · "
                        f"Conf: **{r['confidence']:.1f}%**{score_txt} · "
                        f"<span style='color:#ff1744;font-weight:700;'>LOSS ❌ {r['profit']:.2f}</span>",
                        unsafe_allow_html=True
                    )
                    st.divider()

            # ── Pending ───────────────────────────────────────
            if not pend.empty:
                with st.expander(f"⏳ Pending — {len(pend)} bets awaiting results"):
                    display_cols = ["match", "league", "market", "odds", "confidence",
                                    "edge", "kelly_pct", "stake_amount", "kickoff_utc"]
                    pend_display = pend[display_cols].copy()
                    pend_display.columns = ["Match", "League", "Market", "Odds", "Confidence%",
                                             "Edge%", "Kelly%", "Stake", "Kickoff UTC"]
                    st.dataframe(pend_display, hide_index=True, width='stretch')

            # ── Download CSV ──────────────────────────────────
            st.divider()
            st.markdown("**💾 Export Bet History**")
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Bets CSV",
                data=csv_bytes,
                file_name="zeus_bets.csv",
                mime="text/csv",
                use_container_width=True
            )

    # ══════════════════════════════════════════════════════════
    #  TAB 3 — DASHBOARD (Profit Tracking)
    # ══════════════════════════════════════════════════════════
    with tab_dashboard:
        st.subheader("📊 Dashboard — Profit & Bankroll Tracker")

        df = load_bets_csv()

        if df.empty:
            st.info("No bets logged yet. Visit 🎯 Top Picks and then use 📡 Auto Update Results.")
        else:
            df["confidence"]   = pd.to_numeric(df["confidence"],   errors="coerce").fillna(0)
            df["edge"]         = pd.to_numeric(df["edge"],         errors="coerce").fillna(0)
            df["stake_amount"] = pd.to_numeric(df["stake_amount"], errors="coerce").fillna(0)
            df["kelly_pct"]    = pd.to_numeric(df["kelly_pct"],    errors="coerce").fillna(0)
            df["profit"]       = pd.to_numeric(df["profit"],       errors="coerce").fillna(0)

            settled = df[df["result"].isin(["Win", "Loss"])].copy()
            won     = df[df["result"] == "Win"]
            lost    = df[df["result"] == "Loss"]
            pend    = df[df["result"] == "Pending"]
            tot     = len(won) + len(lost)

            total_profit    = settled["profit"].sum()
            total_staked    = settled["stake_amount"].sum()
            roi             = (total_profit / total_staked * 100) if total_staked > 0 else 0.0
            win_rate        = (len(won) / tot * 100) if tot > 0 else 0.0
            avg_kelly       = df["kelly_pct"].mean() if not df.empty else 0.0
            avg_edge        = df["edge"].mean() if not df.empty else 0.0
            avg_stake       = df["stake_amount"].mean() if not df.empty else 0.0

            # ── Key Metrics ───────────────────────────────────
            st.markdown("#### 💰 Key Performance Metrics")
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Current Bankroll",  f"{current_bankroll:.2f}",
                       delta=f"{total_profit:+.2f}" if tot > 0 else None)
            c2.metric("Total P&L",         f"{total_profit:+.2f}")
            c3.metric("ROI",               f"{roi:+.1f}%")
            c4.metric("Win Rate",          f"{win_rate:.1f}%" if tot > 0 else "—")
            c5.metric("Avg Kelly Stake",   f"{avg_stake:.2f}" if avg_stake else "—")

            st.markdown(f"""
<div class="metrics-row" style="margin-top:14px;">
  <div class="metric-box">
    <span class="metric-val">{len(df)}</span>
    <div class="metric-lbl">Total Bets Logged</div>
  </div>
  <div class="metric-box">
    <span class="metric-val">{tot}</span>
    <div class="metric-lbl">Bets Settled</div>
  </div>
  <div class="metric-box">
    <span class="metric-val gold">{len(pend)}</span>
    <div class="metric-lbl">Pending</div>
  </div>
  <div class="metric-box">
    <span class="metric-val cyan">{avg_kelly:.2f}%</span>
    <div class="metric-lbl">Avg Kelly %</div>
  </div>
  <div class="metric-box">
    <span class="metric-val">{avg_edge:.1f}%</span>
    <div class="metric-lbl">Avg Edge %</div>
  </div>
  <div class="metric-box">
    <span class="metric-val {'gold' if total_staked>0 else ''}">{total_staked:.2f}</span>
    <div class="metric-lbl">Total Staked</div>
  </div>
</div>
""", unsafe_allow_html=True)

            st.divider()

            # ── Bankroll Growth Chart ─────────────────────────
            if not settled.empty:
                st.markdown("#### 📈 Bankroll Growth Over Time")
                try:
                    settled_sorted = settled.sort_values("logged_at")
                    settled_sorted["cumulative_profit"] = settled_sorted["profit"].cumsum()
                    settled_sorted["bankroll_curve"]    = starting_bankroll + settled_sorted["cumulative_profit"]

                    chart_df = settled_sorted[["logged_at", "bankroll_curve"]].copy()
                    chart_df.columns = ["Date", "Bankroll"]
                    chart_df = chart_df.set_index("Date")
                    st.line_chart(chart_df, color="#39ff14")
                except Exception as e:
                    st.caption(f"Chart unavailable: {e}")

                st.divider()

                # ── Profit Per Bet ────────────────────────────
                st.markdown("#### 💹 Profit Per Bet")
                try:
                    profit_df = settled_sorted[["match", "profit"]].copy()
                    profit_df.columns = ["Match", "Profit"]
                    profit_df = profit_df.set_index("Match")
                    st.bar_chart(profit_df, color="#ffb300")
                except Exception:
                    pass

                st.divider()

                # ── Detailed Settled History ──────────────────
                st.markdown("#### 📋 Settled Bet History")
                show_cols = ["match", "league", "market", "odds", "confidence",
                             "edge", "kelly_pct", "stake_amount", "actual_score", "result", "profit"]
                settled_display = settled_sorted[show_cols].copy()
                settled_display.columns = ["Match", "League", "Market", "Odds", "Conf%",
                                            "Edge%", "Kelly%", "Stake", "Score", "Result", "P&L"]
                # Colour Result column
                st.dataframe(
                    settled_display,
                    hide_index=True,
                    width='stretch'
                )
            else:
                st.info("No settled bets yet. Click **📡 Auto Update Results** in the Results tab after matches finish.")

    # ══════════════════════════════════════════════════════════
    #  TAB 4 — SYSTEM INFO
    # ══════════════════════════════════════════════════════════
    with tab_about:
        st.subheader("🌍 ZEUS Neural System — Model Architecture v3.0")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
**Prediction Engine — v3.0**

ZEUS uses a multi-factor neural weighting system combining:

- **Bivariate Poisson Model** — P(OVER 2.5) via independent home/away Poisson distributions calibrated to venue-split xG
- **Dixon-Coles xG** — Expected goals using attacking strength vs defensive weakness with home/away advantage
- **Venue Split Statistics** — Separate home-at-home and away-away performance metrics
- **H2H Analysis** — Head-to-head OVER 2.5 rate extracted from schedule histories
- **Form Momentum** — Detects scoring trend in recent 3/5 game windows
- **OVER Streak Detection** — Flags teams on active OVER streaks

**v3.0 Additions**
- **Kelly Criterion Staking** — Half-Kelly, capped at 5% bankroll
- **Edge Filtering** — Only bets with ≥5% edge vs bookmaker
- **Auto Result Fetching** — ESPN API match score lookup
- **CSV Storage** — Persistent bet log with profit tracking
- **Profit Dashboard** — Bankroll curve and ROI tracking
""")
        with col2:
            st.markdown("**Confidence Formula Weights**")
            weights = {
                "Poisson P(OVER 2.5)":         35,
                "Venue-Split Historical Rate":  25,
                "xG Normalised Score":          20,
                "BTTS Rate":                    10,
                "Form Momentum":                 5,
                "H2H OVER Rate":                 5,
            }
            for label, w in weights.items():
                st.markdown(f"**{w}%** — {label}")

            st.markdown("")
            st.markdown("**Tier Thresholds**")
            st.markdown("🔥 **ELITE** — ≥ 72% composite confidence")
            st.markdown("⚡ **STRONG** — 60–71%")
            st.markdown("✅ **CONFIDENT** — 55–59%")
            st.markdown("")
            st.markdown("**Quality Gates (all must pass)**")
            st.markdown(f"✓ xG Total > {OVER_LINE}")
            st.markdown(f"✓ Confidence ≥ {MIN_CONFIDENCE}%")
            st.markdown(f"✓ Edge ≥ {MIN_EDGE}%")
            st.markdown(f"✓ Kelly > 0 (positive expected value)")

        st.divider()
        st.markdown("**Kelly Criterion Formula**")
        st.code("""
b = odds - 1          # Net profit per unit
p = confidence / 100  # Model probability
q = 1 - p             # Loss probability

kelly     = (b * p - q) / b    # Full Kelly
half_kelly = kelly / 2          # Half-Kelly (safety)
stake     = min(half_kelly, 0.05) * bankroll  # Capped at 5%

if kelly <= 0:
    stake = 0  # NO BET — negative expected value
""", language="python")

        st.divider()
        st.subheader("Leagues Monitored")
        league_data = [
            {"Flag": flag, "League": lname, "Region": lid.split(".")[0].upper(), "ESPN ID": lid}
            for lid, lname, flag in LEAGUES
        ]
        st.dataframe(pd.DataFrame(league_data), hide_index=True, width='stretch')

        st.divider()
        st.caption(
            "**Data source:** ESPN Soccer API (free, no key required). "
            "Scoreboard TTL: 5 min · Team schedule TTL: 1 hr · "
            "Picks require ≥5 completed games per team · "
            "Results auto-fetched via 📡 Auto Update button (100+ min after kickoff) · "
            "Bets logged in zeus_bets.csv"
        )


if __name__ == "__main__":
    main()
