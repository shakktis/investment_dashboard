import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

# ---------------- Core logic ----------------
def simulate_investment(initial, contribution, annual_return, years, freq):
    periods = years if freq == "Yearly" else years * 12
    r = annual_return if freq == "Yearly" else annual_return / 12

    # Safety clamp to avoid capital inversion
    r = max(r, -0.99)

    values = []
    value = initial

    for _ in range(periods + 1):
        values.append(value)
        value = value * (1 + r) + contribution

    return np.array(values)


def summary_stats(values, contribution, years, freq):
    total_contributions = (
        contribution * years
        if freq == "Yearly"
        else contribution * years * 12
    )
    final_value = values[-1]
    gain = final_value - total_contributions
    return total_contributions, final_value, gain


# ---------------- Page setup ----------------
st.set_page_config(page_title="Investment Visualiser", layout="centered")
st.title("📈 Interactive Investment Growth Visualiser")
st.caption("Hover over the chart to inspect values. Compare multiple investments.")

# ---------------- Session state ----------------
if "investments" not in st.session_state:
    st.session_state.investments = [
        {
            "name": "Investment A",
            "initial": 100_000,
            "contribution": 20_000,
            "return": 0.07,
        },
        {
            "name": "Investment B",
            "initial": 100_000,
            "contribution": 20_000,
            "return": 0.12,
        },
    ]

# ---------------- Global assumptions ----------------
st.subheader("Global Assumptions")

years = st.slider("Investment Horizon (Years)", 1, 60, 30)
freq = st.radio("Contribution Frequency", ["Yearly", "Monthly"], horizontal=True)

inflation = st.number_input("Inflation Rate (%)", value=2.0, step=0.1) / 100
use_real = st.checkbox("Adjust returns for inflation (real returns)")

chart_type = st.radio("Chart Type", ["Line", "Bar"], horizontal=True)

# ---------------- Add investment ----------------
if st.button("➕ Add Investment"):
    idx = len(st.session_state.investments)
    st.session_state.investments.append(
        {
            "name": f"Investment {chr(65 + idx)}",
            "initial": 50_000,
            "contribution": 10_000 if freq == "Yearly" else 1_000,
            "return": 0.08,
        }
    )

# ---------------- Investment inputs ----------------
st.subheader("Investments")

for i, inv in enumerate(st.session_state.investments):
    with st.expander(inv["name"], expanded=True):
        col1, col2, col3 = st.columns(3)

        inv["initial"] = col1.number_input(
            "Initial Amount",
            value=inv["initial"],
            key=f"init_{i}",
        )

        inv["contribution"] = col2.number_input(
            f"{freq} Contribution",
            value=inv["contribution"],
            key=f"contrib_{i}",
        )

        inv["return"] = col3.number_input(
            "Annual Return % (can be negative)",
            value=inv["return"] * 100,
            step=0.5,
            key=f"return_{i}",
        ) / 100

        if st.button("❌ Remove", key=f"remove_{i}"):
            st.session_state.investments.pop(i)
            st.experimental_rerun()

# ---------------- Build dataframe for plotting ----------------
plot_rows = []
summary_rows = []

for inv in st.session_state.investments:
    r = inv["return"] - inflation if use_real else inv["return"]

    values = simulate_investment(
        inv["initial"], inv["contribution"], r, years, freq
    )

    for t, v in enumerate(values):
        plot_rows.append(
            {
                "Period": t,
                "Value": v,
                "Investment": inv["name"],
            }
        )

    tc, fv, gain = summary_stats(values, inv["contribution"], years, freq)
    summary_rows.append([inv["name"], tc, fv, gain])

df_plot = pd.DataFrame(plot_rows)

# ---------------- Interactive chart ----------------
st.subheader("Growth Comparison")

if chart_type == "Line":
    fig = px.line(
        df_plot,
        x="Period",
        y="Value",
        color="Investment",
        markers=True,
        labels={"Value": "Portfolio Value"},
    )
else:
    fig = px.bar(
        df_plot,
        x="Period",
        y="Value",
        color="Investment",
        barmode="group",
        labels={"Value": "Portfolio Value"},
    )

fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

# ---------------- Summary table ----------------
st.subheader("Summary")

summary_df = pd.DataFrame(
    summary_rows,
    columns=["Investment", "Total Contributions", "Final Value", "Total Gain"],
)

st.dataframe(
    summary_df.style.format(
        {
            "Total Contributions": "${:,.0f}",
            "Final Value": "${:,.0f}",
            "Total Gain": "${:,.0f}",
        }
    )
)

st.caption("Illustrative only. Returns are hypothetical and may be negative.")


