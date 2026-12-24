from __future__ import annotations

import streamlit as st

from auth import is_authenticated, get_auth_url, get_token_from_code

st.set_page_config(page_title="Labbook", layout="wide", page_icon=":material/menu_book:")

params = st.query_params
if "code" in params:
    result = get_token_from_code(params["code"])
    if result:
        st.session_state["token"] = result["access_token"]
        st.session_state["user"] = result.get("id_token_claims", {}).get("name", "User")
    st.query_params.clear()
    st.rerun()

dashboard = st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:")
certifications = st.Page("app_pages/certifications.py", title="Active Certifications", icon=":material/school:")
completed_certs = st.Page("app_pages/completed_certs.py", title="Completed Certifications", icon=":material/check_circle:")
projects = st.Page("app_pages/projects.py", title="Projects", icon=":material/code:")
log_session = st.Page("app_pages/log_session.py", title="Log a session", icon=":material/add:")

pages = [dashboard, certifications, completed_certs, projects]
if is_authenticated():
    pages.append(log_session)

pg = st.navigation(pages)

with st.sidebar:
    if is_authenticated():
        st.write(f"Signed in as **{st.session_state.get('user', 'User')}**")
        if st.button("Sign out"):
            del st.session_state["token"]
            del st.session_state["user"]
            st.rerun()
    else:
        auth_url = get_auth_url()
        st.link_button("Sign in with Microsoft", auth_url)

pg.run()