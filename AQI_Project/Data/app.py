import streamlit as st
import pickle
import pandas as pd
import os
import plotly.graph_objects as go
from datetime import datetime

# ------------------ BASE PATH ------------------
base_path = os.path.dirname(__file__)

# ------------------ LOAD MODEL ------------------
model        = pickle.load(open(os.path.join(base_path, "../models/model.pkl"),        "rb"))
le_state     = pickle.load(open(os.path.join(base_path, "../models/le_state.pkl"),     "rb"))
le_area      = pickle.load(open(os.path.join(base_path, "../models/le_area.pkl"),      "rb"))
le_pollutant = pickle.load(open(os.path.join(base_path, "../models/le_pollutant.pkl"), "rb"))

# ------------------ LOAD DATA ------------------
data = pd.read_csv(os.path.join(base_path, "aqi.csv"))

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def get_aqi_info(aqi):
    if   aqi <= 50:  return "Good",        "#00E676", "😊", "Air quality is excellent. Enjoy all outdoor activities freely."
    elif aqi <= 100: return "Satisfactory", "#AEEA00", "🙂", "Acceptable air quality. Sensitive groups should reduce prolonged exertion."
    elif aqi <= 200: return "Moderate",    "#FFD600", "😐", "Sensitive individuals may experience health effects outdoors."
    elif aqi <= 300: return "Poor",        "#FF6D00", "😷", "Everyone may begin to feel health effects. Limit outdoor exertion."
    elif aqi <= 400: return "Very Poor",   "#DD2C00", "😨", "Health alert — serious effects likely. Avoid all outdoor activity."
    else:            return "Severe",      "#9C27B0", "☠️", "Emergency conditions. Stay indoors with air purification running."

def make_gauge(aqi_val, uid="g"):
    pct          = min(aqi_val / 500, 1.0)
    needle_angle = -135 + 270 * pct
    _, color, _, _ = get_aqi_info(aqi_val)
    arc_len = round(283 * pct, 2)
    return f"""
    <svg width="220" height="155" viewBox="0 0 220 160" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="ag{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%"   stop-color="#00E676"/>
          <stop offset="20%"  stop-color="#AEEA00"/>
          <stop offset="45%"  stop-color="#FFD600"/>
          <stop offset="70%"  stop-color="#FF6D00"/>
          <stop offset="88%"  stop-color="#DD2C00"/>
          <stop offset="100%" stop-color="#9C27B0"/>
        </linearGradient>
        <filter id="gf{uid}">
          <feGaussianBlur stdDeviation="3" result="blur"/>
          <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
      </defs>
      <path d="M 20 140 A 90 90 0 0 1 200 140"
            fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="18" stroke-linecap="round"/>
      <path d="M 20 140 A 90 90 0 0 1 200 140"
            fill="none" stroke="url(#ag{uid})" stroke-width="18" stroke-linecap="round" opacity="0.18"/>
      <path d="M 20 140 A 90 90 0 0 1 200 140"
            fill="none" stroke="url(#ag{uid})" stroke-width="18" stroke-linecap="round"
            stroke-dasharray="{arc_len} 283" filter="url(#gf{uid})" opacity="0.95"/>
      <g transform="translate(110,140) rotate({needle_angle})">
        <line x1="0" y1="4" x2="0" y2="-74"
              stroke="{color}" stroke-width="2.5" stroke-linecap="round" filter="url(#gf{uid})"/>
        <circle cx="0" cy="0" r="7"  fill="{color}" filter="url(#gf{uid})"/>
        <circle cx="0" cy="0" r="3"  fill="#080E1F"/>
      </g>
      <text x="110" y="112" text-anchor="middle"
            font-family="JetBrains Mono,monospace" font-size="30" font-weight="600"
            fill="{color}" filter="url(#gf{uid})">{aqi_val}</text>
      <text x="110" y="128" text-anchor="middle"
            font-family="Inter,sans-serif" font-size="9" fill="#4A6A88" letter-spacing="3">AQI</text>
      <text x="18"  y="157" text-anchor="middle"
            font-family="JetBrains Mono,monospace" font-size="9" fill="#2A4A60">0</text>
      <text x="202" y="157" text-anchor="middle"
            font-family="JetBrains Mono,monospace" font-size="9" fill="#2A4A60">500</text>
    </svg>"""

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(page_title="AeroScan", page_icon="🌍", layout="wide")

# ─────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, [data-testid="stAppViewContainer"] {
    background: #080E1F !important;
    color: #D8E8F5 !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 15% 15%, rgba(0,150,255,.06) 0%, transparent 55%),
        radial-gradient(ellipse at 85% 85%, rgba(0,212,255,.04) 0%, transparent 55%),
        #080E1F !important;
}
#MainMenu, footer, header { visibility: hidden !important; }
[data-testid="stToolbar"]   { display: none !important; }
[data-testid="stDecoration"]{ display: none !important; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0C1428 0%,#090E1C 100%) !important;
    border-right: 1px solid rgba(0,212,255,.12) !important;
}
[data-testid="stSidebar"] * { color: #8AAABB !important; font-family:'Inter',sans-serif !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(0,212,255,.05) !important;
    border: 1px solid rgba(0,212,255,.18) !important;
    border-radius: 9px !important; color: #D0E4F0 !important;
}

[data-testid="metric-container"] {
    background: linear-gradient(135deg,rgba(12,20,38,.9),rgba(9,14,28,.9)) !important;
    border: 1px solid rgba(0,212,255,.13) !important;
    border-radius: 14px !important; padding: 18px 20px !important;
    transition: transform .2s, border-color .2s !important;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(0,212,255,.35) !important;
}
[data-testid="stMetricLabel"] p {
    font-family:'Space Grotesk',sans-serif !important; font-size:11px !important;
    letter-spacing:.1em !important; text-transform:uppercase !important; color:#5A7A94 !important;
}
[data-testid="stMetricValue"] {
    font-family:'JetBrains Mono',monospace !important;
    color:#00D4FF !important; font-size:26px !important;
}

.stButton > button {
    background: linear-gradient(135deg,#00D4FF,#0096FF) !important;
    color: #050B18 !important; border: none !important; border-radius: 10px !important;
    font-family:'Space Grotesk',sans-serif !important; font-weight:700 !important;
    font-size:14px !important; letter-spacing:.06em !important; padding:12px 30px !important;
    box-shadow: 0 0 22px rgba(0,212,255,.28) !important; transition: all .25s !important;
}
.stButton > button:hover { transform:translateY(-2px) !important; box-shadow:0 0 38px rgba(0,212,255,.48) !important; }

.stDownloadButton > button {
    background:rgba(0,212,255,.08) !important; color:#00D4FF !important;
    border:1px solid rgba(0,212,255,.28) !important; border-radius:10px !important;
    font-family:'Space Grotesk',sans-serif !important; font-weight:600 !important;
}

[data-baseweb="select"] > div {
    background:rgba(12,20,38,.9) !important; border:1px solid rgba(0,212,255,.18) !important;
    border-radius:10px !important; color:#D0E4F0 !important;
}

[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] { background:#00D4FF !important; }
hr { border-color:rgba(0,212,255,.08) !important; }

.aero-header {
    background:linear-gradient(135deg,rgba(0,212,255,.07),rgba(0,96,255,.04));
    border:1px solid rgba(0,212,255,.13); border-radius:20px;
    padding:28px 36px; margin-bottom:24px; position:relative; overflow:hidden;
}
.aero-header::before {
    content:''; position:absolute; top:-60%; right:-8%;
    width:280px; height:280px;
    background:radial-gradient(circle,rgba(0,212,255,.1) 0%,transparent 70%);
    border-radius:50%; pointer-events:none;
}
.aero-logo {
    font-family:'Space Grotesk',sans-serif; font-size:34px; font-weight:700; letter-spacing:-.02em;
    background:linear-gradient(135deg,#00D4FF 0%,#0096FF 55%,#7B61FF 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.aero-tag  { font-family:'Inter',sans-serif; font-size:12px; color:#3A5A78; letter-spacing:.14em; text-transform:uppercase; margin-top:3px; }
.aero-time { font-family:'JetBrains Mono',monospace; font-size:12px; color:#00D4FF; opacity:.65; }

.sec-eyebrow { font-family:'Space Grotesk',sans-serif; font-size:10px; letter-spacing:.16em; text-transform:uppercase; color:#00D4FF; margin-bottom:3px; font-weight:500; }
.sec-title   { font-family:'Space Grotesk',sans-serif; font-size:20px; font-weight:700; color:#D8E8F5; margin-bottom:18px; }

.glass-card {
    background:linear-gradient(135deg,rgba(12,20,38,.85),rgba(9,14,28,.85));
    border:1px solid rgba(0,212,255,.11); border-radius:16px;
    padding:22px 24px; backdrop-filter:blur(10px); margin-bottom:18px;
}

.rank-row {
    display:flex; align-items:center; justify-content:space-between;
    padding:9px 14px; border-radius:9px; margin-bottom:5px;
    background:rgba(0,212,255,.03); border:1px solid rgba(0,212,255,.07); transition:background .18s;
}
.rank-row:hover { background:rgba(0,212,255,.07); }
.rank-n  { font-family:'JetBrains Mono',monospace; font-size:10px; color:#2A4A60; width:22px; }
.rank-nm { font-family:'Inter',sans-serif; font-size:13px; color:#B0C8DA; flex:1; margin-left:8px; }
.rank-v  { font-family:'JetBrains Mono',monospace; font-size:13px; font-weight:600; }

.pill { display:inline-block; padding:4px 13px; border-radius:50px; font-family:'JetBrains Mono',monospace; font-size:11px; font-weight:600; }

.health-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; font-family:'Inter',sans-serif; font-size:13px; color:#7A9AB0; margin-top:4px; }
.health-cell { line-height:1.7; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
now = datetime.now().strftime("%d %b %Y  ·  %H:%M")
st.markdown(f"""
<div class="aero-header">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;">
    <div>
      <div class="aero-logo">⬡ AeroScan</div>
      <div class="aero-tag">India Air Quality Intelligence Platform</div>
    </div>
    <div style="text-align:right;">
      <div class="aero-time">{now}</div>
      <div style="font-family:'Inter',sans-serif;font-size:11px;color:#2A4260;margin-top:3px;">
        ML-Powered &nbsp;·&nbsp; Real-time Analytics
      </div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Space Grotesk',sans-serif;font-size:20px;font-weight:700;
                background:linear-gradient(135deg,#00D4FF,#0096FF);
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                background-clip:text;margin-bottom:2px;">⬡ AeroScan</div>
    <div style="font-size:10px;color:#2A4260;text-transform:uppercase;letter-spacing:.1em;
                margin-bottom:18px;">Filter & Explore</div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("**📍 Location**")
    state = st.selectbox("State", sorted(data['state'].dropna().unique()), label_visibility="collapsed")
    area_list = data[data['state'] == state]['area'].dropna().unique()
    area  = st.selectbox("Area",  sorted(area_list), label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**📊 Dataset**")
    st.markdown(f"""
    <div style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#3A5A70;line-height:2.1;">
      Records&nbsp;&nbsp;: <span style="color:#00D4FF">{len(data):,}</span><br>
      States&nbsp;&nbsp;&nbsp;: <span style="color:#00D4FF">{data['state'].nunique()}</span><br>
      Areas&nbsp;&nbsp;&nbsp;&nbsp;: <span style="color:#00D4FF">{data['area'].nunique()}</span><br>
      Pollutants: <span style="color:#00D4FF">{data['prominent_pollutants'].nunique()}</span>
    </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="font-size:11px;color:#2A4060;font-family:'Inter',sans-serif;line-height:2;">
      🟢 Good &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 0 – 50<br>
      🟡 Satisfactory &nbsp; 51 – 100<br>
      🟠 Moderate &nbsp;&nbsp;&nbsp; 101 – 200<br>
      🔴 Poor &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 201 – 300<br>
      🟣 Very Poor &nbsp;&nbsp; 301 – 400<br>
      ⚫ Severe &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 401+
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FILTER
# ─────────────────────────────────────────────
filtered = data[(data['state'] == state) & (data['area'] == area)]
avg_aqi  = round(filtered['aqi_value'].mean(), 1) if len(filtered) > 0 else 0
cat, color, emoji, advice = get_aqi_info(avg_aqi)


# ═══════════════════════════════════════════════
# §1  LIVE SNAPSHOT
# ═══════════════════════════════════════════════
st.markdown('<div class="sec-eyebrow">Current Snapshot</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sec-title">{area}, {state}</div>', unsafe_allow_html=True)

col_g, col_m = st.columns([1, 2])

with col_g:
    st.markdown(f"""
    <div class="glass-card" style="text-align:center;padding:20px 10px 16px;">
      {make_gauge(avg_aqi, "snap")}
      <div style="margin-top:8px;">
        <span class="pill" style="background:{color}18;color:{color};border:1px solid {color}35;">
          {emoji}&nbsp; {cat}
        </span>
      </div>
    </div>""", unsafe_allow_html=True)

with col_m:
    m1, m2 = st.columns(2)
    with m1:
        st.metric("Avg AQI", avg_aqi)
        st.metric("Max AQI", round(filtered['aqi_value'].max(), 1) if len(filtered) else "—")
    with m2:
        st.metric("Min AQI", round(filtered['aqi_value'].min(), 1) if len(filtered) else "—")
        st.metric("Records",  len(filtered))

    st.markdown(f"""
    <div style="background:{color}0D;border:1px solid {color}28;border-radius:13px;
                padding:16px 20px;display:flex;align-items:center;gap:14px;margin-top:6px;">
      <div style="font-size:34px;">{emoji}</div>
      <div>
        <div style="font-family:'Space Grotesk',sans-serif;font-size:10px;color:{color};
                    text-transform:uppercase;letter-spacing:.1em;">Health Advisory</div>
        <div style="font-family:'Space Grotesk',sans-serif;font-size:20px;font-weight:700;
                    color:{color};">{cat}</div>
        <div style="font-family:'Inter',sans-serif;font-size:12px;color:#6A8A9A;
                    margin-top:3px;line-height:1.5;">{advice}</div>
      </div>
    </div>""", unsafe_allow_html=True)

st.markdown("---")


# ═══════════════════════════════════════════════
# §2  AQI TREND (only if date column exists)
# ═══════════════════════════════════════════════
if 'date' in filtered.columns:
    st.markdown('<div class="sec-eyebrow">Temporal Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-title">AQI Trend Over Time</div>', unsafe_allow_html=True)

    trend = filtered.copy()
    trend['date'] = pd.to_datetime(trend['date'], errors='coerce')
    trend = trend.dropna(subset=['date']).sort_values('date')

    if len(trend) > 1:
        fig_t = go.Figure()
        fig_t.add_trace(go.Scatter(
            x=trend['date'], y=trend['aqi_value'],
            mode='lines', name='AQI',
            line=dict(color='#00D4FF', width=2.2),
            fill='tozeroy', fillcolor='rgba(0,212,255,.04)',
            hovertemplate='<b>%{x|%d %b %Y}</b><br>AQI: %{y:.1f}<extra></extra>'
        ))
        for thr, lbl, tc in [(50,'Good','#00E676'),(100,'Satisfactory','#AEEA00'),
                              (200,'Moderate','#FFD600'),(300,'Poor','#FF6D00')]:
            fig_t.add_hline(y=thr, line_dash='dot', line_color=tc, line_width=1, opacity=0.3,
                            annotation_text=lbl, annotation_font_color=tc, annotation_font_size=10)
        fig_t.update_layout(
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', color='#5A7A94'), height=290,
            margin=dict(l=0,r=0,t=8,b=0),
            xaxis=dict(showgrid=False, showline=False, color='#2A4A60'),
            yaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,.05)', color='#2A4A60'),
            showlegend=False, hovermode='x unified'
        )
        st.plotly_chart(fig_t, use_container_width=True)
    st.markdown("---")


# ═══════════════════════════════════════════════
# §3  STATE + POLLUTANT CHARTS
# ═══════════════════════════════════════════════
st.markdown('<div class="sec-eyebrow">Comparative Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="sec-title">Air Quality Analytics</div>', unsafe_allow_html=True)

cc1, cc2 = st.columns(2)

with cc1:
    state_avg = data.groupby('state')['aqi_value'].mean().sort_values().tail(15)
    bar_col   = [get_aqi_info(v)[1] for v in state_avg.values]
    fig_s = go.Figure(go.Bar(
        x=state_avg.values, y=state_avg.index, orientation='h',
        marker=dict(color=bar_col, opacity=.8, line=dict(width=0)),
        text=[f'{v:.0f}' for v in state_avg.values], textposition='outside',
        textfont=dict(family='JetBrains Mono', size=10, color='#5A7A94'),
        hovertemplate='<b>%{y}</b><br>Avg AQI: %{x:.1f}<extra></extra>'
    ))
    fig_s.update_layout(
        title=dict(text='Top States by Average AQI', font=dict(family='Space Grotesk', size=13, color='#8AAABB')),
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#5A7A94'), height=400,
        margin=dict(l=0,r=50,t=38,b=0),
        xaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,.05)', color='#2A4A60', showline=False),
        yaxis=dict(showgrid=False, color='#7A9AB0')
    )
    st.plotly_chart(fig_s, use_container_width=True)

with cc2:
    poll_avg = data.groupby('prominent_pollutants')['aqi_value'].mean().sort_values(ascending=False).head(8)
    pal = ['#00D4FF','#0096FF','#7B61FF','#FF6B6B','#FFD600','#00E676','#FF6D00','#DD2C00']
    fig_p = go.Figure(go.Bar(
        x=poll_avg.index, y=poll_avg.values,
        marker=dict(color=pal[:len(poll_avg)], opacity=.85, line=dict(width=0)),
        text=[f'{v:.0f}' for v in poll_avg.values], textposition='outside',
        textfont=dict(family='JetBrains Mono', size=10, color='#5A7A94'),
        hovertemplate='<b>%{x}</b><br>Avg AQI: %{y:.1f}<extra></extra>'
    ))
    fig_p.update_layout(
        title=dict(text='Pollutant Impact on AQI', font=dict(family='Space Grotesk', size=13, color='#8AAABB')),
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#5A7A94'), height=400,
        margin=dict(l=0,r=0,t=38,b=0),
        xaxis=dict(showgrid=False, color='#2A4A60', tickangle=-30),
        yaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,.05)', color='#2A4A60')
    )
    st.plotly_chart(fig_p, use_container_width=True)

st.markdown("---")


# ═══════════════════════════════════════════════
# §4  DISTRIBUTION + RANKINGS
# ═══════════════════════════════════════════════
st.markdown('<div class="sec-eyebrow">National Overview</div>', unsafe_allow_html=True)
st.markdown('<div class="sec-title">Distribution & Rankings</div>', unsafe_allow_html=True)

cd1, cd2 = st.columns([3, 2])

with cd1:
    vals  = data['aqi_value'].dropna()
    fig_h = go.Figure(go.Histogram(
        x=vals, nbinsx=45,
        marker=dict(
            color=vals,
            colorscale=[[0,'#00E676'],[.1,'#AEEA00'],[.4,'#FFD600'],
                        [.6,'#FF6D00'],[.8,'#DD2C00'],[1,'#9C27B0']],
            cmin=0, cmax=500, opacity=.82, line=dict(width=0)
        ),
        hovertemplate='AQI range: %{x}<br>Count: %{y}<extra></extra>'
    ))
    fig_h.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#5A7A94'), height=280,
        margin=dict(l=0,r=0,t=4,b=0),
        xaxis=dict(showgrid=False, color='#2A4A60', title='AQI Value', title_font=dict(size=11)),
        yaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,.05)', color='#2A4A60',
                   title='Count', title_font=dict(size=11)),
        bargap=0.05
    )
    st.plotly_chart(fig_h, use_container_width=True)

    # Donut
    bins   = [0, 50, 100, 200, 300, 400, 9999]
    labels = ['Good','Satisfactory','Moderate','Poor','Very Poor','Severe']
    cdnts  = ['#00E676','#AEEA00','#FFD600','#FF6D00','#DD2C00','#9C27B0']
    data['_cat'] = pd.cut(data['aqi_value'], bins=bins, labels=labels)
    cat_counts   = data['_cat'].value_counts().reindex(labels).fillna(0)

    fig_d = go.Figure(go.Pie(
        labels=cat_counts.index, values=cat_counts.values, hole=.6,
        marker=dict(colors=cdnts, line=dict(width=0)),
        textfont=dict(family='Space Grotesk', size=11),
        hovertemplate='<b>%{label}</b><br>Count: %{value:,}<br>Share: %{percent}<extra></extra>'
    ))
    fig_d.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', color='#5A7A94'), height=240,
        margin=dict(l=0,r=0,t=8,b=0), showlegend=True,
        legend=dict(font=dict(family='Inter', size=11, color='#7A9AB0'), orientation='v', x=1, y=.5)
    )
    fig_d.add_annotation(text='Category<br>Split', x=.5, y=.5,
                         font=dict(family='Space Grotesk', size=12, color='#5A7A94'), showarrow=False)
    st.plotly_chart(fig_d, use_container_width=True)

with cd2:
    top10 = (data.groupby(['state','area'])['aqi_value']
             .mean().sort_values(ascending=False).head(10).reset_index())
    rows  = ""
    for i, r in top10.iterrows():
        _, c, em, _ = get_aqi_info(r['aqi_value'])
        rows += f"""
        <div class="rank-row">
          <span class="rank-n">#{i+1:02d}</span>
          <span class="rank-nm">{r['area']}<br>
            <span style="font-size:10px;color:#1A3A50;">{r['state']}</span>
          </span>
          <span class="rank-v" style="color:{c};">{r['aqi_value']:.0f}</span>
        </div>"""
    st.markdown(f"""
    <div style="font-family:'Space Grotesk',sans-serif;font-size:13px;
                font-weight:600;color:#8AAABB;margin-bottom:12px;">
      🏭 Most Polluted Areas
    </div>
    <div style="max-height:520px;overflow-y:auto;">{rows}</div>
    """, unsafe_allow_html=True)

st.markdown("---")


# ═══════════════════════════════════════════════
# §5  ML PREDICTION ENGINE
# ═══════════════════════════════════════════════
st.markdown('<div class="sec-eyebrow">Machine Learning</div>', unsafe_allow_html=True)
st.markdown('<div class="sec-title">🔮 AQI Prediction Engine</div>', unsafe_allow_html=True)
st.markdown("""
<div style="font-family:'Inter',sans-serif;font-size:13px;color:#3A5A70;margin-bottom:18px;">
  Configure the parameters below — our trained model will forecast the Air Quality Index
  and generate a personalised health advisory.
</div>""", unsafe_allow_html=True)

pc1, pc2, pc3 = st.columns(3)
with pc1:
    pred_state = st.selectbox("📍 State",    sorted(data['state'].dropna().unique()), key="ps")
with pc2:
    pred_areas = data[data['state'] == pred_state]['area'].dropna().unique()
    pred_area  = st.selectbox("🏘️ Area",     sorted(pred_areas), key="pa")
with pc3:
    pollutant  = st.selectbox("🧪 Pollutant", data['prominent_pollutants'].dropna().unique(), key="pp")

stations = st.slider("🛰️ Monitoring Stations in Area", 0, 50, 5)

if st.button("⚡  Run AQI Prediction", key="predict_btn"):
    try:
        s_enc    = le_state.transform([pred_state])[0]
        a_enc    = le_area.transform([pred_area])[0]
        p_enc    = le_pollutant.transform([pollutant])[0]
        aqi_pred = round(float(model.predict([[s_enc, a_enc, stations, p_enc]])[0]), 1)
        pc2_, pcolor, pemoji, padvice = get_aqi_info(aqi_pred)

        outdoor = 'Freely safe'   if aqi_pred <= 100 else ('Limit if sensitive' if aqi_pred <= 200 else 'Avoid')
        mask    = 'Not required'  if aqi_pred <= 100 else ('Recommended'        if aqi_pred <= 200 else 'Mandatory')
        windows = 'Open'          if aqi_pred <= 100 else ('Partly open'        if aqi_pred <= 200 else 'Keep closed')
        purif   = 'Optional'      if aqi_pred <= 100 else ('Suggested'          if aqi_pred <= 200 else 'Essential')

        st.markdown(f"""
        <div class="glass-card" style="border-color:{pcolor}28;margin-top:14px;">
          <div style="display:flex;align-items:center;gap:32px;flex-wrap:wrap;">
            <div style="text-align:center;flex-shrink:0;">
              {make_gauge(aqi_pred, "pred")}
              <div style="margin-top:6px;">
                <span class="pill" style="background:{pcolor}18;color:{pcolor};border:1px solid {pcolor}35;">
                  {pemoji}&nbsp; {pc2_}
                </span>
              </div>
            </div>
            <div style="flex:1;min-width:220px;">
              <div style="font-family:'Space Grotesk',sans-serif;font-size:10px;color:#3A5A70;text-transform:uppercase;letter-spacing:.12em;">Predicted Result</div>
              <div style="font-family:'Space Grotesk',sans-serif;font-size:32px;font-weight:700;color:{pcolor};margin:6px 0 10px;">AQI {aqi_pred}</div>
              <div style="font-family:'Inter',sans-serif;font-size:13px;color:#6A8A9A;line-height:1.6;margin-bottom:14px;">{padvice}</div>
              <div style="display:flex;flex-wrap:wrap;gap:8px;">
                <span style="background:rgba(0,212,255,.07);border:1px solid rgba(0,212,255,.15);padding:4px 12px;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#5A7A90;">📍 {pred_area}</span>
                <span style="background:rgba(0,212,255,.07);border:1px solid rgba(0,212,255,.15);padding:4px 12px;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#5A7A90;">🧪 {pollutant}</span>
                <span style="background:rgba(0,212,255,.07);border:1px solid rgba(0,212,255,.15);padding:4px 12px;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:11px;color:#5A7A90;">🛰️ {stations} stations</span>
              </div>
            </div>
          </div>
        </div>
        <div style="background:{pcolor}08;border:1px solid {pcolor}1A;border-radius:13px;padding:20px 24px;margin-top:-6px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:11px;color:{pcolor};text-transform:uppercase;letter-spacing:.12em;margin-bottom:14px;">⚕️ Personalised Health Recommendations</div>
          <div class="health-grid">
            <div class="health-cell">🏃 <strong style="color:#A0C0CC;">Outdoor Exercise</strong><br>{outdoor}</div>
            <div class="health-cell">😷 <strong style="color:#A0C0CC;">Mask Required</strong><br>{mask}</div>
            <div class="health-cell">🪟 <strong style="color:#A0C0CC;">Keep Windows</strong><br>{windows}</div>
            <div class="health-cell">🌿 <strong style="color:#A0C0CC;">Air Purifier</strong><br>{purif}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Prediction error: {e} — ensure encoders contain the selected values.")

st.markdown("---")


# ═══════════════════════════════════════════════
# §6  DOWNLOAD
# ═══════════════════════════════════════════════
st.markdown('<div class="sec-eyebrow">Export</div>', unsafe_allow_html=True)
st.markdown('<div class="sec-title">📥 Download Filtered Data</div>', unsafe_allow_html=True)

dl1, dl2 = st.columns([4, 1])
with dl1:
    st.markdown(f"""
    <div style="font-family:'Inter',sans-serif;font-size:13px;color:#3A5A70;padding-top:8px;">
      Exporting <strong style="color:#9ABACF">{len(filtered):,} records</strong> for
      <strong style="color:#9ABACF">{area}, {state}</strong> &nbsp;·&nbsp;
      Avg AQI <strong style="color:#00D4FF">{avg_aqi}</strong>
    </div>""", unsafe_allow_html=True)
with dl2:
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button("⬇ Export CSV", data=csv,
                       file_name=f'aeroscan_{state}_{area}.csv'.replace(' ','_'),
                       mime='text/csv', use_container_width=True)

# Footer
st.markdown("""
<div style="text-align:center;padding:36px 0 14px;font-family:'JetBrains Mono',monospace;
            font-size:10px;color:#1A3050;letter-spacing:.1em;">
  ⬡ AEROSCAN &nbsp;·&nbsp; India Air Quality Intelligence Platform &nbsp;·&nbsp; ML-Powered Analytics
</div>""", unsafe_allow_html=True)
