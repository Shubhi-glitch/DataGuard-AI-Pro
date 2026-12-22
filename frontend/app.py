import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# ─── PAGE CONFIG ───
st.set_page_config(
    page_title="DataGuard AI Pro",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ───
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        font-size: 2.8rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .sub-header {
        text-align: center;
        color: #94A3B8;
        font-size: 1.05rem;
        margin-bottom: 2rem;
    }
    .glass-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(10px);
    }
    .pill {
        display: inline-block;
        padding: 0.3rem 0.9rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    .pill-green { background: rgba(34,197,94,0.15); color: #22C55E; }
    .pill-yellow { background: rgba(234,179,8,0.15); color: #EAB308; }
    .pill-red { background: rgba(239,68,68,0.15); color: #EF4444; }

    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 1rem;
    }
    .stButton button {
        border-radius: 10px;
        font-weight: 600;
        height: 3rem;
    }
    .footer-note {
        text-align: center;
        color: #64748B;
        font-size: 0.8rem;
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

# ─── HEADER ───
st.markdown('<div class="main-header">🛡️ DataGuard AI Pro</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Enterprise Dataset Intelligence Platform — Validate, Clean & Trust Your Data</div>', unsafe_allow_html=True)

# ─── SIDEBAR ───
with st.sidebar:
    st.markdown("### 🛡️ DataGuard AI Pro")
    st.caption("v2.1")
    st.markdown("---")
    page = st.radio("Navigate", ["🏠 Home", "📊 Analyze", "💬 Ask AI", "📜 History"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Built with:**")
    st.caption("FastAPI · Streamlit · Groq AI · Scikit-learn")
    st.markdown("---")
    st.caption("© 2026 DataGuard AI Pro")

# ─── HELPER: GAUGE CHART ───
def quality_gauge(score):
    if score >= 70:
        bar_color = "#22C55E"
    elif score >= 40:
        bar_color = "#EAB308"
    else:
        bar_color = "#EF4444"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={'suffix': "/100", 'font': {'size': 42, 'color': 'white'}},
        gauge={
            'axis': {'range': [0, 100], 'tickcolor': 'white'},
            'bar': {'color': bar_color, 'thickness': 0.3},
            'bgcolor': "rgba(0,0,0,0)",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 40], 'color': 'rgba(239,68,68,0.15)'},
                {'range': [40, 70], 'color': 'rgba(234,179,8,0.15)'},
                {'range': [70, 100], 'color': 'rgba(34,197,94,0.15)'},
            ],
        },
        domain={'x': [0, 1], 'y': [0, 1]}
    ))
    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'color': "white"}
    )
    return fig

def quality_label(score):
    if score >= 70:
        return '<span class="pill pill-green">🟢 Good Quality</span>'
    elif score >= 40:
        return '<span class="pill pill-yellow">🟡 Needs Attention</span>'
    else:
        return '<span class="pill pill-red">🔴 Critical Issues</span>'

@st.cache_data(show_spinner=False)
def fetch_report(analysis, kind):
    res = requests.post(f"{API_URL}/report", json={"analysis": analysis, "type": kind}, timeout=60)
    res.raise_for_status()
    return res.content

# ─── HOME PAGE ───
if page == "🏠 Home":
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📁 Supported Formats", "3", "CSV · Excel · JSON")
    with col2:
        st.metric("🔍 Checks Performed", "6+", "Missing, Dupes, Anomalies...")
    with col3:
        st.metric("🤖 AI-Powered", "Yes", "Groq Llama 3.3")
    with col4:
        st.metric("📄 Export Options", "2", "PDF · Excel")

    st.markdown("---")
    st.markdown("### 🚀 What DataGuard AI Pro Does")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="glass-card">📁 <b>Upload Any Dataset</b><br><br>CSV, Excel, or JSON — drag, drop, done.</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="glass-card">🔍 <b>AI Quality Analysis</b><br><br>Missing values, duplicates, anomalies, inconsistencies — all auto-detected.</div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="glass-card">📄 <b>Export Reports</b><br><br>Professional PDF & Excel reports, ready to share.</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🧭 How It Works")
    st.markdown("""
    1. **Upload** your dataset on the Analyze page
    2. **AI scans** it for quality issues in seconds
    3. **Review** the quality score, charts & AI suggestions
    4. **Ask AI** follow-up questions in plain English
    5. **Download** a clean report to share with your team
    """)

# ─── ANALYZE PAGE ───
elif page == "📊 Analyze":
    st.markdown("## 📊 Dataset Analyzer")
    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx", "xls", "json"],
        help="Supports CSV, Excel, and JSON files"
    )

    if uploaded_file:
        st.success(f"✅ File ready: **{uploaded_file.name}**")

        if st.button("🔍 Analyze Dataset", type="primary", width="stretch"):
            with st.spinner("🤖 AI is scanning your dataset for quality issues..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                    response = requests.post(f"{API_URL}/analyze", files=files)
                    if response.status_code == 200:
                        st.session_state["analysis"] = response.json()
                        st.session_state.pop("exec_summary", None)
                        st.success("✅ Analysis Complete!")
                    else:
                        st.error(f"Server error: {response.text}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    if "analysis" in st.session_state:
        data = st.session_state["analysis"]
        score = data.get("quality_score", 0)
        info = data.get("basic_info", {})

        st.markdown("---")

        # ── Top Row: Gauge + Key Metrics ──
        col_gauge, col_metrics = st.columns([1, 2])
        with col_gauge:
            st.plotly_chart(quality_gauge(score), width="stretch", config={'displayModeBar': False})
            st.markdown(f'<div style="text-align:center">{quality_label(score)}</div>', unsafe_allow_html=True)

        with col_metrics:
            m1, m2 = st.columns(2)
            m1.metric("📋 Total Rows", f"{info.get('rows', 0):,}")
            m2.metric("📊 Total Columns", info.get("columns", 0))
            m3, m4 = st.columns(2)
            m3.metric("💾 Size in Memory", f"{info.get('size_kb', 0)} KB")
            m4.metric("🔴 Duplicate Rows", data.get("duplicates", {}).get("count", 0))

        st.markdown("---")
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "❌ Missing Values",
            "🔍 Duplicates",
            "⚠️ Inconsistencies",
            "🚨 Anomalies",
            "🤖 AI Suggestions",
            "📋 Executive Summary"
        ])

        # Tab 1 - Missing Values
        with tab1:
            missing = data.get("missing_values", {})
            if missing:
                df_missing = pd.DataFrame([
                    {"Column": col, "Missing Count": v["count"], "Missing %": v["percentage"]}
                    for col, v in missing.items()
                ]).sort_values("Missing %", ascending=False)
                fig = px.bar(df_missing, x="Missing %", y="Column", orientation="h",
                           color="Missing %", color_continuous_scale=["#22C55E", "#EAB308", "#EF4444"],
                           title="Missing Values by Column")
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
                st.plotly_chart(fig, width="stretch")
                st.dataframe(df_missing, width="stretch", hide_index=True)
            else:
                st.success("🎉 No missing values found! Your data is complete.")

        # Tab 2 - Duplicates
        with tab2:
            dups = data.get("duplicates", {})
            col1, col2 = st.columns(2)
            col1.metric("Total Duplicates", dups.get("count", 0))
            col2.metric("Duplicate %", f"{dups.get('percentage', 0)}%")

            total = info.get("rows", 1)
            dup_count = dups.get("count", 0)
            fig = go.Figure(data=[go.Pie(
                labels=["Unique Rows", "Duplicate Rows"],
                values=[total - dup_count, dup_count],
                hole=0.55,
                marker_colors=["#4F46E5", "#EF4444"]
            )])
            fig.update_layout(
                title="Unique vs Duplicate Rows",
                paper_bgcolor="rgba(0,0,0,0)", font_color="white",
                annotations=[dict(text=f'{dup_count}', x=0.5, y=0.5, font_size=24, showarrow=False, font_color="white")]
            )
            st.plotly_chart(fig, width="stretch")

        # Tab 3 - Inconsistencies
        with tab3:
            inconsistencies = data.get("inconsistencies", {})
            if inconsistencies:
                for col, issue in inconsistencies.items():
                    st.warning(f"**{col}**: {issue}")
            else:
                st.success("🎉 No inconsistencies found!")

        # Tab 4 - Anomalies
        with tab4:
            anomalies = data.get("anomalies", {})
            col1, col2 = st.columns(2)
            col1.metric("Total Anomalies", anomalies.get("total_anomalies", 0))
            col2.metric("Anomaly %", f"{anomalies.get('anomaly_percentage', 0)}%")
            if anomalies.get("total_anomalies", 0) > 0:
                st.info("💡 Anomalies are statistical outliers detected using Isolation Forest — values that deviate significantly from the norm.")
            else:
                st.success("🎉 No significant anomalies detected!")

        # Tab 5 - AI Suggestions
        with tab5:
            suggestions = data.get("ai_suggestions", "")
            if suggestions:
                st.markdown(suggestions)
            else:
                st.info(data.get("ai_notice", "Run analysis to get AI suggestions"))

        # Tab 6 - Executive Summary (NEW FEATURE)
        with tab6:
            st.markdown("#### 📋 One-click summary for stakeholders")
            if st.button("✨ Generate Executive Summary", width="stretch"):
                with st.spinner("Writing executive summary..."):
                    try:
                        q = ("Write a short executive summary (under 120 words) of this dataset's "
                             "quality for a non-technical stakeholder. Mention the quality score, "
                             "biggest risk, and one recommended next step.")
                        res = requests.post(f"{API_URL}/query", json={"question": q, "analysis": data})
                        st.session_state["exec_summary"] = res.json().get("answer") or res.json().get("detail", "")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

            if "exec_summary" in st.session_state:
                st.markdown('<div class="glass-card">' + st.session_state["exec_summary"] + '</div>', unsafe_allow_html=True)

        # Download Reports
        st.markdown("---")
        st.markdown("### 📄 Download Reports")
        col1, col2 = st.columns(2)
        try:
            col1.download_button("📕 Download PDF Report", fetch_report(data, "pdf"),
                                 file_name="data-quality-report.pdf", mime="application/pdf", width="stretch")
            col2.download_button("📗 Download Excel Report", fetch_report(data, "excel"),
                                 file_name="data-quality-report.xlsx", width="stretch")
        except requests.RequestException as e:
            st.error(f"Could not create the reports: {e}")

# ─── ASK AI PAGE ───
elif page == "💬 Ask AI":
    st.markdown("## 💬 Ask AI About Your Dataset")

    if "analysis" not in st.session_state:
        st.warning("⚠️ Please analyze a dataset first from the Analyze page!")
    else:
        st.caption("Ask anything in plain English — the AI has full context of your latest analysis.")
        suggested = [
            "Which columns have the most missing data?",
            "Is this dataset ready for machine learning?",
            "What's the biggest risk in this dataset?"
        ]
        cols = st.columns(3)
        clicked_question = None
        for i, q in enumerate(suggested):
            if cols[i].button(q, width="stretch"):
                clicked_question = q

        question = st.text_input("Or type your own question:",
                                placeholder="e.g. Which columns have most missing data?")

        final_question = clicked_question or question

        ask = st.button("🤖 Ask AI", type="primary")
        if (ask or clicked_question) and final_question:
            with st.spinner("AI is thinking..."):
                res = requests.post(f"{API_URL}/query", json={
                    "question": final_question,
                    "analysis": st.session_state["analysis"]
                })
                answer = res.json().get("answer") or res.json().get("detail", "")
                st.markdown("### 💡 AI Answer:")
                st.markdown(f'<div class="glass-card">{answer}</div>', unsafe_allow_html=True)

# ─── HISTORY PAGE ───
elif page == "📜 History":
    st.markdown("## 📜 Analysis History")
    try:
        res = requests.get(f"{API_URL}/history")
        if res.status_code == 200:
            history = res.json()
            if history:
                df_history = pd.DataFrame(history)
                st.dataframe(df_history, width="stretch", hide_index=True)
            else:
                st.info("No analysis history yet — analyze a dataset to get started!")
        else:
            st.warning("History endpoint not available yet.")
    except Exception as e:
        st.error(f"Could not fetch history: {str(e)}")

st.markdown('<div class="footer-note">DataGuard AI Pro — Built for intelligent, trustworthy data pipelines 🛡️</div>', unsafe_allow_html=True)
