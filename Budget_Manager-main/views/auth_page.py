import streamlit as st

from auth.auth import create_session, login_user, register_user
from components import ui


def render():
    ui.apply_theme("dark")

    st.markdown(
        """<div style="text-align:center;padding:2.5rem 1rem 1.5rem;max-width:640px;margin:0 auto;">
        <div class="series-badge" style="margin-bottom:1rem;">Series A · $10M Raised</div>
        <div class="page-title" style="font-size:clamp(1.75rem,4vw,2.5rem);background:linear-gradient(135deg,#fff,#00d492,#4f8ff7);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;">SmartBudget AI</div>
        <p class="page-sub" style="margin-top:0.65rem;color:var(--muted);">Intelligent finance platform for modern teams</p>
        </div>""",
        unsafe_allow_html=True,
    )

    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown('<div class="glass-gradient" style="padding:1.75rem 1.5rem;width:100%;">', unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["Sign In", "Create Account"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("Email or username", placeholder="you@company.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                if st.form_submit_button("Continue to Dashboard", use_container_width=True):
                    try:
                        user = login_user(username, password)
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        token = create_session(user["id"])
                        st.session_state.session_token = token
                        st.query_params["session"] = token
                        st.session_state.nav_page = "Dashboard"
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
            st.caption("Demo: **admin** / **Admin@123**")

        with tab2:
            with st.form("signup_form"):
                full_name = st.text_input("Full name", placeholder="Alex Chen")
                username = st.text_input("Username", placeholder="alexchen")
                email = st.text_input("Email", placeholder="alex@startup.io")
                password = st.text_input("Password", type="password", placeholder="Min. 8 characters")
                confirm = st.text_input("Confirm password", type="password", placeholder="Re-enter password")
                if st.form_submit_button("Create Account", use_container_width=True):
                    if password != confirm:
                        st.error("Passwords don't match.")
                    else:
                        try:
                            register_user(username, email, password, full_name)
                            st.success("Account created! Sign in to continue.")
                        except Exception as e:
                            st.error(str(e))

        st.markdown("</div>", unsafe_allow_html=True)
