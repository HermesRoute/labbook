from __future__ import annotations

import streamlit as st
import requests
from datetime import date

st.title("Completed Certifications")

API_URL = "http://localhost:8000"

def get_completed_certs() -> list[dict]:
    response = requests.get(f"{API_URL}/api/certs")
    certs = response.json()

    return [cert for cert in certs if cert["status"] == "completed"]

def get_hours_for_ref(ref_name: str) -> float:
    response = requests.get(
        f"{API_URL}/api/stats/hours_by_ref",
        params={
            "ref_name": ref_name,
        }
    )
    data = response.json()
    if data:
        return data[0]["hours"]
    else:
        return 0.0

def get_duration_days(cert: dict) -> int | None:
    if cert.get("start_date") and cert.get("completed_date"):
        start = date.fromisoformat(cert["start_date"])
        completed = date.fromisoformat(cert["completed_date"])
        return (completed - start).days + 1
    return None

completed_certs = get_completed_certs()

if completed_certs:
    for cert in completed_certs:
        with st.container(border=True):
            st.subheader(cert["name"])
            st.caption(f"Category: {cert['category']}")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Hours studied", get_hours_for_ref(cert["name"]))
            with col2:
                duration = get_duration_days(cert)
                st.metric("Duration", f"{duration} days" if duration else "N/A")
            with col3:
                st.metric("Completed", cert["completed_date"])
            if cert.get("vendor_url"):
                st.link_button("Vendor page", cert["vendor_url"])
else:
    st.info("No completed certifications yet.")