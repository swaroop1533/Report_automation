import streamlit as st
import pandas as pd
import urllib.parse
import plotly.graph_objects as go
from collections import Counter

# ── Helpers for Initial Setup ────────────────────────────────────────────────
def load_csv(filename):
    try:
        df = pd.read_csv(filename)
        for col in df.select_dtypes(include=['object']):
            df[col] = df[col].str.strip()
        return df
    except FileNotFoundError:
        return pd.DataFrame() # Return empty if not found

# ── Config ───────────────────────────────────────────────────────────────────
TARGET_ZBM   = "Dinesh Naik"
TARGET_MONTH = "2026-04"

st.set_page_config(page_title="ZBM Performance Report", layout="wide", initial_sidebar_state="collapsed")

if "target_name" in st.query_params:
    TARGET_ZBM = urllib.parse.unquote(st.query_params["target_name"])

# ── Date Range Calculation ───────────────────────────────────────────────────
def get_ordinal(n):
    if 11 <= (n % 100) <= 13: return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")

display_date = TARGET_MONTH
daily_df = load_csv("Daily_TBM_Visits_ZBM_Context.csv")
if not daily_df.empty:
    month_data = daily_df[daily_df['Year_Month'] == TARGET_MONTH]
    if not month_data.empty:
        d_min = pd.to_datetime(month_data['Date'].min())
        d_max = pd.to_datetime(month_data['Date'].max())
        display_date = f"{get_ordinal(d_min.day)} {d_min.strftime('%b %Y')} to {get_ordinal(d_max.day)} {d_max.strftime('%b %Y')}"

# ── CSS (Completely overhauled for Target UI) ────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #f4f6f8 !important; /* Light grey background */
    color: #1a1a2e;
}

.block-container {
    padding: 0rem 2rem 2rem 2rem !important;
    max-width: 1400px !important;
    margin: 0 auto !important;
}

#MainMenu, footer, header { visibility: hidden; }

/* ── Top Blue Banner ── */
.top-banner {
    background-color: #004b87; /* Corteva Blue */
    color: white;
    padding: 12px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-radius: 0 0 8px 8px;
    margin-bottom: 20px;
}
.banner-title { font-size: 14px; font-weight: 600; letter-spacing: 1px; text-transform: uppercase; }
.banner-meta { font-size: 12px; font-weight: 400; display: flex; gap: 20px; }

/* ── Dashboard Header ── */
.dash-header { margin-bottom: 24px; }
.dash-title { font-size: 28px; font-weight: 700; color: #1e293b; margin-bottom: 8px; }
.dash-subtitle { font-size: 13px; color: #64748b; font-weight: 500; }
.dash-subtitle b { color: #0f172a; }

/* ── Cards ── */
.card {
    background: #ffffff;
    border-radius: 10px;
    padding: 20px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    height: 100%;
}
.card-title {
    font-size: 12px; font-weight: 700; color: #475569;
    text-transform: uppercase; letter-spacing: 0.5px;
    margin-bottom: 16px; border-bottom: 1px solid #f1f5f9; padding-bottom: 8px;
}

/* ── KPI Specifics ── */
.kpi-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;}
.kpi-icon { width: 45px; height: 45px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }
.kpi-icon svg { width: 24px; height: 24px; }
.kpi-blue { background: #e0f2fe; color: #0284c7; }
.kpi-green { background: #dcfce7; color: #16a34a; }
.kpi-purple { background: #f3e8ff; color: #9333ea; }
.kpi-orange { background: #ffedd5; color: #ea580c; }

.kpi-val { font-size: 28px; font-weight: 700; color: #0f172a; }
.kpi-label { font-size: 13px; font-weight: 600; color: #334155; }
.kpi-sub { font-size: 11px; color: #64748b; margin-top: 4px;}

.kpi-footer { display: flex; justify-content: space-between; font-size: 12px; color: #64748b; border-top: 1px solid #f1f5f9; padding-top: 10px; margin-top: 10px;}
.kpi-footer strong { color: #334155; font-weight: 600;}

/* ── Actionable Alerts ── */
.alert-box { padding: 10px; border-radius: 6px; margin-bottom: 8px; background: #fff8f8; border: 1px solid #ffe4e6; }
.alert-title { font-size: 13px; font-weight: 600; color: #b91c1c; }
.alert-sub { font-size: 11px; color: #ef4444; display:flex; gap: 6px; margin-top: 4px; }
.badge { padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: 600; background: #fee2e2; color: #b91c1c;}

/* ── Tables ── */
.tbl-wrap { width: 100%; border-radius: 6px; overflow: hidden; border: 1px solid #e2e8f0; margin-top: 10px; }
table.rtbl { width: 100%; border-collapse: collapse; font-size: 12px; }
table.rtbl thead th { background: #f8fafc; padding: 10px; text-align: left; font-weight: 600; color: #475569; border-bottom: 2px solid #e2e8f0; }
table.rtbl tbody td { padding: 10px; border-bottom: 1px solid #e2e8f0; color: #334155; }
table.rtbl tbody tr:last-child td { border-bottom: none; }

/* ── Insight Headers ── */
.insight-hdr { display: flex; align-items: center; gap: 12px; margin-bottom: 4px; margin-top:16px;}
.insight-icon { border-radius: 4px; width: 32px; height: 32px; display:flex; align-items:center; justify-content:center; color: white;}
.bg-red { background: #ef4444; } .bg-orange { background: #f97316; } .bg-yellow { background: #eab308; }
.bg-blue { background: #3b82f6; } .bg-green { background: #22c55e; }
.insight-text h4 { margin:0; font-size: 13px; color: #0f172a; font-weight: 600; }
.insight-text p { margin:0; font-size: 11px; color: #64748b; }
</style>
""", unsafe_allow_html=True)

# ── UI Components Header ─────────────────────────────────────────────────────
st.markdown(f"""
<div class="top-banner">
    <div style="display:flex; align-items:center; gap:15px;">
        <!-- Replace with actual Corteva SVG if needed -->
        <h3 style="margin:0; font-weight:800; letter-spacing:1px;">CORTEVA</h3>
        <span class="banner-title">| ZBM PERFORMANCE INTELLIGENCE REPORT</span>
    </div>
    <div class="banner-meta">
        <span>📅 Reporting Period: <b>Apr 2026</b></span>
        <span>🔒 Classification: <b>Confidential - Internal</b></span>
    </div>
</div>
<div class="dash-header">
    <div class="dash-title">Monthly Performance Dashboard</div>
    <div class="dash-subtitle">
        ZBM Name: <b>{TARGET_ZBM}</b> &nbsp;|&nbsp; 
        Reporting Period: <b>{display_date}</b>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  KPI SUMMARY SECTION
# ══════════════════════════════════════════════════════════════════════════════
kpi_df = load_csv("ZBM_Monthly_KPIs.csv")
k = {}
if not kpi_df.empty:
    kf = kpi_df[(kpi_df['ZBM'] == TARGET_ZBM) & (kpi_df['Year_Month'] == TARGET_MONTH)]
    if not kf.empty:
        k = kf.iloc[0].to_dict()

# Fallback values if data is missing
k_vals = {
    'Avg Visits per TBM per Day': k.get('Avg Visits per TBM per Day', 0),
    'Total Visits': k.get('Total Visits', 0),
    'Unique TBMs Reporting': k.get('Unique TBMs Reporting', 0),
    'Working Days': k.get('Working Days', 0),
    'COR Retailer Visits Ratio': k.get('COR Retailer Visits Ratio', 0),
    'COR Visits': k.get('COR Visits', 0),
    'Distributor Retailer Visits Ratio': k.get('Distributor Retailer Visits Ratio', 0),
    'Distributor Visits': k.get('Distributor Visits', 0),
    'Workday Completion %': k.get('Workday Completion %', 0),
    'Workday Completion (#TBMs Adherent)': k.get('Workday Completion (#TBMs Adherent)', 0)
}

c1, c2, c3, c4 = st.columns(4)

# Card 1
with c1:
    st.markdown(f"""
    <div class="card">
        <div class="card-title">KPI SUMMARY</div>
        <div class="kpi-row">
            <div class="kpi-icon kpi-blue">👤</div> <!-- REPLACE EMOJI WITH YOUR SVG IF NEEDED -->
            <div style="text-align:right;">
                <div class="kpi-label">Avg. Visits per TBM per Day</div>
                <div class="kpi-sub">(excl. Sundays)</div>
                <div class="kpi-val" style="color:#0284c7;">{k_vals['Avg Visits per TBM per Day']:.2f}</div>
            </div>
        </div>
        <div class="kpi-footer">
            <div style="text-align:center;">Total Visits<br><strong>{int(k_vals['Total Visits'])}</strong></div>
            <div style="text-align:center;">Reporting TBMs<br><strong>{int(k_vals['Unique TBMs Reporting'])}</strong></div>
            <div style="text-align:center;">Working Days<br><strong>{int(k_vals['Working Days'])}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Card 2
with c2:
    val = k_vals['COR Retailer Visits Ratio']
    cor_pct = val if val > 1 else val * 100
    st.markdown(f"""
    <div class="card" style="padding-top:54px;">
        <div class="kpi-row">
            <div class="kpi-icon kpi-green">🏪</div>
            <div style="text-align:right;">
                <div class="kpi-label">COR Retailer Visit Share</div>
                <div class="kpi-val" style="color:#16a34a;">{cor_pct:.1f}%</div>
            </div>
        </div>
        <div class="kpi-footer">
            <div style="text-align:center;">COR Visits<br><strong>{int(k_vals['COR Visits'])}</strong></div>
            <div style="text-align:center;">Total Visits<br><strong>{int(k_vals['Total Visits'])}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Card 3
with c3:
    val = k_vals['Distributor Retailer Visits Ratio']
    dist_pct = val if val > 1 else val * 100
    st.markdown(f"""
    <div class="card" style="padding-top:54px;">
        <div class="kpi-row">
            <div class="kpi-icon kpi-purple">🚚</div>
            <div style="text-align:right;">
                <div class="kpi-label">Distributor Retailer Visit Share</div>
                <div class="kpi-val" style="color:#9333ea;">{dist_pct:.1f}%</div>
            </div>
        </div>
        <div class="kpi-footer">
            <div style="text-align:center;">Distributor Visits<br><strong>{int(k_vals['Distributor Visits'])}</strong></div>
            <div style="text-align:center;">Total Visits<br><strong>{int(k_vals['Total Visits'])}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Card 4
with c4:
    st.markdown(f"""
    <div class="card" style="padding-top:54px;">
        <div class="kpi-row">
            <div class="kpi-icon kpi-orange">📅</div>
            <div style="text-align:right;">
                <div class="kpi-label">Workday Completion Rate</div>
                <div class="kpi-sub">(% TBMs ≥ 80% threshold)</div>
                <div class="kpi-val" style="color:#ea580c;">{k_vals['Workday Completion %']:.1f}%</div>
            </div>
        </div>
        <div class="kpi-footer">
            <div style="text-align:center;">TBMs ≥ 80%<br><strong>{int(k_vals['Workday Completion (#TBMs Adherent)'])}</strong></div>
            <div style="text-align:center;">Total TBMs<br><strong>{int(k_vals['Unique TBMs Reporting'])}</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  ACTIONABLE INSIGHTS & KPI TREND (Middle Row)
# ══════════════════════════════════════════════════════════════════════════════
m1, m2 = st.columns([6, 4], gap="large")

# MULTI KPI AT RISK LOGIC
red_tbms = []
d1 = load_csv("Insight_1_Same_Retailer.csv")
if not d1.empty:
    d1 = d1[d1['ZBM'] == TARGET_ZBM]
    red_tbms.extend(d1[d1['Unique %'] < 60]['TBM'].str.title().tolist())

d3 = load_csv("Insight_3_Workday_Backlog.csv")
if not d3.empty:
    d3 = d3[d3['ZBM'] == TARGET_ZBM]
    # Assuming difference > 8 is red based on your previous code
    red_tbms.extend(d3[(d3['Elapsed Workdays'] - d3['Completed Workdays']) > 8]['TBM'].str.title().tolist())

tbm_counts = Counter(red_tbms)
multi_risk_tbms = [tbm for tbm, count in tbm_counts.items() if count >= 2]

with m1:
    st.markdown("""
    <div class="card">
        <div class="card-title">ACTIONABLE INSIGHTS – LAST 4 WEEKS TREND ANALYSIS</div>
    """, unsafe_allow_html=True)
    
    a1, a2, a3 = st.columns(3)
    
    # 1. Declining
    with a1:
        st.markdown('<div style="font-size:12px; font-weight:700; color:#b91c1c; margin-bottom:10px;">⚠ Declining TBMs</div>', unsafe_allow_html=True)
        d6 = load_csv("Insight_6_Weekly_Trends.csv")
        if not d6.empty:
            d6 = d6[d6['ZBM Name'] == TARGET_ZBM]
            declining = d6[d6['final_classification'] == 'Declining']
            for _, r in declining.iterrows():
                st.markdown(f"""
                <div class="alert-box">
                    <div class="alert-title">{r['TBM Name'].title()}</div>
                    <div class="alert-sub">Trend Score: {r['trend_slope']:.2f}</div>
                </div>
                """, unsafe_allow_html=True)
    
    # 2. Fluctuating
    with a2:
        st.markdown('<div style="font-size:12px; font-weight:700; color:#ea580c; margin-bottom:10px;">📉 Fluctuating TBMs</div>', unsafe_allow_html=True)
        if not d6.empty:
            fluctuating = d6[d6['final_classification'] == 'Fluctuating']
            for _, r in fluctuating.iterrows():
                st.markdown(f"""
                <div class="alert-box" style="background:#fff7ed; border-color:#ffedd5;">
                    <div class="alert-title" style="color:#c2410c;">{r['TBM Name'].title()}</div>
                    <div class="alert-sub" style="color:#ea580c;">Consistency Score: {r['consistency']:.2f}</div>
                </div>
                """, unsafe_allow_html=True)

    # 3. Multi-KPI Risk
    with a3:
        st.markdown('<div style="font-size:12px; font-weight:700; color:#b91c1c; margin-bottom:10px;">⚠ Multi-KPI At Risk<br><span style="font-size:10px; font-weight:400; color:#64748b;">Poor performance on 2+ KPIs</span></div>', unsafe_allow_html=True)
        if multi_risk_tbms:
            for tbm in multi_risk_tbms:
                st.markdown(f"""
                <div class="alert-box">
                    <div class="alert-title">{tbm}</div>
                    <div class="alert-sub"><span class="badge">Low Visits</span> <span class="badge">Backlog</span></div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="font-size:12px; color:#64748b;">No TBMs at multi-KPI risk.</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with m2:
    st.markdown("""
    <div class="card">
        <div class="card-title">KPI TREND – LAST 4 WEEKS</div>
    """, unsafe_allow_html=True)
    
    # --- PLOTLY CHART ---
    # NOTE: Replace 'trend_data' with your actual historical KPI dataframe!
    trend_data = pd.DataFrame({
        'Week': ['Wk 1', 'Wk 2', 'Wk 3', 'Wk 4'],
        'Avg Visits/Day': [1.2, 1.3, 1.35, 1.36],
        'COR Share (%)': [12, 13, 13.5, 14.0],
        'Distributor Share (%)': [80, 82, 85, 86.0],
        'Workday Completion (%)': [8, 9, 10, 11.1]
    })
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend_data['Week'], y=trend_data['Avg Visits/Day'], mode='lines+markers', name='Avg. Visits/Day', line=dict(color='#0284c7')))
    fig.add_trace(go.Scatter(x=trend_data['Week'], y=trend_data['COR Share (%)'], mode='lines+markers', name='COR Share (%)', line=dict(color='#16a34a')))
    fig.add_trace(go.Scatter(x=trend_data['Week'], y=trend_data['Distributor Share (%)'], mode='lines+markers', name='Distributor Share (%)', line=dict(color='#9333ea')))
    fig.add_trace(go.Scatter(x=trend_data['Week'], y=trend_data['Workday Completion (%)'], mode='lines+markers', name='Workday Completion (%)', line=dict(color='#ea580c')))
    
    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        height=180,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, tickfont=dict(size=10)),
        yaxis=dict(showgrid=True, gridcolor='#f1f5f9', tickfont=dict(size=10))
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  IMPROVEMENT & APPRECIABLE INSIGHTS + TABLES (Bottom Row)
# ══════════════════════════════════════════════════════════════════════════════
def render_clean_table(headers, rows):
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in row)}</tr>" for row in rows)
    return f'<div class="tbl-wrap"><table class="rtbl"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>'

b1, b2 = st.columns(2, gap="large")

with b1:
    st.markdown("""
    <div class="card">
        <div class="card-title" style="color:#0284c7;">IMPROVEMENT INSIGHTS</div>
    """, unsafe_allow_html=True)
    
    # Same Retailer Insight + Table
    st.markdown("""
    <div class="insight-hdr">
        <div class="insight-icon bg-red">↻</div>
        <div class="insight-text">
            <h4>Same Retailer Repeat Visits</h4>
            <p>TBMs with >30% repeat visits to same retailer in a week.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if not d1.empty:
        rows = []
        for _, r in d1.iterrows():
            rows.append([r['TBM'].title(), int(r['Total Visits']), int(r['Unique Visits']), f"{float(r['Unique %']):.1f}%"])
        st.markdown(render_clean_table(["TBM Name", "Total Visits", "Unique Visits", "Unique %"], rows), unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:12px; padding:10px;">No flags triggered for this metric.</div>', unsafe_allow_html=True)

    # Backlog Insight + Table
    st.markdown("""
    <div class="insight-hdr" style="margin-top:20px;">
        <div class="insight-icon bg-yellow">📅</div>
        <div class="insight-text">
            <h4>Workday Completion Backlog</h4>
            <p>TBMs below 80% completion. Backlog = Required - Completed workdays.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if not d3.empty:
        rows = []
        for _, r in d3.iterrows():
            rows.append([r['TBM'].title(), int(r['Completed Workdays']), int(r['Elapsed Workdays']), int(r['Backlog'])])
        st.markdown(render_clean_table(["TBM Name", "Completed", "Elapsed", "Backlog"], rows), unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:12px; padding:10px;">No flags triggered for this metric.</div>', unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)


with b2:
    st.markdown("""
    <div class="card">
        <div class="card-title" style="color:#0284c7;">APPRECIABLE INSIGHTS</div>
    """, unsafe_allow_html=True)
    
    # Consistent Workday Adherence + Table
    st.markdown("""
    <div class="insight-hdr">
        <div class="insight-icon bg-blue">★</div>
        <div class="insight-text">
            <h4>Consistent Workday Completion</h4>
            <p>TBMs maintaining ≥80% workday completion across all weeks.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    d4 = load_csv("Insight_4_Consistent_Adherence.csv")
    if not d4.empty:
        d4 = d4[d4['ZBM'] == TARGET_ZBM]
        rows = []
        for _, r in d4.iterrows():
            rows.append([r['TBM'].title(), int(r['Completed Workdays']), int(r['Elapsed Workdays']), f"{float(r['Adherence %']):.1f}%"])
        st.markdown(render_clean_table(["TBM Name", "Completed", "Elapsed", "Adherence %"], rows), unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:12px; padding:10px;">No flags triggered for this metric.</div>', unsafe_allow_html=True)

    # Diverse Retailers + Table
    st.markdown("""
    <div class="insight-hdr" style="margin-top:20px;">
        <div class="insight-icon bg-green">👥</div>
        <div class="insight-text">
            <h4>High Unique Retailer Coverage</h4>
            <p>TBMs with >85% unique retailer visits in rolling 5-day period.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    d5 = load_csv("Insight_5_Different_Retailers.csv")
    if not d5.empty:
        d5 = d5[d5['ZBM'] == TARGET_ZBM]
        rows = []
        for _, r in d5.iterrows():
            rows.append([r['TBM'].title(), int(r['Total Visits']), int(r['Unique Visits']), f"{float(r['Unique %']):.1f}%"])
        st.markdown(render_clean_table(["TBM Name", "Total Visits", "Unique Visits", "Unique %"], rows), unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:12px; padding:10px;">No flags triggered for this metric.</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)