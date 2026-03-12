import streamlit as st
import yfinance as yf
import pandas as pd
import datetime

# ─────────────────────────────────────────────
# NSE helpers – nsepython can be flaky, so we
# wrap every call and gracefully degrade.
# ─────────────────────────────────────────────
try:
    from nsepython import nse_quote_meta
    NSE_AVAILABLE = True
except ImportError:
    NSE_AVAILABLE = False


# ──────────────────────────────────────────────────────────────
#  NIFTY 1000 – representative sample covering major sectors
# ──────────────────────────────────────────────────────────────
NIFTY_SYMBOLS = [
    # Banking & Financial
    "HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK", "AXISBANK", "INDUSINDBK",
    "BANKBARODA", "PNB", "IDFCFIRSTB", "FEDERALBNK", "BANDHANBNK",
    "HDFCLIFE", "SBILIFE", "ICICIPRULI", "BAJFINANCE", "BAJAJFINSV",
    "MUTHOOTFIN", "CHOLAFIN", "SHRIRAMFIN", "MANAPPURAM", "LTF",
    # IT & Technology
    "TCS", "INFY", "WIPRO", "HCLTECH", "TECHM", "LTIM", "PERSISTENT",
    "COFORGE", "MPHASIS", "OFSS", "TATAELXSI",
    # Oil, Gas & Energy
    "RELIANCE", "ONGC", "IOC", "BPCL", "GAIL", "NTPC", "POWERGRID",
    "TATAPOWER", "ADANIGREEN", "ADANIPOWER", "NHPC", "SJVN",
    # Automobile
    "MARUTI", "TATAMOTORS", "M&M", "BAJAJ-AUTO", "HEROMOTOCO",
    "EICHERMOT", "ASHOKLEY", "TVSMOTOR", "BALKRISIND",
    # FMCG & Consumer
    "ITC", "HINDUNILVR", "NESTLEIND", "BRITANNIA", "DABUR", "MARICO",
    "GODREJCP", "COLPAL", "TATACONSUM", "VBL", "UBL",
    # Pharma & Healthcare
    "SUNPHARMA", "DRREDDY", "CIPLA", "DIVISLAB", "APOLLOHOSP",
    "FORTIS", "MAXHEALTH", "AUROPHARMA", "BIOCON", "LALPATHLAB",
    # Metals & Mining
    "TATASTEEL", "JSWSTEEL", "HINDALCO", "VEDL", "COALINDIA",
    "NMDC", "NATIONALUM", "SAIL",
    # Infrastructure & Realty
    "LT", "ADANIENT", "ADANIPORTS", "DLF", "GODREJPROP",
    "OBEROIRLTY", "PRESTIGE", "PHOENIXLTD",
    # Telecom & Media
    "BHARTIARTL", "IDEA", "ZEEL", "PVR",
    # Cement & Building
    "ULTRACEMCO", "SHREECEM", "AMBUJACEM", "ACC", "DALBHARAT",
    "RAMCOCEM", "JKCEMENT",
    # Chemicals & Materials
    "PIDILITIND", "ASIANPAINT", "BERGERPAINTS", "SRF", "ATUL",
    "DEEPAKNTR", "PIIND",
    # Diversified / Others
    "TITAN", "HAVELLS", "VOLTAS", "CROMPTON", "BLUESTARLTD",
    "WHIRLPOOIND", "PAGEIND", "TRENT", "DMART", "ZOMATO", "PAYTM",
    "NYKAA", "POLICYBZR", "IRCTC", "INDIANHOTELS",
]


# ──────────────────────────────────────────────────────
#  Custom CSS – Dark Glassmorphism + Premium Aesthetics
# ──────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #0d1b2a 40%, #1b2838 100%);
}

/* ── Header gradient text ── */
h1 {
    background: linear-gradient(135deg, #00d2ff 0%, #7b2ff7 50%, #ff0099 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 900 !important;
    letter-spacing: -0.5px;
}

h2, h3 {
    color: #e0e6ed !important;
    font-weight: 700 !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 20px 24px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

[data-testid="stMetric"]:hover {
    background: rgba(255, 255, 255, 0.08);
    border-color: rgba(0, 210, 255, 0.3);
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(0, 210, 255, 0.15);
}

[data-testid="stMetricLabel"] {
    color: #8899aa !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-size: 0.72rem !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800 !important;
    font-size: 1.8rem !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1117 0%, #161b22 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.06);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    -webkit-text-fill-color: #ffffff !important;
    background: none !important;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.6px;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: scale(1.03);
}

/* ── Text input ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    font-size: 1.05rem !important;
    padding: 14px 18px !important;
    transition: border 0.3s ease;
}

.stTextInput > div > div > input:focus {
    border-color: #00d2ff !important;
    box-shadow: 0 0 20px rgba(0,210,255,0.15) !important;
}

/* ── Alerts ── */
[data-testid="stAlert"] {
    border-radius: 14px !important;
    backdrop-filter: blur(12px);
    border: none !important;
}

/* ── Score card ── */
.score-card {
    text-align: center;
    padding: 32px;
    border-radius: 20px;
    margin: 24px 0;
}
.score-card.strong {
    background: linear-gradient(135deg, rgba(0,200,83,0.12) 0%, rgba(0,230,118,0.06) 100%);
    border: 1px solid rgba(0,200,83,0.3);
}
.score-card.neutral {
    background: linear-gradient(135deg, rgba(255,171,0,0.12) 0%, rgba(255,214,0,0.06) 100%);
    border: 1px solid rgba(255,171,0,0.3);
}
.score-card.avoid {
    background: linear-gradient(135deg, rgba(255,23,68,0.12) 0%, rgba(255,82,82,0.06) 100%);
    border: 1px solid rgba(255,23,68,0.3);
}
.score-number {
    font-size: 4.5rem;
    font-weight: 900;
    line-height: 1;
    margin-bottom: 8px;
}
.score-label {
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 3px;
    opacity: 0.7;
}
.score-verdict {
    font-size: 1.15rem;
    font-weight: 600;
    margin-top: 12px;
}

/* ── Compact action pill buttons ── */
.pill-row { display: flex; gap: 14px; margin: 8px 0 4px; }
.pill-btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 22px;
    border-radius: 50px;
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    border: none;
    text-decoration: none;
    white-space: nowrap;
}
.pill-btn.panic {
    background: linear-gradient(135deg, #ff1744 0%, #d50000 100%);
    color: #fff;
    box-shadow: 0 4px 18px rgba(255,23,68,0.35);
}
.pill-btn.panic:hover {
    transform: translateY(-2px) scale(1.04);
    box-shadow: 0 6px 24px rgba(255,23,68,0.5);
}
.pill-btn.reco {
    background: linear-gradient(135deg, #00d2ff 0%, #7b2ff7 100%);
    color: #fff;
    box-shadow: 0 4px 18px rgba(0,210,255,0.3);
}
.pill-btn.reco:hover {
    transform: translateY(-2px) scale(1.04);
    box-shadow: 0 6px 24px rgba(0,210,255,0.45);
}

/* ── Back button ── */
.back-btn button {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: #aabbcc !important;
}
.back-btn button:hover {
    background: rgba(255,255,255,0.1) !important;
    border-color: rgba(0,210,255,0.3) !important;
    color: #ffffff !important;
}

/* ── Data table ── */
.stDataFrame { border-radius: 14px; overflow: hidden; }

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 3px; }

/* ── Animations ── */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}
.animate-in { animation: fadeUp 0.6s ease-out; }
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.6; }
}
.scanning-pulse { animation: pulse 1.5s ease-in-out infinite; }
</style>
"""


# ─────────────────────────────────────────────
#  Data Fetching – The 5-Metric Brain
# ─────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def fetch_metrics(symbol: str) -> dict:
    ticker = yf.Ticker(f"{symbol}.NS")
    info = ticker.info

    current_price = info.get("currentPrice") or info.get("regularMarketPrice", 0)
    high_52w = info.get("fiftyTwoWeekHigh", 0)
    low_52w = info.get("fiftyTwoWeekLow", 0)
    beta = info.get("beta", None)
    market_cap = info.get("marketCap", 0)
    pe_ratio = info.get("trailingPE", None)
    dividend_yield = info.get("dividendYield", None)
    company_name = info.get("longName") or info.get("shortName") or symbol
    sector = info.get("sector", "N/A")
    industry = info.get("industry", "N/A")

    discount = ((high_52w - current_price) / high_52w) * 100 if high_52w > 0 else 0

    delivery_pct = 0.0
    pledge_pct = 0.0

    if NSE_AVAILABLE:
        try:
            q_meta = nse_quote_meta(symbol)
            delivery_pct = float(
                q_meta.get("securityWiseDP", {}).get("deliveryToTradedQuantity", 0)
            )
        except Exception:
            delivery_pct = 0.0
        try:
            from nsepython import nse_shareholding_pattern
            shp = nse_shareholding_pattern(symbol)
            if isinstance(shp, dict):
                pledge_pct = float(shp.get("promoterDetails", {}).get("pledgedPercentage", 0))
            elif isinstance(shp, list) and len(shp) > 0:
                pledge_pct = float(shp[0].get("pledgedPercentage", 0))
        except Exception:
            pledge_pct = 0.0

    score = 0
    breakdown = []
    if discount > 15:
        score += 25
        breakdown.append(("🏷️ Deep Value Discount", f"{discount:.1f}% off 52W high", True))
    else:
        breakdown.append(("🏷️ Deep Value Discount", f"Only {discount:.1f}% off 52W high", False))

    beta_val = beta if beta is not None else 1.5
    if beta_val < 0.9:
        score += 25
        breakdown.append(("🛡️ Low Volatility", f"Beta = {beta_val:.2f}", True))
    else:
        breakdown.append(("🛡️ Low Volatility", f"Beta = {beta_val:.2f} (high)", False))

    if delivery_pct > 45:
        score += 25
        breakdown.append(("🐋 Whale Accumulation", f"Delivery = {delivery_pct:.1f}%", True))
    else:
        breakdown.append(("🐋 Whale Accumulation", f"Delivery = {delivery_pct:.1f}%", False))

    if pledge_pct == 0:
        score += 25
        breakdown.append(("🔒 Zero Pledge Risk", "No promoter pledging", True))
    else:
        breakdown.append(("🔒 Zero Pledge Risk", f"Pledge = {pledge_pct:.1f}%", False))

    return {
        "symbol": symbol, "company_name": company_name,
        "sector": sector, "industry": industry,
        "current_price": current_price, "high_52w": high_52w, "low_52w": low_52w,
        "discount": round(discount, 2), "beta": beta_val,
        "delivery_pct": delivery_pct, "pledge_pct": pledge_pct,
        "pe_ratio": pe_ratio, "dividend_yield": dividend_yield,
        "market_cap": market_cap, "score": score, "breakdown": breakdown,
    }


@st.cache_data(ttl=600, show_spinner=False)
def fetch_quick_score(symbol: str) -> dict | None:
    try:
        ticker = yf.Ticker(f"{symbol}.NS")
        info = ticker.info
        current_price = info.get("currentPrice") or info.get("regularMarketPrice", 0)
        if current_price == 0:
            return None
        high_52w = info.get("fiftyTwoWeekHigh", 0)
        beta = info.get("beta", None)
        beta_val = beta if beta is not None else 1.5
        market_cap = info.get("marketCap", 0)
        company_name = info.get("longName") or info.get("shortName") or symbol
        sector = info.get("sector", "N/A")
        discount = ((high_52w - current_price) / high_52w) * 100 if high_52w > 0 else 0
        score = 0
        if discount > 15: score += 25
        if beta_val < 0.9: score += 25
        score += 25  # pledge assumed safe in quick scan
        return {
            "Symbol": symbol, "Company": company_name, "Sector": sector,
            "Price (₹)": round(current_price, 2), "52W High (₹)": round(high_52w, 2),
            "Discount %": round(discount, 2), "Beta": round(beta_val, 2),
            "Market Cap": market_cap, "Quick Score": score,
        }
    except Exception:
        return None


def format_market_cap(val):
    if val is None or val == 0: return "N/A"
    cr = val / 1e7
    if cr >= 100000: return f"₹{cr / 100000:.2f} L Cr"
    elif cr >= 1: return f"₹{cr:,.0f} Cr"
    return f"₹{val:,.0f}"


def format_mcap_col(val):
    if val is None or val == 0: return "N/A"
    cr = val / 1e7
    if cr >= 100000: return f"{cr/100000:.1f}L Cr"
    elif cr >= 1000: return f"{cr/1000:.1f}K Cr"
    elif cr >= 1: return f"{cr:.0f} Cr"
    return "N/A"


# ─────────────────────────────────────────────
#  Page Config & Session State
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Quant-AI Stock Engine",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "page" not in st.session_state:
    st.session_state.page = "home"

def go_home():
    st.session_state.page = "home"
def go_panic():
    st.session_state.page = "panic"
def go_recommendations():
    st.session_state.page = "recommendations"


# ══════════════════════════════════════════════
#  PAGE: HOME — Stock Searcher + 2 Action Cards
# ══════════════════════════════════════════════
def render_home():
    # ── Sidebar ──
    with st.sidebar:
        st.markdown("## 🛡️ Control Panel")
        st.markdown("---")
        st.markdown("### 📋 Quick Watch")
        watchlist = ["HDFCBANK", "TCS", "RELIANCE", "INFY", "ICICIBANK",
                     "BHARTIARTL", "ITC", "SBIN", "LT", "ASIANPAINT"]
        selected_quick = st.selectbox(
            "Popular NSE Stocks", options=[""] + watchlist, index=0,
            help="Pick a popular stock to analyse instantly",
        )
        st.markdown("---")
        st.caption(
            f"⏱ Last refresh: {datetime.datetime.now().strftime('%H:%M:%S')}  \n"
            "Data via yfinance & NSE"
        )

    # ── Branding ──
    st.markdown(
        '<div style="text-align:center; margin-bottom:6px;">'
        '<span style="font-size:2.8rem; font-weight:900; letter-spacing:6px;'
        ' color:#ffffff;'
        ' font-family:Inter,sans-serif;">'
        'STOCK-KER</span></div>',
        unsafe_allow_html=True,
    )

    # ── Title ──
    st.markdown("# 🛡️ Quant-AI Stock Engine")
    st.markdown(
        '<p style="color:#667788; margin-top:-12px; font-size:1.05rem;">'
        "Indian-market conviction scorer — powered by Discount, Beta, Delivery & Pledge signals"
        "</p>",
        unsafe_allow_html=True,
    )

    # ── Two Compact Action Buttons ──
    ab1, _, ab2 = st.columns([0.18, 0.64, 0.18])
    with ab1:
        st.button("📊 Top Recommendations", key="home_reco",
                  use_container_width=True, on_click=go_recommendations)
    with ab2:
        st.button("🚨 Panic Sell", key="home_panic", type="primary",
                  use_container_width=True, on_click=go_panic)

    st.markdown("---")

    # ── Stock Search Input ──
    symbol_input = st.text_input(
        "Enter NSE Symbol",
        value=selected_quick,
        placeholder="e.g. HDFCBANK, TCS, RELIANCE …",
        help="Type any NSE-listed stock symbol and press Enter",
    )
    symbol = symbol_input.strip().upper()

    # ── Analysis ──
    if symbol:
        with st.spinner(f"Crunching data for **{symbol}** …"):
            try:
                m = fetch_metrics(symbol)
            except Exception as e:
                st.error(f"❌ Could not fetch data for **{symbol}**. Error: `{e}`")
                st.stop()

        if m["current_price"] == 0:
            st.error(f"❌ No price data found for **{symbol}**. Check the symbol.")
            st.stop()

        # Company header
        st.markdown("---")
        head1, head2 = st.columns([3, 1])
        with head1:
            st.markdown(f"## {m['company_name']}")
            st.caption(f"{m['sector']}  ·  {m['industry']}")
        with head2:
            st.markdown(
                f"<div style='text-align:right; padding-top:8px;'>"
                f"<span style='font-size:2.2rem; font-weight:900; color:#fff;'>"
                f"₹{m['current_price']:,.2f}</span><br>"
                f"<span style='color:#667788; font-size:0.85rem;'>Current Price</span>"
                f"</div>", unsafe_allow_html=True,
            )

        st.markdown("")

        # 4 Core Metrics
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Discount from 52W High", f"{m['discount']}%",
                  delta=f"-{m['discount']}%" if m['discount'] > 0 else "At high",
                  delta_color="inverse")
        c2.metric("Beta (Stability)", f"{m['beta']:.2f}",
                  delta="Low ✓" if m['beta'] < 0.9 else "High ✗",
                  delta_color="normal" if m['beta'] < 0.9 else "inverse")
        c3.metric("Delivery %", f"{m['delivery_pct']:.1f}%",
                  delta="Strong ✓" if m['delivery_pct'] > 45 else "Weak",
                  delta_color="normal" if m['delivery_pct'] > 45 else "inverse")
        c4.metric("Pledge %", f"{m['pledge_pct']:.1f}%",
                  delta="Safe ✓" if m['pledge_pct'] == 0 else "Risky ✗",
                  delta_color="normal" if m['pledge_pct'] == 0 else "inverse")

        st.markdown("")

        # Extra info row
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("52W High", f"₹{m['high_52w']:,.2f}" if m['high_52w'] else "N/A")
        e2.metric("52W Low", f"₹{m['low_52w']:,.2f}" if m['low_52w'] else "N/A")
        e3.metric("P/E Ratio", f"{m['pe_ratio']:.2f}" if m['pe_ratio'] else "N/A")
        e4.metric("Market Cap", format_market_cap(m['market_cap']))

        st.markdown("")

        # Conviction Score
        score = m["score"]
        if score >= 75:
            css_class, color = "strong", "#00c853"
            verdict = "🔥 STRONG RECOMMENDATION — High stability with deep value."
        elif score >= 50:
            css_class, color = "neutral", "#ffab00"
            verdict = "⚖️ NEUTRAL — Decent fundamentals, consider waiting for a better entry."
        else:
            css_class, color = "avoid", "#ff1744"
            verdict = "🚫 AVOID — Either overpriced or carries a high-risk profile."

        st.markdown(
            f"""
            <div class="score-card {css_class} animate-in">
                <div class="score-label" style="color:{color};">Conviction Score</div>
                <div class="score-number" style="color:{color};">{score}<span style="font-size:1.5rem;">/100</span></div>
                <div class="score-verdict" style="color:{color};">{verdict}</div>
            </div>
            """, unsafe_allow_html=True,
        )

        # Score Breakdown
        st.markdown("### 📊 Score Breakdown")
        for label, detail, passed in m["breakdown"]:
            icon = "✅" if passed else "❌"
            pts = "**+25**" if passed else "+0"
            st.markdown(f"{icon}  {label} — {detail}  ({pts})")

        st.markdown("---")

        # Price History
        st.markdown("### 📈 Price History (1 Year)")
        try:
            hist = yf.Ticker(f"{symbol}.NS").history(period="1y")
            if not hist.empty:
                st.area_chart(hist["Close"], use_container_width=True, color="#00d2ff")
            else:
                st.info("No historical price data available.")
        except Exception:
            st.info("Could not load price history chart.")

    else:
        # Empty state
        st.markdown("")
        st.markdown(
            """
            <div style="text-align:center; padding:50px 20px;">
                <div style="font-size:3rem; margin-bottom:12px;">🔎</div>
                <div style="font-size:1.1rem; color:#8899aa; font-weight:500;">
                    Enter an NSE symbol above or pick one from the sidebar to begin analysis.
                </div>
                <div style="font-size:0.85rem; color:#556677; margin-top:8px;">
                    Powered by 5-metric conviction scoring: Discount · Beta · Delivery · Pledge
                </div>
            </div>
            """, unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════
#  PAGE: PANIC SELL (Placeholder)
# ══════════════════════════════════════════════
def render_panic():
    st.markdown('<div class="back-btn">', unsafe_allow_html=True)
    st.button("← Back to Home", key="panic_back", on_click=go_home)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("# 🚨 Panic Sell")
    st.markdown(
        '<p style="color:#ff5252; margin-top:-12px; font-size:1.05rem;">'
        "Emergency position exit — connect your broker to activate"
        "</p>", unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown(
        """
        <div style="text-align:center; padding:60px 20px;" class="animate-in">
            <div style="font-size:6rem; margin-bottom:24px;">🔒</div>
            <div style="font-size:1.6rem; color:#ff5252; font-weight:700; margin-bottom:16px;">
                Broker Not Connected
            </div>
            <div style="font-size:1rem; color:#7788aa; max-width:500px; margin:0 auto; line-height:1.7;">
                To enable Panic Sell, connect your broker account
                (Zerodha Kite, Groww, Angel One, or any supported API).
                <br><br>
                Once connected, this button will instantly exit all open
                positions across your portfolio.
            </div>
        </div>
        """, unsafe_allow_html=True,
    )

    st.markdown("")
    st.markdown("### 🔌 Supported Brokers (Coming Soon)")
    b1, b2, b3, b4 = st.columns(4)
    for col, (name, dot) in zip(
        [b1, b2, b3, b4],
        [("Zerodha Kite", "🟢"), ("Groww", "🟡"), ("Angel One", "🔵"), ("Upstox", "🟣")]
    ):
        col.markdown(
            f"""
            <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);
                        border-radius:14px; padding:24px; text-align:center;">
                <div style="font-size:1.5rem; margin-bottom:8px;">{dot}</div>
                <div style="color:#aabbcc; font-weight:600; font-size:0.9rem;">{name}</div>
                <div style="color:#556677; font-size:0.75rem; margin-top:4px;">Not connected</div>
            </div>
            """, unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════
#  PAGE: TOP RECOMMENDATIONS (NIFTY 1000 Scan)
# ══════════════════════════════════════════════
def render_recommendations():
    st.markdown('<div class="back-btn">', unsafe_allow_html=True)
    st.button("← Back to Home", key="reco_back", on_click=go_home)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("# 📊 Top Recommendations")
    st.markdown(
        '<p style="color:#667788; margin-top:-12px; font-size:1.05rem;">'
        "Scanning NIFTY 1000 universe — ranked by conviction score"
        "</p>", unsafe_allow_html=True,
    )
    st.markdown("---")

    # Scan controls
    ctrl1, ctrl2, ctrl3 = st.columns(3)
    with ctrl1:
        scan_count = st.selectbox("Stocks to Scan",
                                  [20, 40, 60, 80, 100, len(NIFTY_SYMBOLS)], index=1)
    with ctrl2:
        min_score = st.selectbox("Minimum Score", [0, 25, 50, 75], index=1)
    with ctrl3:
        sort_by = st.selectbox("Sort By", ["Quick Score", "Discount %", "Beta", "Price (₹)"], index=0)

    scan_btn = st.button("🔍  Start Scan", type="primary", use_container_width=True)

    if scan_btn:
        symbols_to_scan = NIFTY_SYMBOLS[:scan_count]
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, sym in enumerate(symbols_to_scan):
            status_text.markdown(
                f'<p class="scanning-pulse" style="color:#00d2ff; font-size:0.9rem;">'
                f"Scanning {sym} … ({i+1}/{len(symbols_to_scan)})</p>",
                unsafe_allow_html=True,
            )
            progress_bar.progress((i + 1) / len(symbols_to_scan))
            data = fetch_quick_score(sym)
            if data and data["Quick Score"] >= min_score:
                results.append(data)

        progress_bar.empty()
        status_text.empty()

        if not results:
            st.warning("No stocks matched the criteria. Try lowering the minimum score.")
            return

        df = pd.DataFrame(results)
        ascending = True if sort_by == "Beta" else False
        df = df.sort_values(by=sort_by, ascending=ascending).reset_index(drop=True)
        df.index += 1
        df["Market Cap"] = df["Market Cap"].apply(format_mcap_col)

        # Summary stats
        st.markdown("")
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Stocks Scanned", len(symbols_to_scan))
        s2.metric("Matches Found", len(results))
        avg_score = sum(r["Quick Score"] for r in results) / len(results)
        s3.metric("Avg Score", f"{avg_score:.0f}/100")
        strong = len([r for r in results if r["Quick Score"] >= 75])
        s4.metric("Strong Picks", f"{strong} 🔥")

        st.markdown("")
        st.markdown("### 🏆 Ranked Results")
        st.dataframe(
            df[["Symbol", "Company", "Sector", "Price (₹)",
                "Discount %", "Beta", "Market Cap", "Quick Score"]],
            use_container_width=True,
            height=min(len(df) * 38 + 40, 600),
            column_config={
                "Quick Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%d"),
                "Discount %": st.column_config.NumberColumn(format="%.1f%%"),
                "Beta": st.column_config.NumberColumn(format="%.2f"),
                "Price (₹)": st.column_config.NumberColumn(format="₹%.2f"),
            },
        )
    else:
        st.markdown("")
        st.markdown(
            f"""
            <div style="text-align:center; padding:60px 20px;" class="animate-in">
                <div style="font-size:4rem; margin-bottom:16px;">🔍</div>
                <div style="font-size:1.2rem; color:#8899aa; font-weight:500;">
                    Configure your scan above and hit <strong>Start Scan</strong>
                </div>
                <div style="font-size:0.85rem; color:#556677; margin-top:12px;">
                    Scans up to {len(NIFTY_SYMBOLS)} stocks from the NIFTY 1000 universe
                </div>
            </div>
            """, unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────
#  ROUTER
# ─────────────────────────────────────────────
page = st.session_state.page

if page == "home":
    render_home()
elif page == "panic":
    render_panic()
elif page == "recommendations":
    render_recommendations()
else:
    render_home()
