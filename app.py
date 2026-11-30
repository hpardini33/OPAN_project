import pandas as pd
import streamlit as st

st.set_page_config(page_title="Team 7 - Last-Mile Overtime Dashboard", layout="wide")
st.title("Where our extra delivery cost comes from: overtime at D03 and D05, and failed first attempts")
st.caption("Team 7 (Hollie Pardini, Nicolas Nadal) · OPAN 3257 Track D · "
           "Data: OPAN 3257 Track D synthetic last-mile delivery dataset (Mar 2026), course-provided on Canvas, Georgetown University. "
           "Every number below comes from a query in our Colab notebook.")


@st.cache_data
def load():
    return pd.read_csv("data/metrics.csv")


m = load()
kpis = m[m["metric"] == "kpi"]
ranking = m[m["metric"] == "ranking"][["label", "value"]]
ranking["label"] = ranking["label"].str.split().str[:2].str.join(" ")
trend = m[m["metric"] == "trend"][["label", "value"]]

# Headline KPIs: one card per kpi row in metrics.csv
cols = st.columns(len(kpis))
for col, (_, row) in zip(cols, kpis.iterrows()):
    label, value = row["label"], row["value"]
    if "$" in label:
        col.metric(label.replace(" ($)", ""), f"${value:,.0f}")
    elif "%" in label:
        col.metric(label.replace(" (%)", ""), f"{value:.1f}%")
    else:
        col.metric(label, f"{value:,.2f}")

left, right = st.columns(2)
with left:
    st.subheader("March overtime cost by depot ($)")
    st.bar_chart(ranking.rename(columns={"label": "depot", "value": "overtime cost ($)"}),
                 x="depot", y="overtime cost ($)")
with right:
    st.subheader("Daily first-attempt failure rate, March 2026 (%)")
    st.line_chart(trend.rename(columns={"label": "date", "value": "failure rate (%)"}),
                  x="date", y="failure rate (%)")
    st.caption("Spikes on Mar 12, 20 and 21 are weather days: weather failures jump from 0-4 a day to 30-34.")

st.header("Recommendations")
st.markdown(
    """
1. **Re-plan D03 and D05 routes to at most 13 planned stops.** These two depots run 33% of routes but
   cost 49% of March overtime, finishing 75–81 minutes past plan versus 38–45 elsewhere. Overtime jumps
   once a route passes 13 stops. *Success: D03 + D05 overtime falls toward the other depots' level within
   4 weeks. Owner: D03/D05 depot managers with the route-planning lead.*
2. **Treat overtime as a route-planning KPI, not a driver problem.** 15 of 16 D03/D05 drivers cost more
   overtime than the average driver at the other depots, so coaching individuals will not fix it.
   *Success: weekly overtime cost per depot tracked here; share of routes finishing past plan falls.
   Owner: COO / operations analyst, weekly.*
3. **Cut failed first attempts for residential and same-day customers.** Redeliveries cost an estimated
   $36,841 in March, about twice the overtime bill, and residential customers carry 69.6% of it.
   Residential same-day fails 38.2% of first attempts against 17.5% company-wide.
   *Success: residential first-attempt failure rate falls toward the 17.5% company rate.*
4. **Write a weather-day playbook.** The failure rate holds at 13-22% on 27 of 30 days but jumps to
   28-31% on the three weather days (Mar 12, 20, 21). *Success: failure rate on weather days stays
   under 20%.*
"""
)
