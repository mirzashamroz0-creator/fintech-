import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta

st.set_page_config(
    page_title="FinPilot | Robo-Advisor Demo",
    page_icon="📊",
    layout="wide",
)

# ----------------------------- Styling ---------------------------------------
st.markdown("""
<style>
    .main {background-color: #f7f9fc;}
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e8edf5;
        padding: 14px 16px; border-radius: 12px;
    }
    .hero {
        padding: 22px 26px; border-radius: 16px;
        background: linear-gradient(110deg, #102a43, #176b87);
        color: white; margin-bottom: 18px;
    }
    .hero h1 {color: white; margin: 0;}
    .hero p {color: #d9edf5; margin: 6px 0 0 0;}
    .note {font-size: 0.88rem; color: #64748b;}
</style>
""", unsafe_allow_html=True)

# ----------------------------- Demo model ------------------------------------
# These are illustrative sample allocations, not investment recommendations.
MODEL_PORTFOLIOS = {
    "Cautious": {
        "Cash": 10, "Bonds": 55, "Local equities": 20, "Global equities": 15
    },
    "Balanced": {
        "Cash": 5, "Bonds": 35, "Local equities": 30, "Global equities": 30
    },
    "Growth-oriented": {
        "Cash": 5, "Bonds": 15, "Local equities": 35, "Global equities": 45
    },
}

ASSET_COLORS = {
    "Cash": "#94a3b8",
    "Bonds": "#38a3a5",
    "Local equities": "#f4a261",
    "Global equities": "#4169a1",
}


def make_demo_history(days=365, seed=17):
    """Create reproducible synthetic portfolio history for dashboard demo."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=days, freq="D")
    daily_returns = rng.normal(loc=0.00025, scale=0.007, size=days)
    values = 100_000 * np.cumprod(1 + daily_returns)
    return pd.DataFrame({"Date": dates, "Portfolio value (PKR)": values})


def calculate_risk_profile(horizon, comfort, experience):
    """Simple educational scoring rule; not a validated suitability assessment."""
    score = horizon + comfort + experience
    if score <= 5:
        return "Cautious"
    if score <= 8:
        return "Balanced"
    return "Growth-oriented"


# ----------------------------- Sidebar ---------------------------------------
st.sidebar.title("⚙️ Demo settings")
st.sidebar.caption("Explore an educational robo-advisor prototype.")

st.sidebar.subheader("Risk-profile inputs")
horizon = st.sidebar.select_slider(
    "How long is the hypothetical investment period?",
    options=[1, 2, 3, 4, 5],
    value=3,
    format_func=lambda x: {
        1: "Under 1 year", 2: "1–3 years", 3: "3–5 years",
        4: "5–10 years", 5: "10+ years"
    }[x],
)
comfort = st.sidebar.select_slider(
    "How would you respond to a temporary drop in portfolio value?",
    options=[1, 2, 3, 4, 5],
    value=3,
    format_func=lambda x: {
        1: "Would be very uncomfortable",
        2: "Somewhat uncomfortable",
        3: "Unsure / neutral",
        4: "Comfortable with fluctuations",
        5: "Very comfortable with fluctuations",
    }[x],
)
experience = st.sidebar.select_slider(
    "How familiar are you with investing concepts?",
    options=[1, 2, 3, 4, 5],
    value=2,
    format_func=lambda x: {
        1: "New to the topic", 2: "Basic knowledge",
        3: "Some experience", 4: "Experienced", 5: "Very experienced"
    }[x],
)

profile = calculate_risk_profile(horizon, comfort, experience)
allocation = MODEL_PORTFOLIOS[profile]

st.sidebar.divider()
starting_amount = st.sidebar.number_input(
    "Hypothetical starting amount (PKR)",
    min_value=1_000,
    max_value=100_000_000,
    value=100_000,
    step=10_000,
)
st.sidebar.caption("All figures and market history in this prototype are simulated.")

# ----------------------------- Header ----------------------------------------
st.markdown("""
<div class="hero">
  <h1>📊 FinPilot</h1>
  <p>AI-inspired robo-advisor dashboard · Educational prototype</p>
</div>
""", unsafe_allow_html=True)

st.warning(
    "Educational demo only — not financial advice. The risk profile and sample "
    "allocations are simplified illustrations, not personalized recommendations. "
    "No brokerage, trading, deposits, or withdrawals are supported."
)

# ----------------------------- Top metrics -----------------------------------
history = make_demo_history()
history["Portfolio value (PKR)"] *= starting_amount / 100_000
current_value = float(history["Portfolio value (PKR)"].iloc[-1])
initial_value = float(history["Portfolio value (PKR)"].iloc[0])
total_return = (current_value / initial_value - 1) * 100
daily_change = history["Portfolio value (PKR)"].pct_change().iloc[-1] * 100

m1, m2, m3, m4 = st.columns(4)
m1.metric("Demo portfolio value", f"PKR {current_value:,.0f}")
m2.metric("Simulated 1-year return", f"{total_return:+.2f}%")
m3.metric("Latest daily move", f"{daily_change:+.2f}%")
m4.metric("Illustrative profile", profile)

# ----------------------------- Main dashboard -------------------------------
left, right = st.columns([1.35, 1])

with left:
    st.subheader("Portfolio value over time")
    fig = px.area(
        history,
        x="Date",
        y="Portfolio value (PKR)",
        template="plotly_white",
    )
    fig.update_traces(line_color="#176b87", fillcolor="rgba(23,107,135,0.14)")
    fig.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=15, b=10),
        yaxis_title="Value (PKR)",
        xaxis_title="",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Illustrative asset allocation")
    allocation_df = pd.DataFrame({
        "Asset class": list(allocation.keys()),
        "Allocation (%)": list(allocation.values()),
    })
    fig_alloc = px.pie(
        allocation_df,
        names="Asset class",
        values="Allocation (%)",
        hole=0.58,
        color="Asset class",
        color_discrete_map=ASSET_COLORS,
    )
    fig_alloc.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=15, b=10),
        legend_title_text="",
    )
    st.plotly_chart(fig_alloc, use_container_width=True)

st.subheader("Sample allocation breakdown")
allocation_df["Illustrative amount (PKR)"] = (
    allocation_df["Allocation (%)"] / 100 * starting_amount
)
st.dataframe(
    allocation_df.style.format({
        "Allocation (%)": "{:.0f}%",
        "Illustrative amount (PKR)": "PKR {:,.0f}",
    }),
    use_container_width=True,
    hide_index=True,
)

# ----------------------------- Risk explanation ------------------------------
st.subheader("How the demo profile is calculated")
score = horizon + comfort + experience
c1, c2, c3 = st.columns(3)
c1.metric("Time-horizon score", f"{horizon}/5")
c2.metric("Fluctuation-comfort score", f"{comfort}/5")
c3.metric("Experience score", f"{experience}/5")

st.info(
    f"The prototype adds the three inputs (score: {score}/15) and maps the result "
    f"to the **{profile}** sample profile. This is a basic rule-based example, "
    "not a professional risk assessment."
)

with st.expander("View profile descriptions"):
    st.markdown("""
    - **Cautious:** the sample model emphasizes cash and bonds, with a smaller
      illustrative equity share.
    - **Balanced:** the sample model combines bonds and equities.
    - **Growth-oriented:** the sample model uses a larger illustrative equity share,
      which can involve larger fluctuations.

    These descriptions are for learning purposes. Actual investments can lose value,
    and asset classes do not have guaranteed returns.
    """)

# ----------------------------- Download ---------------------------------------
st.subheader("Export this demo")
csv = allocation_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download sample allocation (CSV)",
    data=csv,
    file_name="finpilot_sample_allocation.csv",
    mime="text/csv",
)

st.caption(
    "FinPilot is a fictional project for a GitHub portfolio. "
    "Market history is synthetic and does not represent actual market performance."
)

