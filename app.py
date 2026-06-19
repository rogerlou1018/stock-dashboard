import streamlit as st
import pandas as pd
import yfinance as yf
import requests
from FinMind.data import DataLoader
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import ta
import xml.etree.ElementTree as ET

# ─────────────────────────────────────────────
# 頁面基本設定
# ─────────────────────────────────────────────
st.set_page_config(
    layout="wide",
    page_title="智慧股票看板",
    page_icon="📊",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# 全域 CSS：暗黑科技感 + 手機響應式
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0A0E17 0%, #0D1421 50%, #0A1628 100%);
    color: #C9D1D9;
}
/* 隱藏預設 Streamlit header */
header[data-testid="stHeader"] { background: transparent; }

/* 頂部導覽列 */
.top-nav {
    background: rgba(13,20,33,0.95);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(48,212,191,0.2);
    padding: 12px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
    border-radius: 0 0 12px 12px;
}
.nav-logo {
    font-size: 1.3rem;
    font-weight: 700;
    background: linear-gradient(90deg, #30D4BF, #3B82F6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.nav-time {
    font-size: 0.75rem;
    color: #6B7280;
}

/* 情緒指數橫幅 */
.sentiment-bar {
    background: linear-gradient(90deg, rgba(30,41,59,0.8), rgba(15,23,42,0.8));
    border: 1px solid rgba(48,212,191,0.15);
    border-radius: 12px;
    padding: 14px 20px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 16px;
}
.vix-badge {
    font-size: 2.2rem;
    font-weight: 700;
    color: #30D4BF;
    line-height: 1;
}
.vix-label {
    font-size: 0.7rem;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.vix-desc {
    font-size: 0.85rem;
    color: #C9D1D9;
}

/* 匯率卡片 */
.fx-card {
    background: rgba(22,33,62,0.7);
    border: 1px solid rgba(59,130,246,0.2);
    border-radius: 10px;
    padding: 12px 16px;
    text-align: center;
    transition: all 0.25s ease;
}
.fx-card:hover {
    border-color: rgba(48,212,191,0.5);
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(48,212,191,0.1);
}
.fx-pair { font-size: 0.7rem; color: #6B7280; letter-spacing: 1px; }
.fx-rate { font-size: 1.35rem; font-weight: 700; color: #E5E7EB; margin: 2px 0; }
.fx-chg-up   { font-size: 0.78rem; color: #10B981; }
.fx-chg-down { font-size: 0.78rem; color: #EF4444; }

/* 大盤指數卡 */
.index-card {
    background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(13,20,33,0.9));
    border: 1px solid rgba(16,185,129,0.3);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 12px;
}
.index-name { font-size: 0.8rem; color: #6B7280; }
.index-val  { font-size: 2rem; font-weight: 700; color: #10B981; }
.index-chg  { font-size: 0.9rem; }

/* 熱門股票卡 */
.hot-stock-card {
    background: rgba(22,33,62,0.6);
    border: 1px solid rgba(59,130,246,0.18);
    border-radius: 10px;
    padding: 10px 14px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s ease;
    min-width: 90px;
}
.hot-stock-card:hover {
    border-color: #30D4BF;
    background: rgba(48,212,191,0.08);
}
.hot-id   { font-size: 0.85rem; font-weight: 600; color: #93C5FD; }
.hot-name { font-size: 0.65rem; color: #6B7280; margin: 1px 0; }
.hot-price{ font-size: 1.1rem; font-weight: 700; color: #E5E7EB; }
.hot-up   { font-size: 0.72rem; color: #10B981; }
.hot-down { font-size: 0.72rem; color: #EF4444; }

/* 快訊卡 */
.news-card {
    background: rgba(17,25,40,0.8);
    border: 1px solid rgba(48,212,191,0.12);
    border-left: 3px solid #30D4BF;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
    transition: background 0.2s;
}
.news-card:hover { background: rgba(48,212,191,0.05); }
.news-tag  { font-size: 0.62rem; color: #30D4BF; font-weight: 600; letter-spacing: 1px; }
.news-title{ font-size: 0.85rem; color: #C9D1D9; margin: 3px 0; }
.news-time { font-size: 0.65rem; color: #6B7280; }

/* 分析區卡片 */
.metric-card {
    background: linear-gradient(135deg, rgba(22,33,62,0.9), rgba(13,20,33,0.9));
    border: 1px solid rgba(59,130,246,0.25);
    border-left: 4px solid #3B82F6;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 10px;
    transition: all 0.25s ease;
}
.metric-card:hover {
    border-color: rgba(48,212,191,0.5);
    box-shadow: 0 0 20px rgba(48,212,191,0.08);
}
.card-label { font-size: 0.72rem; color: #6B7280; text-transform: uppercase; letter-spacing: 1px; }
.card-value { font-size: 1.6rem; font-weight: 700; color: #E5E7EB; margin: 4px 0; }
.card-sub   { font-size: 0.75rem; color: #9CA3AF; }

/* 節標題 */
.section-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.9rem;
    font-weight: 600;
    color: #93C5FD;
    margin: 16px 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(59,130,246,0.2);
}

/* Streamlit 元件覆寫 */
div[data-testid="stTabs"] button {
    color: #6B7280 !important;
    border-radius: 8px 8px 0 0;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #30D4BF !important;
    border-bottom-color: #30D4BF !important;
}
.stDataFrame { border-radius: 10px; overflow: hidden; }
div[data-testid="stSidebarContent"] {
    background: rgba(10,14,23,0.95);
    border-right: 1px solid rgba(48,212,191,0.15);
}

/* 響應式：手機優化 */
@media (max-width: 768px) {
    .vix-badge { font-size: 1.6rem; }
    .index-val { font-size: 1.5rem; }
    .card-value { font-size: 1.2rem; }
    .fx-rate { font-size: 1.1rem; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# FinMind API 初始化
# ─────────────────────────────────────────────
api = DataLoader()

# ─────────────────────────────────────────────
# 資料抓取函式（帶快取）
# ─────────────────────────────────────────────

@st.cache_data(ttl=600)
def fetch_yf_quote(ticker: str):
    """從 yfinance 取得最新報價（快取 10 分鐘）"""
    try:
        t = yf.Ticker(ticker)
        info = t.fast_info
        hist = t.history(period="2d", interval="1d")
        if hist.empty:
            return None
        cur = float(hist["Close"].iloc[-1])
        prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else cur
        chg = cur - prev
        chg_pct = (chg / prev) * 100 if prev else 0
        return {"price": cur, "change": chg, "change_pct": chg_pct}
    except Exception:
        return None

@st.cache_data(ttl=600)
def fetch_vix():
    """取得 VIX 恐懼貪婪指數"""
    data = fetch_yf_quote("^VIX")
    return data

@st.cache_data(ttl=600)
def fetch_taiex():
    """取得台灣加權指數"""
    data = fetch_yf_quote("^TWII")
    return data

@st.cache_data(ttl=600)
def fetch_fx_rates():
    """取得主要匯率"""
    pairs = {
        "EUR/USD": "EURUSD=X",
        "USD/JPY": "JPY=X",
        "USD/TWD": "TWD=X",
    }
    result = {}
    for label, ticker in pairs.items():
        d = fetch_yf_quote(ticker)
        if d:
            result[label] = d
    return result

@st.cache_data(ttl=300)
def fetch_hot_stocks():
    """取得熱門台股最新報價"""
    stocks = {
        "2330": "台積電",
        "2317": "鴻海",
        "2454": "聯發科",
        "0050": "元大台灣50",
        "2882": "國泰金",
        "2308": "台達電",
        "3008": "大立光",
        "2881": "富邦金",
    }
    result = {}
    for sid, name in stocks.items():
        # 台股 ticker 格式：代號.TW
        suffix = ".TWO" if sid.startswith(("6", "8")) else ".TW"
        ticker = sid + suffix
        d = fetch_yf_quote(ticker)
        if d:
            result[sid] = {"name": name, **d}
    return result

@st.cache_data(ttl=3600)
def fetch_revenue_news():
    """取得最新月營收快訊（FinMind）"""
    try:
        end = datetime.today().strftime('%Y-%m-%d')
        start = (datetime.today() - timedelta(days=60)).strftime('%Y-%m-%d')
        # 抓台積電、聯發科、鴻海的月營收做示範
        items = []
        for sid in ["2330", "2454", "2317", "2308", "2382"]:
            df = api.taiwan_stock_month_revenue(stock_id=sid, start_date=start, end_date=end)
            if df is not None and not df.empty:
                r = df.sort_values("date").iloc[-1]
                rev_b = r.get("revenue", 0) / 1e8
                yoy = r.get("revenue_year_difference", 0)
                items.append({
                    "sid": sid,
                    "date": str(r.get("date", ""))[:7],
                    "revenue_b": rev_b,
                    "yoy": yoy,
                })
        return items
    except Exception:
        return []

@st.cache_data(ttl=1800)
def fetch_ptt_news():
    """抓 PTT 股票版 RSS 快訊"""
    try:
        url = "https://www.ptt.cc/atom/Stock.xml"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
        root = ET.fromstring(resp.content)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall("atom:entry", ns)
        items = []
        for e in entries[:8]:
            title = e.findtext("atom:title", default="", namespaces=ns)
            updated = e.findtext("atom:updated", default="", namespaces=ns)[:10]
            link_el = e.find("atom:link", ns)
            link = link_el.get("href", "#") if link_el is not None else "#"
            items.append({"title": title, "date": updated, "link": link})
        return items
    except Exception:
        return []

@st.cache_data(ttl=3600)
def load_stock_analysis(sid, s_date, e_date):
    """個股深度分析資料（K線 + 法人）"""
    try:
        price_df = api.taiwan_stock_daily(stock_id=sid, start_date=s_date, end_date=e_date)
        inst_df = api.taiwan_stock_institutional_investors(stock_id=sid, start_date=s_date, end_date=e_date)
        market_df = api.taiwan_stock_daily(stock_id="TAIEX", start_date=s_date, end_date=e_date)
        return price_df, inst_df, market_df
    except Exception as e:
        st.error(f"資料抓取失敗：{e}")
        return None, None, None

# ─────────────────────────────────────────────
# 頂部導覽列
# ─────────────────────────────────────────────
now_str = datetime.now().strftime("%Y/%m/%d  %H:%M")
st.markdown(f"""
<div class="top-nav">
    <div class="nav-logo">📊 智慧股票看板</div>
    <div class="nav-time">🕐 {now_str} &nbsp;｜&nbsp; 資料延遲 15-20 分鐘</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# 主要分頁
# ─────────────────────────────────────────────
tab_home, tab_analysis = st.tabs(["🏠  首頁總覽", "📈  個股分析"])

# ══════════════════════════════════════════════
# TAB 1：首頁總覽
# ══════════════════════════════════════════════
with tab_home:

    # ── 恐懼貪婪 / VIX ──────────────────────
    vix_data = fetch_vix()
    if vix_data:
        vix_val = vix_data["price"]
        if vix_val < 15:
            mood, mood_color, mood_pct = "極度貪婪", "#10B981", min(int((15 - vix_val) / 15 * 100 + 70), 95)
        elif vix_val < 20:
            mood, mood_color, mood_pct = "貪婪", "#34D399", 60
        elif vix_val < 25:
            mood, mood_color, mood_pct = "中性", "#F59E0B", 50
        elif vix_val < 30:
            mood, mood_color, mood_pct = "恐懼", "#F97316", 35
        else:
            mood, mood_color, mood_pct = "極度恐懼", "#EF4444", max(int(100 - vix_val * 2), 5)

        st.markdown(f"""
        <div class="sentiment-bar">
            <div>
                <div class="vix-label">恐懼貪婪指數 · VIX {vix_val:.1f}</div>
                <div class="vix-badge" style="color:{mood_color};">{mood_pct}</div>
                <div class="vix-desc" style="color:{mood_color};">{mood}</div>
            </div>
            <div style="flex:1; margin:0 16px;">
                <div style="background:rgba(255,255,255,0.08);border-radius:6px;height:8px;overflow:hidden;">
                    <div style="width:{mood_pct}%;height:100%;background:linear-gradient(90deg,#EF4444,#F59E0B,#10B981);border-radius:6px;transition:width 1s;"></div>
                </div>
                <div style="display:flex;justify-content:space-between;font-size:0.6rem;color:#6B7280;margin-top:3px;">
                    <span>極度恐懼</span><span>中性</span><span>極度貪婪</span>
                </div>
            </div>
            <div style="font-size:0.75rem;color:#6B7280;">
                VIX 漲跌：<span style="color:{'#EF4444' if vix_data['change']>0 else '#10B981'};">
                {'+' if vix_data['change']>0 else ''}{vix_data['change']:.2f} ({vix_data['change_pct']:+.2f}%)</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── 匯率行情 ────────────────────────────
    st.markdown('<div class="section-header">💱 即時匯率</div>', unsafe_allow_html=True)
    fx_data = fetch_fx_rates()
    fx_cols = st.columns(len(fx_data) if fx_data else 3)
    for i, (pair, d) in enumerate(fx_data.items()):
        chg_class = "fx-chg-up" if d["change"] >= 0 else "fx-chg-down"
        chg_sym   = "▲" if d["change"] >= 0 else "▼"
        fx_cols[i].markdown(f"""
        <div class="fx-card">
            <div class="fx-pair">{pair}</div>
            <div class="fx-rate">{d['price']:.4f}</div>
            <div class="{chg_class}">{chg_sym} {d['change_pct']:+.3f}%</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── TW 台股 / US 美股 切換 ───────────────
    tw_tab, us_tab = st.tabs(["🇹🇼  TW 台股", "🇺🇸  US 美股"])

    # ── 台股區 ──
    with tw_tab:

        # 台股大盤
        taiex = fetch_taiex()
        if taiex:
            chg_color = "#10B981" if taiex["change"] >= 0 else "#EF4444"
            chg_sym   = "▲" if taiex["change"] >= 0 else "▼"
            st.markdown(f"""
            <div class="index-card">
                <div class="index-name">🏛️ 台股大盤 · 加權指數</div>
                <div class="index-val" style="color:{chg_color};">{taiex['price']:,.1f}</div>
                <div class="index-chg" style="color:{chg_color};">{chg_sym} {taiex['change']:+.1f} &nbsp; ({taiex['change_pct']:+.2f}%)</div>
            </div>
            """, unsafe_allow_html=True)

        # 熱門台股
        st.markdown('<div class="section-header">⭐ 熱門台股</div>', unsafe_allow_html=True)
        hot = fetch_hot_stocks()
        if hot:
            cols = st.columns(len(hot))
            for i, (sid, d) in enumerate(hot.items()):
                chg_class = "hot-up" if d["change"] >= 0 else "hot-down"
                sym       = "▲" if d["change"] >= 0 else "▼"
                cols[i].markdown(f"""
                <div class="hot-stock-card">
                    <div class="hot-id">{sid}</div>
                    <div class="hot-name">{d['name']}</div>
                    <div class="hot-price">{d['price']:.1f}</div>
                    <div class="{chg_class}">{sym} {d['change_pct']:+.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("熱門台股資料載入中...")

        # 財報 / 營收快訊
        st.markdown('<div class="section-header">📊 財報 & 營收快訊</div>', unsafe_allow_html=True)
        rev_items = fetch_revenue_news()
        if rev_items:
            rev_cols = st.columns(min(len(rev_items), 3))
            for i, item in enumerate(rev_items[:3]):
                yoy_color = "#10B981" if item["yoy"] >= 0 else "#EF4444"
                yoy_sym   = "▲" if item["yoy"] >= 0 else "▼"
                rev_cols[i % 3].markdown(f"""
                <div class="news-card" style="border-left-color:#3B82F6;">
                    <div class="news-tag">營收自結 · {item['date']}</div>
                    <div style="font-size:1.5rem;font-weight:700;color:#E5E7EB;">{item['revenue_b']:.0f} 億</div>
                    <div class="card-sub">{item['sid']} &nbsp; 年增 <span style="color:{yoy_color};">{yoy_sym} {item['yoy']:.2f}%</span></div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("營收快訊資料暫無法取得")

        # 三大法人市場數據
        st.markdown('<div class="section-header">🏦 三大法人 & 市場數據</div>', unsafe_allow_html=True)
        try:
            inst_date = (datetime.today() - timedelta(days=5)).strftime('%Y-%m-%d')
            inst_market = api.taiwan_stock_institutional_investors_buy_sell(
                start_date=inst_date,
                end_date=datetime.today().strftime('%Y-%m-%d')
            )
            if inst_market is not None and not inst_market.empty:
                inst_market['date'] = pd.to_datetime(inst_market['date'])
                latest_date = inst_market['date'].max()
                day_data = inst_market[inst_market['date'] == latest_date]
                inst_cols = st.columns(3)
                label_map = {
                    "外資及陸資(不含外資自營商)": ("外資", "#E63946"),
                    "投信": ("投信", "#4EA8DE"),
                    "自營商": ("自營商", "#F59E0B"),
                }
                col_idx = 0
                for key, (label, color) in label_map.items():
                    row = day_data[day_data['name'] == key]
                    if not row.empty:
                        net = int(row.iloc[0].get('buy', 0)) - int(row.iloc[0].get('sell', 0))
                        net_b = net / 1e3
                        sign = "買超" if net >= 0 else "賣超"
                        net_color = "#10B981" if net >= 0 else "#EF4444"
                        inst_cols[col_idx].markdown(f"""
                        <div class="metric-card" style="border-left-color:{color};">
                            <div class="card-label">{label}</div>
                            <div class="card-value" style="color:{net_color};">{net_b:+.1f} 千張</div>
                            <div class="card-sub">{sign} · {latest_date.strftime('%m/%d')}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        col_idx += 1
            else:
                st.caption("三大法人資料目前無法取得，可至下方新聞查看相關報導")
        except Exception:
            st.caption("三大法人資料目前無法取得，可至下方新聞查看相關報導")

        # PTT 情報快訊
        st.markdown('<div class="section-header">⚡ 即時情報快訊（PTT 股票版）</div>', unsafe_allow_html=True)
        col_refresh = st.columns([6, 1])
        with col_refresh[1]:
            if st.button("↺ 更新", key="ptt_refresh"):
                fetch_ptt_news.clear()
        ptt_items = fetch_ptt_news()
        if ptt_items:
            for item in ptt_items:
                st.markdown(f"""
                <div class="news-card">
                    <div class="news-tag">PTT · {item['date']}</div>
                    <div class="news-title">💬 {item['title']}</div>
                    <div class="news-time"><a href="{item['link']}" target="_blank" style="color:#30D4BF;text-decoration:none;">➜ 前往討論串</a></div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.caption("PTT 快訊暫時無法取得（可能是網路限制）")

    # ── 美股區 ──
    with us_tab:
        st.markdown('<div class="section-header">🇺🇸 美股主要指數</div>', unsafe_allow_html=True)
        us_indices = {
            "S&P 500": "^GSPC",
            "NASDAQ": "^IXIC",
            "道瓊工業": "^DJI",
            "費城半導體": "^SOX",
        }
        us_cols = st.columns(len(us_indices))
        for i, (name, ticker) in enumerate(us_indices.items()):
            d = fetch_yf_quote(ticker)
            if d:
                c = "#10B981" if d["change"] >= 0 else "#EF4444"
                sym = "▲" if d["change"] >= 0 else "▼"
                us_cols[i].markdown(f"""
                <div class="index-card" style="background:linear-gradient(135deg,rgba(59,130,246,0.1),rgba(13,20,33,0.9));border-color:rgba(59,130,246,0.3);">
                    <div class="index-name">{name}</div>
                    <div class="index-val" style="color:{c};font-size:1.5rem;">{d['price']:,.2f}</div>
                    <div class="index-chg" style="color:{c};">{sym} {d['change_pct']:+.2f}%</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div class="section-header">⭐ 熱門美股</div>', unsafe_allow_html=True)
        us_stocks = {
            "NVDA": "輝達", "AAPL": "蘋果", "MSFT": "微軟",
            "TSLA": "特斯拉", "AMZN": "亞馬遜", "META": "Meta",
        }
        us_stock_cols = st.columns(len(us_stocks))
        for i, (ticker, name) in enumerate(us_stocks.items()):
            d = fetch_yf_quote(ticker)
            if d:
                chg_class = "hot-up" if d["change"] >= 0 else "hot-down"
                sym = "▲" if d["change"] >= 0 else "▼"
                us_stock_cols[i].markdown(f"""
                <div class="hot-stock-card">
                    <div class="hot-id">{ticker}</div>
                    <div class="hot-name">{name}</div>
                    <div class="hot-price">${d['price']:.1f}</div>
                    <div class="{chg_class}">{sym} {d['change_pct']:+.2f}%</div>
                </div>
                """, unsafe_allow_html=True)

# ══════════════════════════════════════════════
# TAB 2：個股分析
# ══════════════════════════════════════════════
with tab_analysis:

    # 控制面板（內嵌，不用 sidebar）
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 3, 1])
    with ctrl_col1:
        stock_id = st.text_input("🔍 股票代號", value="2330", placeholder="例：2330、2454")
    with ctrl_col2:
        days_back = st.slider("K 線回溯天數", min_value=30, max_value=365, value=120)
    with ctrl_col3:
        st.markdown("<br>", unsafe_allow_html=True)
        run_btn = st.button("▶ 開始分析", use_container_width=True, type="primary")

    st.divider()

    # 計算時間區間
    end_date   = datetime.today().strftime('%Y-%m-%d')
    start_date = (datetime.today() - timedelta(days=days_back + 65)).strftime('%Y-%m-%d')

    price_data, inst_data, market_data = load_stock_analysis(stock_id, start_date, end_date)

    if price_data is not None and not price_data.empty:
        # ── 資料前處理（修復 Bug：max/min → high/low）──
        price_data = price_data.rename(columns={"max": "high", "min": "low"})
        price_data['date'] = pd.to_datetime(price_data['date'])
        price_data.set_index('date', inplace=True)

        # ── 技術指標 ──
        price_data['MA5']  = ta.trend.sma_indicator(price_data['close'], window=5)
        price_data['MA20'] = ta.trend.sma_indicator(price_data['close'], window=20)
        price_data['MA60'] = ta.trend.sma_indicator(price_data['close'], window=60)
        price_data['RSI']  = ta.momentum.rsi(price_data['close'], window=14)

        latest      = price_data.iloc[-1]
        prev        = price_data.iloc[-2]
        is_bullish  = latest['close'] > latest['MA5'] > latest['MA20'] > latest['MA60']
        chg         = latest['close'] - prev['close']
        chg_pct     = (chg / prev['close']) * 100

        bullish_status = "🔥 多頭排列" if is_bullish else "⚠️ 非多頭排列"
        chg_color      = "#10B981" if chg >= 0 else "#EF4444"
        chg_sym        = "▲" if chg >= 0 else "▼"

        # ── RS 強度 ──
        try:
            market_data = market_data.rename(columns={"max": "high", "min": "low"})
            market_data['date'] = pd.to_datetime(market_data['date'])
            market_data.set_index('date', inplace=True)
            stock_ret  = (price_data['close'].iloc[-1] / price_data['close'].iloc[-20]) - 1
            market_ret = (market_data['close'].iloc[-1] / market_data['close'].iloc[-20]) - 1
            rs_strength = (stock_ret - market_ret) * 100
        except Exception:
            rs_strength = 0.0

        # ── 策略訊號 ──
        if latest['close'] <= latest['MA20'] * 1.02 and is_bullish:
            decision   = "💡 建議關注 (回檔支撐區)"
            price_range = f"{latest['MA20']:.1f} ~ {latest['MA20']*1.03:.1f}"
            decision_color = "#F59E0B"
        elif is_bullish:
            decision   = "📈 強勢持股 (不宜追高)"
            price_range = f"等待回測 {latest['MA20']:.1f}"
            decision_color = "#10B981"
        else:
            decision   = "❌ 觀望 (趨勢未成形)"
            price_range = "暫無建議區間"
            decision_color = "#EF4444"

        # ── 四格指標卡 ──
        st.markdown('<div class="section-header">📌 個股量化特質</div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)

        m1.markdown(f"""
        <div class="metric-card">
            <div class="card-label">目前股價</div>
            <div class="card-value" style="color:{chg_color};">{latest['close']:.1f} 元</div>
            <div class="card-sub">{chg_sym} {chg:+.1f} ({chg_pct:+.2f}%) &nbsp; 昨收 {prev['close']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

        m2.markdown(f"""
        <div class="metric-card" style="border-left-color:#F59E0B;">
            <div class="card-label">均線排列</div>
            <div class="card-value" style="font-size:1.1rem;">{bullish_status}</div>
            <div class="card-sub">5MA {latest['MA5']:.1f} · 20MA {latest['MA20']:.1f} · 60MA {latest['MA60']:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

        rs_color = "#10B981" if rs_strength >= 0 else "#EF4444"
        m3.markdown(f"""
        <div class="metric-card" style="border-left-color:#A855F7;">
            <div class="card-label">RS 相對大盤強度</div>
            <div class="card-value" style="color:{rs_color};">{rs_strength:+.2f}%</div>
            <div class="card-sub">近 20 日相對大盤勝率</div>
        </div>
        """, unsafe_allow_html=True)

        rsi_val = latest.get('RSI', 50)
        rsi_color = "#EF4444" if rsi_val > 70 else ("#10B981" if rsi_val < 30 else "#F59E0B")
        m4.markdown(f"""
        <div class="metric-card" style="border-left-color:{decision_color};">
            <div class="card-label">RSI(14) · 策略訊號</div>
            <div class="card-value" style="color:{rsi_color};font-size:1.1rem;">RSI {rsi_val:.1f}</div>
            <div class="card-sub">{decision}<br><span style="color:#9CA3AF;">{price_range}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # ── 顯示範圍篩選 ──
        display_start = (datetime.today() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        plot_df = price_data.loc[display_start:].copy()

        # ── K 線 + 法人籌碼圖 ──
        st.markdown('<div class="section-header">📈 技術面與法人籌碼 K 線圖</div>', unsafe_allow_html=True)

        # 法人籌碼處理
        inst_pivot = pd.DataFrame()
        if inst_data is not None and not inst_data.empty:
            try:
                inst_data['date'] = pd.to_datetime(inst_data['date'])
                inst_pivot = (
                    inst_data.pivot_table(index='date', columns='name', values='buy', aggfunc='sum') -
                    inst_data.pivot_table(index='date', columns='name', values='sell', aggfunc='sum')
                ).fillna(0)
                inst_pivot = inst_pivot.loc[display_start:] if display_start in inst_pivot.index or True else inst_pivot
            except Exception:
                inst_pivot = pd.DataFrame()

        rows = 3 if not inst_pivot.empty else 2
        row_h = [0.55, 0.2, 0.25] if rows == 3 else [0.7, 0.3]
        subplot_titles = ("K線 + 均線", "成交量", "法人買賣超") if rows == 3 else ("K線 + 均線", "成交量")

        fig = make_subplots(
            rows=rows, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            row_heights=row_h,
            subplot_titles=subplot_titles,
        )

        # 1. K 線
        fig.add_trace(go.Candlestick(
            x=plot_df.index,
            open=plot_df['open'], high=plot_df['high'],
            low=plot_df['low'],  close=plot_df['close'],
            name="K線",
            increasing_line_color="#EF4444",
            decreasing_line_color="#10B981",
        ), row=1, col=1)

        # 均線
        for ma, color in [('MA5','#FFD700'), ('MA20','#FF00FF'), ('MA60','#00FFFF')]:
            if ma in plot_df.columns:
                fig.add_trace(go.Scatter(
                    x=plot_df.index, y=plot_df[ma],
                    line=dict(color=color, width=1.5), name=ma
                ), row=1, col=1)

        # 2. 成交量
        vol_colors = ["#EF4444" if c >= o else "#10B981"
                      for c, o in zip(plot_df['close'], plot_df['open'])]
        if 'Trading_Volume' in plot_df.columns:
            fig.add_trace(go.Bar(
                x=plot_df.index, y=plot_df['Trading_Volume'],
                name='成交量', marker_color=vol_colors, opacity=0.7
            ), row=2, col=1)

        # 3. 法人副圖
        if not inst_pivot.empty and rows == 3:
            for col_name, color, label in [
                ('外資及陸資(不含外資自營商)', '#E63946', '外資'),
                ('投信', '#4EA8DE', '投信'),
                ('自營商', '#F59E0B', '自營商'),
            ]:
                if col_name in inst_pivot.columns:
                    fig.add_trace(go.Bar(
                        x=inst_pivot.index, y=inst_pivot[col_name],
                        name=label, marker_color=color, opacity=0.85,
                    ), row=3, col=1)

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(10,14,23,0)",
            plot_bgcolor="rgba(13,20,33,0.6)",
            xaxis_rangeslider_visible=False,
            height=680,
            margin=dict(l=8, r=8, t=30, b=8),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                        font=dict(size=11)),
            font=dict(family="Inter", color="#C9D1D9"),
            barmode="relative",
        )
        fig.update_xaxes(gridcolor="rgba(255,255,255,0.05)", showgrid=True)
        fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)", showgrid=True)

        st.plotly_chart(fig, use_container_width=True)

        # ── 法人明細表 ──
        if not inst_pivot.empty:
            st.markdown('<div class="section-header">📋 近期法人籌碼明細</div>', unsafe_allow_html=True)
            show_pivot = inst_pivot.sort_index(ascending=False).head(15)
            st.dataframe(show_pivot.style.format("{:,.0f}"), use_container_width=True)

    else:
        st.info("👆 請在上方輸入股票代號後點選「開始分析」")

# ─────────────────────────────────────────────
# 側邊欄：手機訪問說明
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📱 手機訪問")
    st.info("**同一 WiFi 下**\n\n手機瀏覽器輸入：\n`http://192.168.0.109:8501`")
    st.markdown("---")
    st.markdown("### 🔄 資料更新")
    if st.button("清除所有快取", use_container_width=True):
        st.cache_data.clear()
        st.success("快取已清除，請重新整理！")
    st.caption("K線資料：每小時快取\n匯率/指數：每10分鐘快取\nPTT快訊：每30分鐘快取")
    st.markdown("---")
    st.caption("資料來源：FinMind · Yahoo Finance · PTT")
