import streamlit as st
import pandas as pd
import urllib.parse

def load_csv(filename):
    df = pd.read_csv(filename)
    for col in df.select_dtypes(include=['object']):
        df[col] = df[col].str.strip()
    return df

TARGET_ABM   = "Rajesh Pawar"
TARGET_MONTH = "2026-04"

if "target_name" in st.query_params:
    TARGET_ABM = urllib.parse.unquote(st.query_params["target_name"])

def get_ordinal(n):
    if 11 <= (n % 100) <= 13: return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")

display_date = TARGET_MONTH

try:
    daily_df = load_csv("Daily_TBM_Visits_ZBM_Context.csv")
    month_data = daily_df[daily_df['Year_Month'] == TARGET_MONTH]
    if not month_data.empty:
        d_min = pd.to_datetime(month_data['Date'].min())
        d_max = pd.to_datetime(month_data['Date'].max())
        start_str = f"{get_ordinal(d_min.day)} {d_min.strftime('%b %Y')}"
        end_str = f"{get_ordinal(d_max.day)} {d_max.strftime('%b %Y')}"
        display_date = f"{start_str} to {end_str}"
except Exception:
    pass

st.set_page_config(page_title="ABM Performance Report", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; background-color: #dde3ec !important; color: #1a1a2e; }
.block-container { padding: 1.2rem 2rem 1.5rem 2rem !important; max-width: 1100px !important; margin: 0 auto !important; }
#MainMenu, footer, header { visibility: hidden; }
h1,h2,h3,h4 { margin:0!important; padding:0!important; }
.email-header { background: linear-gradient(135deg, #0d2b5e 0%, #1a3a6b 60%, #1e4480 100%); padding: 18px 36px 14px 36px; border-bottom: 4px solid #f5a623; border-radius: 6px 6px 0 0; }
.email-eyebrow { font-size: .82rem; font-weight:700; letter-spacing:3px; text-transform:uppercase; color:#f5a623; margin-bottom:6px; }
.email-title { font-size: 2.1rem; font-weight:700; color:#fff; margin-bottom:6px; letter-spacing:-.3px; }
.email-meta-row { display:flex; gap:24px; flex-wrap:wrap; }
.email-meta-item { font-size: .90rem; color:#93afd4; }
.email-meta-item b { color:#c8daee; font-weight:600; }
.email-body-wrap { background:#fff; padding: 16px 36px 20px 36px; border-radius:0 0 6px 6px; box-shadow:0 4px 18px rgba(0,0,0,.13); }
.sec-head { font-size: .80rem; font-weight:800; letter-spacing:2.5px; text-transform:uppercase; color:#0d2b5e; border-bottom:2px solid #f5a623; padding-bottom:5px; margin: 16px 0 10px 0; }
.sec-head:first-child { margin-top: 0; }
div[data-testid="metric-container"] { background:#f2f6fc!important; border:1px solid #d0daea!important; border-top:3px solid #0d2b5e!important; border-left:1px solid #d0daea!important; border-radius:5px!important; padding: 10px 14px 10px!important; box-shadow:none!important; text-align:center!important; }
div[data-testid="stMetricLabel"] > div { font-size:.65rem!important; font-weight:800!important; text-transform:uppercase!important; letter-spacing:1.2px!important; color:#5a6e8a!important; text-align:center!important; }
div[data-testid="stMetricValue"] > div { font-size:1.65rem!important; font-weight:700!important; color:#0d2b5e!important; text-align:center!important; letter-spacing:-.5px!important; }
.itag { display:inline-flex; align-items:center; gap:4px; padding:3px 10px; border-radius:3px; font-size:.69rem; font-weight:700; letter-spacing:.4px; margin-bottom:5px; }
.itag-orange { background:#fff3e0; color:#b85c00; border:1px solid #f5c07a; }
.itag-red    { background:#fdecea; color:#b71c1c; border:1px solid #ef9a9a; }
.itag-green  { background:#e8f5e9; color:#1b5e20; border:1px solid #81c784; }
.itag-blue   { background:#e3f0fb; color:#0d47a1; border:1px solid #90bfe8; }
.bx { padding: 8px 14px; border-radius:4px; font-size:.92rem; line-height:1.5; margin-bottom:7px; border-left:4px solid; }
.bx-success { background:#f0faf3; border-color:#34a853; color:#1b5e20; }
.bx-warn    { background:#fffbf0; border-color:#f9ab00; color:#7a4e00; }
.bx-info    { background:#e8f4fd; border-color:#1a73e8; color:#0d3880; }
.bx-danger  { background:#fdecea; border-color:#ea4335; color:#8c1a10; }
.sub-lbl { font-size:.85rem; font-weight:700; color:#2c3e6b; margin: 8px 0 5px 0; }
.legend  { font-size:.75rem; color:#8a9ab5; margin-top:4px; margin-bottom:2px; }
hr.div   { border:none; border-top:1px solid #e4eaf4; margin: 14px 0; }
.tbl-wrap { width: 100%; margin-bottom: 4px; border-radius: 6px; border: 1px solid #d0daea; overflow: visible; }
table.rtbl { width: 100%; border-collapse: collapse; font-size: 1.0rem; table-layout: fixed; }
table.rtbl thead tr { background:#0d2b5e; color:#fff; }
table.rtbl thead th { padding: 8px 12px; text-align: left; font-size: .85rem; font-weight: 700; letter-spacing: .8px; text-transform: uppercase; border: none; word-break: break-word; }
table.rtbl thead th:not(:first-child) { text-align: center; }
table.rtbl tbody tr:nth-child(even)   { background: #f6f8fc; }
table.rtbl tbody tr:nth-child(odd)    { background: #ffffff; }
table.rtbl tbody tr:hover             { background: #eef3fb; }
table.rtbl tbody td { padding: 7px 12px; border-bottom: 1px solid #e8edf5; color: #1e2a42; vertical-align: middle; word-break: break-word; white-space: normal; }
table.rtbl tbody td:not(:first-child) { text-align: center; font-weight: 600; }
table.rtbl tbody td:first-child       { font-weight: 600; color: #0d2b5e; }
.pill { display:inline-block; padding:3px 12px; border-radius:20px; font-size:.9rem; font-weight:700; letter-spacing:.3px; }
.pill-red    { background:#fdecea; color:#b71c1c; }
.pill-orange { background:#fff3e0; color:#b85c00; }
.pill-amber  { background:#fff8e1; color:#856404; }
.pill-green  { background:#e8f5e9; color:#1b5e20; }
.pill-blue   { background:#e3f0fb; color:#0d47a1; }
.email-footer { background:#f2f6fc; border-top:1px solid #d0daea; padding: 8px 36px; font-size:.7rem; color:#8a9ab5; text-align:center; border-radius:0 0 6px 6px; margin-top:-2px; }
</style>
""", unsafe_allow_html=True)

def bx(msg, kind="info"):
    k = {"success":"bx-success","warn":"bx-warn","info":"bx-info","danger":"bx-danger"}.get(kind,"bx-info")
    st.markdown(f'<div class="bx {k}">{msg}</div>', unsafe_allow_html=True)

def pill(text, cls): return f'<span class="pill {cls}">{text}</span>'
def backlog_pill(val):
    v = int(val)
    if v >= 15: c = "pill-red"
    elif v >= 10: c = "pill-orange"
    elif v >= 5:  c = "pill-amber"
    else:         c = "pill-green"
    return pill(str(v), c)

def completed_pill(completed, elapsed):
    c_val, e = int(completed), int(elapsed)
    diff = e - c_val
    if diff <= 0:   c = "pill-green"
    elif diff <= 3: c = "pill-amber"
    elif diff <= 8: c = "pill-orange"
    else:           c = "pill-red"
    return pill(str(c_val), c)

def adherence_pill(val):
    v = float(val)
    return pill(f"{v:.1f}%", "pill-green" if v >= 90 else "pill-blue" if v >= 80 else "pill-amber" if v >= 60 else "pill-orange")
def unique_pct_pill(val):
    v = float(val)
    return pill(f"{v:.1f}%", "pill-red" if v < 60 else "pill-orange" if v < 75 else "pill-amber" if v < 90 else "pill-green")
def render_table(headers, rows_html):
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in row)}</tr>" for row in rows_html[:5])
    st.markdown(f'<div class="tbl-wrap"><table class="rtbl"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>', unsafe_allow_html=True)
def legend(text): st.markdown(f'<div class="legend">{text}</div>', unsafe_allow_html=True)

st.markdown(f"""
<div class="email-header">
<div class="email-eyebrow">📊 &nbsp; ABM Performance Intelligence Report</div>
<div class="email-title">Monthly Performance Dashboard</div>
<div class="email-meta-row">
<div class="email-meta-item">ABM Name: <b>{TARGET_ABM}</b></div>
<div class="email-meta-item">Reporting Period: <b>{display_date}</b></div>
</div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="email-body-wrap">', unsafe_allow_html=True)

st.markdown('<div class="sec-head">📈 Monthly KPI Summary</div>', unsafe_allow_html=True)
try:
    kpi_df = load_csv("ABM_Monthly_KPIs.csv")
    kf = kpi_df[(kpi_df['ABM'] == TARGET_ABM) & (kpi_df['Year_Month'] == TARGET_MONTH)]
    if not kf.empty:
        k = kf.iloc[0]
        c1,c2,c3,c4 = st.columns(4)

        box_css = """
        <div style="background-color:#ffffff; border-radius:8px; padding:15px; text-align:center; border:1px solid #e0e0e0; height:100%; box-shadow:0 2px 4px rgba(0,0,0,0.05);">
            <div style="font-size:13px; font-weight:bold; color:#7f8c8d; text-transform:uppercase; margin-bottom:8px; min-height:35px; display:flex; align-items:center; justify-content:center;">{title}</div>
            <div style="font-size:28px; font-weight:800; color:#2c3e50; margin-bottom:12px;">{value}</div>
            <hr style="margin:12px 0; border:0; border-top:1px solid #eee;">
            <div style="font-size:14px; color:#555; text-align:left; line-height:1.8;">
                {details}
            </div>
        </div>
        """

        with c1:
            details_1 = f"<b>Total Visits:</b> {int(k['Total Visits']):,}<br><b>Reporting TBMs:</b> {int(k['Unique TBMs Reporting'])}<br><b>Working Days:</b> {int(k['Working Days'])}"
            st.markdown(box_css.format(title="Avg Visits / TBM / Day", value=f"{k['Avg Visits per TBM per Day']:.2f}", details=details_1), unsafe_allow_html=True)

        with c2:
            cor_val = k['COR Retailer Visits Ratio']
            disp_cor = cor_val if cor_val > 1 else cor_val * 100
            details_2 = f"<b>COR Visits:</b> {int(k['COR Visits']):,}<br><b>Total Visits:</b> {int(k['Total Visits']):,}"
            st.markdown(box_css.format(title="COR Retailer Visits %", value=f"{disp_cor:.1f}%", details=details_2), unsafe_allow_html=True)

        with c3:
            did_val = k['Distributor Retailer Visits Ratio']
            disp_did = did_val if did_val > 1 else did_val * 100
            details_3 = f"<b>Distributor Visits:</b> {int(k['Distributor Visits']):,}<br><b>Total Visits:</b> {int(k['Total Visits']):,}"
            st.markdown(box_css.format(title="Distributor Retailer Visits %", value=f"{disp_did:.1f}%", details=details_3), unsafe_allow_html=True)

        with c4:
            details_4 = f"<b>TBMs ≥ 80%:</b> {int(k['Workday Completion (#TBMs Adherent)'])}<br><b>Total TBMs:</b> {int(k['Unique TBMs Reporting'])}"
            st.markdown(box_css.format(title="Workday Completion %", value=f"{k['Workday Completion %']:.1f}%", details=details_4), unsafe_allow_html=True)
    else:
        bx(f"⚠ No KPI data for <b>{TARGET_ABM}</b> in <b>{TARGET_MONTH}</b>.", "warn")
except FileNotFoundError:
    bx("⚠ <b>ABM_Monthly_KPIs.csv</b> not found.", "warn")
st.markdown('<hr class="div">', unsafe_allow_html=True)

st.markdown('<div class="sec-head">📊 Actionable Insights — Last 4 Weeks Trend Analysis</div>', unsafe_allow_html=True)
try:
    d6 = load_csv("ABM_Insight_6_Weekly_Trends.csv")
    d6 = d6[d6['ABM Name'] == TARGET_ABM].copy()
    d6['ZBM Name'] = d6['ZBM Name'].str.title()
    declining   = d6[d6['final_classification'] == 'Declining']
    fluctuating = d6[d6['final_classification'] == 'Fluctuating']
    a1, a2 = st.columns(2, gap="large")
    with a1:
        st.markdown('<div class="sub-lbl"><span class="itag itag-red">📉 Declining ZBMs</span></div>', unsafe_allow_html=True)
        if not declining.empty:
            avg = declining['trend_slope'].mean()
            for _, r in declining.iterrows():
                bx(f"<b>{r['ZBM Name']}</b><br><span style='font-size:.78rem;opacity:.85'>Trend Score: {r['trend_slope']:.2f}</span>", "danger")
            st.markdown(f'<div class="legend">⚠ {len(declining)} ZBM(s) need immediate attention &nbsp;|&nbsp; Avg Trend Score: {avg:.2f}</div>', unsafe_allow_html=True)
        else:
            bx("✅ <b>No ZBMs</b> are on a declining trend over the last 4 weeks.", "success")
    with a2:
        st.markdown('<div class="sub-lbl"><span class="itag itag-orange">📊 Fluctuating ZBMs</span></div>', unsafe_allow_html=True)
        if not fluctuating.empty:
            avg = fluctuating['consistency'].mean()
            for _, r in fluctuating.iterrows():
                bx(f"<b>{r['ZBM Name']}</b><br><span style='font-size:.78rem;opacity:.85'>Consistency Score: {r['consistency']:.2f}</span>", "warn")
            st.markdown(f'<div class="legend">📌 {len(fluctuating)} ZBM(s) need monitoring &nbsp;|&nbsp; Avg Consistency: {avg:.2f}</div>', unsafe_allow_html=True)
        else:
            bx("🌟 <b>Performance is stable</b> — no significant fluctuation detected.", "success")
except FileNotFoundError:
    bx("⚠ ABM_Insight_6_Weekly_Trends.csv not found.", "warn")
st.markdown('<hr class="div">', unsafe_allow_html=True)

col_l, col_r = st.columns(2, gap="large")
with col_l:
    st.markdown('<div class="sec-head">🔧 Improvement Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-lbl"><span class="itag itag-orange">⚠ Issue</span> &nbsp;ZBMs Visiting Same Retailer Multiple Times (&lt;= 60%)</div>', unsafe_allow_html=True)
    try:
        d = load_csv("ABM_Insight_1_Same_Retailer.csv")
        d = d[d['ABM'] == TARGET_ABM].copy()
        if not d.empty:
            d['ZBM'] = d['ZBM'].str.title()
            rows = [[r['ZBM'], int(r['Total Visits']), int(r['Unique Visits']), unique_pct_pill(r['Unique %'])] for _, r in d.iterrows()]
            render_table(["ZBM Name","Total Visits","Unique Visits","Unique %"], rows)
            legend("🔴 &lt;60% &nbsp;|&nbsp; 🟠 60–75% &nbsp;|&nbsp; 🟡 75–90% &nbsp;|&nbsp; 🟢 ≥90%")
        else:
            bx("✅ All ZBMs maintain healthy unique visits without repetition.", "success")
    except FileNotFoundError:
        bx("⚠ ABM_Insight_1_Same_Retailer.csv not found.", "warn")
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="sub-lbl"><span class="itag itag-red">⏳ Backlog</span> &nbsp;ZBMs with Workday Completion Backlog</div>', unsafe_allow_html=True)
    try:
        d = load_csv("ABM_Insight_3_Workday_Backlog.csv")
        d = d[d['ABM'] == TARGET_ABM].copy()
        if not d.empty:
            d['ZBM'] = d['ZBM'].str.title()
            rows = [[r['ZBM'], completed_pill(r['Completed Workdays'], r['Elapsed Workdays']), int(r['Elapsed Workdays']), backlog_pill(r['Backlog'])] for _, r in d.iterrows()]
            render_table(["ZBM Name", "Completed", "Elapsed", "Backlog"], rows)
            legend("🔴 Backlog ≥15 &nbsp;|&nbsp; 🟠 10–14 &nbsp;|&nbsp; 🟡 5–9 &nbsp;|&nbsp; 🟢 &lt;5")
        else:
            bx("✅ No ZBMs have a workday completion backlog.", "success")
    except FileNotFoundError:
        bx("⚠ ABM_Insight_3_Workday_Backlog.csv not found.", "warn")

with col_r:
    st.markdown('<div class="sec-head">🏆 Appreciable Insights</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-lbl"><span class="itag itag-green">✔ Star</span> &nbsp;ZBMs with Consistent Adherence</div>', unsafe_allow_html=True)
    try:
        d = load_csv("ABM_Insight_4_Consistent_Adherence.csv")
        d = d[d['ABM'] == TARGET_ABM].copy()
        if not d.empty:
            d['ZBM'] = d['ZBM'].str.title()
            rows = [[r['ZBM'], int(r['Completed Workdays']), int(r['Elapsed Workdays']), adherence_pill(r['Adherence %'])] for _, r in d.iterrows()]
            render_table(["ZBM Name", "Completed", "Elapsed", "Adherence %"], rows)
            legend("🟢 ≥90% &nbsp;|&nbsp; 🔵 80–89% &nbsp;|&nbsp; 🟡 60–79% &nbsp;|&nbsp; 🟠 &lt;60%")
        else:
            bx("📌 No ZBMs have reached the 80% adherence threshold yet.", "info")
    except FileNotFoundError:
        bx("⚠ ABM_Insight_4_Consistent_Adherence.csv not found.", "warn")
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="sub-lbl"><span class="itag itag-blue">🌐 Top</span> &nbsp;ZBMs Visiting Diverse Retailers (> 90%)</div>', unsafe_allow_html=True)
    try:
        d = load_csv("ABM_Insight_5_Different_Retailers.csv")
        d = d[d['ABM'] == TARGET_ABM].copy()
        if not d.empty:
            d['ZBM'] = d['ZBM'].str.title()
            rows = [[r['ZBM'], int(r['Total Visits']), int(r['Unique Visits']), unique_pct_pill(r['Unique %'])] for _, r in d.iterrows()]
            render_table(["ZBM Name","Total Visits","Unique Visits","Unique %"], rows)
            legend("🟢 ≥90% &nbsp;|&nbsp; 🟡 75–89% &nbsp;|&nbsp; 🟠 60–74% &nbsp;|&nbsp; 🔴 &lt;60%")
        else:
            bx("📈 ZBMs can improve unique reach to hit the >90% threshold.", "info")
    except FileNotFoundError:
        bx("⚠ ABM_Insight_5_Different_Retailers.csv not found.", "warn")

st.markdown('</div>', unsafe_allow_html=True)

st.markdown("""
<div class="email-footer">
    Auto-generated by ABM Analytics System
&nbsp;·&nbsp; For queries contact your Analytics Team
&nbsp;·&nbsp; <b>Confidential — Internal Use Only</b>
</div>
""", unsafe_allow_html=True)
