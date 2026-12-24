from __future__ import annotations

import os
import msal
import streamlit as st

TENANT_ID = os.environ["AZURE_TENANT_ID"]
CLIENT_ID = os.environ["AZURE_CLIENT_ID"]
CLIENT_SECRET = os.environ["AZURE_CLIENT_SECRET"]

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPE = [f"api://{CLIENT_ID}/write"]
REDIRECT_URI = os.environ.get("REDIRECT_URI", "http://localhost:8501")

def get_msal_app() -> msal.ConfidentialClientApplication:
    """Create the MSAL app that talks to Entra ID"""
    return msal.ConfidentialClientApplication(
        client_id=CLIENT_ID,
        client_credential=CLIENT_SECRET,
        authority=AUTHORITY,
    )

def get_auth_url() -> str:
    """Generate the Microsoft login URL"""
    app = get_msal_app()
    return app.get_authorization_request_url(
        scopes=SCOPE,
        redirect_uri=REDIRECT_URI,
    )

def get_token_from_code(code: str) -> dict | None:
    """Exchange the authorization code for an access token"""
    app = get_msal_app()
    result = app.acquire_token_by_authorization_code(
        code=code,
        scopes=SCOPE,
        redirect_uri=REDIRECT_URI,
    )
    if "access_token" in result:
        return result
    return None

def is_authenticated() -> bool:
    """Check if the user has a valid token in session state"""
    return st.session_state.get("token") is not None

def get_auth_headers() -> dict:
    """Return authentication headers if logged in."""
    token = st.session_state.get("token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}