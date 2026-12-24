from __future__ import annotations

import streamlit as st
import requests
from datetime import date

from auth import get_auth_headers

st.title("Log a session")

API_URL = "http://localhost:8000"

def get_certs() -> list[str]:
    response = requests.get(f"{API_URL}/api/certs")
    certs = response.json()
    return [cert["name"] for cert in certs if cert["status"] != "completed"]

def get_projects() -> list[str]:
    response = requests.get(f"{API_URL}/api/projects")
    projects = response.json()
    return [project["name"] for project in projects]

def log_session(session_date: date, hours: float, type: str, ref_name: str, notes: str) -> bool:
    response = requests.post(
        url=f"{API_URL}/api/sessions",
        json={
            "date": str(session_date),
            "hours": hours,
            "type": type,
            "ref_name": ref_name,
            "notes": notes,
        },
        headers=get_auth_headers(),
    )

    if response.status_code == 201:
        return True
    return False

session_type = st.segmented_control("Type:", options=["cert", "project"])

if session_type == "cert":
    options = get_certs()
    label = "Select a cert:"
elif session_type == "project":
    options = get_projects()
    label = "Select a project:"
else:
    options = []
    label = "Select type first"

ref_name = st.selectbox(label, options)
session_date = st.date_input("Date")
hours = st.number_input("Hours", min_value=0.0, step=0.5)
notes = st.text_area("Notes (optional)")

submit_button = st.button(label="Log session")

if submit_button:
    success = log_session(
        session_date=session_date,
        hours=hours,
        type=session_type,
        ref_name=ref_name,
        notes=notes,
    )
    if success:
        st.success("Session logged")
    else:
        st.error("Failed to log session")