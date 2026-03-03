import streamlit as st
import requests


# Page setup
st.set_page_config(
    page_title="NEF Monitor", initial_sidebar_state="expanded"
)

def nef_monitoring_app():
    """The Streamlit UI for the NEF Monitoring Dashboard."""

    st.title("📡 5G NEF Monitoring Dashboard")

    # --- Constants ---
    AUTH_URL = "https://ckey.open5glab.net/access/realms/nef/protocol/openid-connect/token"
    NEF_URL = "https://nef.open5glab.net/3gpp-monitoring-event/v1/LearningNEFApis/subscriptions"

    # Sidebar for Credentials
    # Session state to store the token
    if "token" not in st.session_state:
        st.session_state.token = None

    with st.sidebar:
        st.header("Authentication")
        client_id = st.text_input("Client ID", value="LearningNEFApis")
        client_secret = st.text_input("Client Secret", type="password")

        if st.button("Login to Keycloak"):
            payload = {
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            }

            try:
                r = requests.post(AUTH_URL, data=payload, timeout=10)
                r.raise_for_status()
                st.session_state.token = r.json().get("access_token")
                st.success("Logged In!")
            except Exception as e:
                st.error(f"Login Failed: {e}")

        # Visual indicator for token status
        if st.session_state.token:
            st.markdown("✅ Logged in")
        else:
            st.markdown("❌ Not logged in")

    # Main Area
    if st.session_state.token:
        st.info("Logged in! Click the button below to see your subscriptions.")
        if st.button("▶️ Fetch Monitoring Subscriptions"):
            headers = {
                "Authorization": f"Bearer {st.session_state.token}",
                "Accept": "application/json",
            }

            try:
                res = requests.get(NEF_URL, headers=headers, timeout=10)
                if res.status_code == 200:
                    data = res.json()
                    if not data:
                        st.warning("No active subscriptions found.")
                    else:
                        st.write("### Active Subscriptions")
                        st.table(data)  # This makes it "fancy" and organized!
                elif res.status_code == 401:
                    st.error(
                        "Authentication failed. Your token might be expired or invalid. Please log in again."
                    )
                    st.session_state.token = None  # Clear invalid token
                    st.rerun()
                else:
                    st.error(f"NEF Error: {res.status_code} - {res.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
    else:
        st.warning("⬅️ Please log in via the sidebar to access NEF data.")


if __name__ == "__main__":
    nef_monitoring_app()