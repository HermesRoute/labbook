from __future__ import annotations

import streamlit as st
import requests
from datetime import date

from auth import get_auth_headers, is_authenticated

st.title("Active Certifications")

API_URL = "http://localhost:8000"

def get_active_certs() -> list[str]:
    response = requests.get(f"{API_URL}/api/certs")
    certs = response.json()

    return [cert for cert in certs if cert["status"] != "completed"]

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
    return 0.0

active_certs = get_active_certs()

if active_certs:
    for cert in active_certs:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(cert["name"])
                st.caption(f"Category: {cert['category']} - Status: {cert['status']}")
                st.metric("Hours logged", get_hours_for_ref(cert["name"]))
                if cert.get("vendor_url"):
                    st.link_button("Vendor page", cert["vendor_url"])
            with col2:
                if cert["status"] != "completed":
                    if is_authenticated():
                        with st.popover("Mark complete"):
                            completed_date = st.date_input(
                                "Completion date",
                                value=date.today(),
                                key=f"completed-date-{cert['id']}",
                            ) 
                            if st.button("Confirm", key=f"confirm-complete-{cert['id']}"):
                                requests.patch(
                                    f"{API_URL}/api/certs/{cert['id']}",
                                    json={
                                        "status": "completed",
                                        "completed_date": str(completed_date),
                                    },
                                    headers=get_auth_headers(),
                                )
                                st.rerun()
            if is_authenticated():                    
                with st.expander("Edit"):
                    new_name = st.text_input("Name", value=cert["name"], key=f"name-{cert['id']}")
                    new_vendor_url = st.text_input("Vendor URL", value=cert.get("vendor_url", ""), key=f"url-{cert['id']}")
                    current_start = date.fromisoformat(cert["start_date"]) if cert.get("start_date") else None
                    new_start_date = st.date_input("Start date", value=current_start, key=f"start_date-{cert['id']}")
                    new_status = st.segmented_control(
                        "Status", 
                        options=["planned", "active", "paused"], 
                        default=cert["status"],
                        key=f"status-{cert['id']}"
                    )
                    if st.button("Save changes", key=f"save-{cert['id']}"):
                        requests.patch(
                            f"{API_URL}/api/certs/{cert['id']}",
                            json={
                                "name": new_name,
                                "vendor_url": new_vendor_url or None,
                                "start_date": str(new_start_date) if new_start_date else None,
                                "status": new_status if new_status is not None else cert["status"],
                            },
                            headers=get_auth_headers()
                        )
                        st.rerun()
else:
    st.info("No active certifications. Add one below.")

if is_authenticated():
    st.divider()
    st.subheader("Add a certification")
    
    with st.container():
        name = st.text_input("Cert name", placeholder="e.g. RHCSA")
        category = st.segmented_control("Category", options=["ruckus", "non-ruckus"])
        vendor_url = st.text_input("Vendor URL (optional)", placeholder="https://")
        start_date = st.date_input("Start date (optional)", value=None)
    
        if st.button("Add cert"):
            if not name:
                st.error("Name is required")
            elif not category:
                st.error("Pick a category")
            else:
                response = requests.post(
                    f"{API_URL}/api/certs",
                    json={
                        "name": name,
                        "category": category,
                        "vendor_url": vendor_url if vendor_url else None,
                        "start_date": str(start_date) if start_date else None,
                    },
                    headers=get_auth_headers(),
                )
                if response.status_code == 201:
                    st.success(f"Added {name}")
                    st.rerun()
                else:
                    st.error("Failed to add cert")