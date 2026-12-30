from __future__ import annotations

import streamlit as st
import requests
from datetime import date

from auth import get_auth_headers, is_authenticated

st.title("Projects")

API_URL = "http://localhost:8000"

def get_projects() -> list[str]:
    response = requests.get(f"{API_URL}/api/projects")
    projects = response.json()

    return [project for project in projects]

def get_hours_for_ref(ref_name: str) -> float:
    response = requests.get(
        f"{API_URL}/api/stats/hours_by_ref",
        params={
            "ref_name": ref_name,
        },
    )
    data = response.json()
    if data:
        return data[0]["hours"]
    return 0.0

projects = get_projects()

if projects:
    for project in projects:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.subheader(project["name"])
                st.caption(f"Description: {project['description']} - Status: {project['status']}")
                st.metric("Hours logged", get_hours_for_ref(project["name"]))
                if project.get("github_url"):
                    st.link_button("GitHub URL", project["github_url"])
            if is_authenticated():
                with col2:
                    def toggle_status(project_id, current_status):
                        new_status = "paused" if current_status == "active" else "active"
                        requests.patch(
                            f"{API_URL}/api/projects/{project_id}",
                            json={"status": new_status},
                            headers=get_auth_headers(),
                        )

                    st.toggle(
                            "Active",
                            value=project["status"] == "active",
                            key=f"toggle-{project['id']}",
                            on_change=toggle_status,
                            args=(project["id"], project["status"]),
                        )
            if is_authenticated():
                with st.expander("Edit"):
                    new_name = st.text_input("Name", value=project["name"], key=f"name-{project['id']}")
                    new_description = st.text_input("Description", value=project["description"], key=f"description-{project['id']}")
                    new_github_url = st.text_input("GitHub URL", value=project.get("github_url", ""), key=f"github_url-{project['id']}")
                    if st.button("Save changes", key=f"save-{project['id']}"):
                        requests.patch(
                            f"{API_URL}/api/projects/{project['id']}",
                            json={
                                "name": new_name,
                                "description": new_description or None,
                                "github_url": new_github_url,
                            },
                            headers=get_auth_headers(),
                        )
                        st.rerun()
else:
    st.info("No active projects. Add one below.")

if is_authenticated():
    st.divider()
    st.subheader("Add a project")
    
    with st.container():
        name = st.text_input("Project name", placeholder="e.g. labbook")
        description = st.text_input("Description", placeholder="e.g. Study tracker app")
        github_url = st.text_input("GitHub URL (optional)", placeholder="https://")
        start_date = st.date_input("Start date (optional)", value=None)
    
        if st.button("Add project"):
            if not name:
                st.error("Name is required")
            elif not description:
                st.error("Provide a description")
            else:
                response = requests.post(
                    f"{API_URL}/api/projects",
                    json={
                        "name": name,
                        "description": description,
                        "github_url": github_url if github_url else None,
                        "start_date": str(start_date) if start_date else None,
                    },
                    headers=get_auth_headers(),
                )
                if response.status_code == 201:
                    st.success(f"Added {name}")
                    st.rerun()
                else:
                    st.error("Failed to add project")
            