from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Labbook", layout="wide", page_icon=":material/menu_book:")

dashboard = st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:")
certifications = st.Page("app_pages/certifications.py", title="Active Certifications", icon=":material/school:")
completed_certs = st.Page("app_pages/completed_certs.py", title="Completed Certifications", icon=":material/check_circle:")
projects = st.Page("app_pages/projects.py", title="Projects", icon=":material/code:")
log_session = st.Page("app_pages/log_session.py", title="Log a session", icon=":material/add:")

pg = st.navigation(
    [
        dashboard,
        certifications,
        completed_certs,
        projects,
        log_session,
    ]
)

pg.run()