from __future__ import annotations

import streamlit as st
import requests
import plotly.graph_objects as go
from datetime import date, timedelta

st.title("Labbook Dashboard")

API_URL = "http://localhost:8000"
colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

def get_current_streak() -> int:
    response = requests.get(f"{API_URL}/api/sessions/heatmap")
    data = response.json()

    streak = 0
    yesterday = date.today() - timedelta(days=1)

    while True:
        check_date = yesterday - timedelta(days=streak)
        day_str = str(check_date)
        if day_str in data and data[day_str] > 0:
            streak += 1
        else:
            break

    return streak

def get_weekly_hours() -> float:
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    response = requests.get(
        f"{API_URL}/api/stats/trends",
        params={
            "start_date": str(start_of_week),
            "end_date": str(today),
        },
    )
    data = response.json()
    if data:
        return data[0]["hours"]
    else:
        return 0.0

def get_monthly_hours() -> float:
    today = date.today()
    start_of_month = today.replace(day=1)
    response = requests.get(
        f"{API_URL}/api/stats/trends",
        params={
            "start_date": str(start_of_month),
            "end_date": str(today),
        },
    )
    data = response.json()
    if data:
        return sum(week["hours"] for week in data)
    else:
        return 0.0

def get_active_cert_count() -> int:
    response = requests.get(f"{API_URL}/api/certs")
    certs = response.json()
    return len([cert for cert in certs if cert["status"] != "completed"])
    

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Streak", f"{get_current_streak()} days")
with col2:
    st.metric("This week", f"{get_weekly_hours()}h")
with col3:
    st.metric("This month", f"{get_monthly_hours()}h")
with col4:
    st.metric("Active Certs", f"{get_active_cert_count()}")

st.divider()
st.subheader("Activity heatmap")

response = requests.get(f"{API_URL}/api/sessions/heatmap")
heatmap_data = response.json()

if heatmap_data:
    today = date.today()
    this_monday = today - timedelta(days=today.weekday())
    start = this_monday - timedelta(weeks=51)


    z = [[0.0 for _ in range(52)] for _ in range(7)]
    text = [["" for _ in range(52)] for _ in range(7)]

    for week in range(52):
        for day in range(7):
            current = start + timedelta(weeks=week, days=day)
            day_str = str(current)
            hours = heatmap_data.get(day_str, 0.0)
            z[day][week] = hours
            text[day][week] = f"{current}: {hours}h"

    day_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    month_labels = []
    month_positions = []
    for week in range(52):
        current = start + timedelta(weeks=week)
        if current.day <= 7:
            month_labels.append(current.strftime("%b"))
            month_positions.append(week)

    fig = go.Figure(data=go.Heatmap(
    z=z,
    text=text,
    hoverinfo="text",
    colorscale=[
        [0.0, "#161b22"],
        [0.01, "#0e4429"],
        [0.25, "#006d32"],
        [0.5, "#26a641"],
        [1.0, "#39d353"],
    ],
    showscale=False,
    xgap=3,
    ygap=3,
    ))

    fig.update_layout(
        yaxis=dict(
            tickvals=list(range(7)),
            ticktext=day_labels,
            autorange="reversed",
        ),
        xaxis=dict(
            tickvals=month_positions,
            ticktext=month_labels,
            side="top",
        ),
        height=180,
        margin=dict(l=40, r=10, t=10, b=10),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
else:
    st.info("No activity data yet.")

st.divider()
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Hours by certification/project")

    response = requests.get(f"{API_URL}/api/stats/hours_by_ref")
    data = response.json()

    if data:
        names = [item["ref_name"] for item in data]
        hours = [item["hours"] for item in data]

        fig = go.Figure(data=go.Bar(x=hours, y=names, orientation="h", marker_color=colors[:len(names)]))
        fig.update_layout(
            xaxis_title="Hours",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    else:
        st.info("No study sessions logged yet.")
with chart_col2:
    st.subheader("Weekly trends")

    response = requests.get(f"{API_URL}/api/stats/trends")
    data = response.json()

    if data:
        weeks = [item["week"] for item in data]
        hours = [item["hours"] for item in data]

        fig = go.Figure(data=go.Scatter(x=weeks, y=hours, mode="lines+markers", line=dict(color="#257de0"), marker=dict(color="#257de0")))
        fig.update_layout(
            yaxis_title="Hours",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    else:
        st.info("No trends data yet.")