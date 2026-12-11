import random
import streamlit as st
from src.auth import register_user, authenticate_user, is_valid_phone

def show_auth_page():
    if st.button("← Back to Home Website"):
        st.session_state.page_view = "landing"
        st.session_state.reg_otp = None
        st.session_state.pending_reg = None
        st.rerun()

    _, col_center, _ = st.columns([1, 1.35, 1])
    with col_center:
        st.markdown("<h2 style='text-align:center; color:#FFFFFF;'>🧬 EmbryoXAI Access Portal</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; color:#CBD5E1;'>Sign in or register with phone OTP verification to launch the workstation</p>", unsafe_allow_html=True)
        st.write("")

        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register with Phone Verification"])

        with tab_login:
            with st.form("login_form"):
                st.subheader("Sign In to Workstation")
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In →", type="primary", use_container_width=True):
                    user = authenticate_user(username, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_info = user
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password.")

        with tab_register:
            if st.session_state.reg_otp is None:
                with st.form("register_step1"):
                    st.subheader("Step 1: Account & Phone Details")
                    full_name = st.text_input("Full Name *", placeholder="e.g., Dr. Sarah Jenkins")
                    new_username = st.text_input("Choose Username *", placeholder="e.g., sarah_ivf")
                    role = st.selectbox("Select Role *", ["Embryologist", "IVF Clinician", "AI Researcher", "Student"])
                    email = st.text_input("Email Address *", placeholder="e.g., sarah@clinic.org")
                    phone = st.text_input("Phone Number *", placeholder="e.g., +91 98765 43210")
                    new_password = st.text_input("Password (min 6 chars) *", type="password")
                    confirm_password = st.text_input("Confirm Password *", type="password")

                    if st.form_submit_button("📲 Send Verification OTP →", type="primary", use_container_width=True):
                        if not full_name.strip() or not new_username.strip() or not email.strip() or not phone.strip():
                            st.error("⚠️ Please fill in all required fields.")
                        elif "@" not in email or "." not in email:
                            st.error("⚠️ Please enter a valid email address.")
                        elif not is_valid_phone(phone):
                            st.error("⚠️ Please enter a valid 10-digit phone number.")
                        elif len(new_password) < 6:
                            st.error("⚠️ Password must be at least 6 characters long.")
                        elif new_password != confirm_password:
                            st.error("❌ Passwords do not match.")
                        else:
                            otp_code = str(random.randint(100000, 999999))
                            st.session_state.reg_otp = otp_code
                            st.session_state.pending_reg = {
                                "full_name": full_name,
                                "username": new_username,
                                "role": role,
                                "email": email,
                                "phone": phone,
                                "password": new_password
                            }
                            st.rerun()
            else:
                pending = st.session_state.pending_reg
                st.info(f"📱 **SMS Verification Code Sent** to `{pending['phone']}`\n\n*(Demo / Local Mode OTP: **`{st.session_state.reg_otp}`**)*")

                with st.form("register_step2"):
                    st.subheader("Step 2: Verify Phone OTP")
                    entered_otp = st.text_input("Enter 6-Digit OTP", max_chars=6, placeholder="123456")
                    c1, c2 = st.columns(2)
                    with c1:
                        verify_btn = st.form_submit_button("✅ Verify & Create Account", type="primary", use_container_width=True)
                    with c2:
                        cancel_btn = st.form_submit_button("↩️ Edit Number", use_container_width=True)

                    if cancel_btn:
                        st.session_state.reg_otp = None
                        st.session_state.pending_reg = None
                        st.rerun()

                    if verify_btn:
                        if entered_otp.strip() == st.session_state.reg_otp:
                            success, msg = register_user(
                                pending["full_name"],
                                pending["username"],
                                pending["role"],
                                pending["password"],
                                pending["email"],
                                pending["phone"]
                            )
                            if success:
                                st.session_state.reg_otp = None
                                st.session_state.pending_reg = None
                                st.success(f"✅ {msg}")
                            else:
                                st.error(f"❌ {msg}")
                        else:
                            st.error("❌ Incorrect OTP. Please check the code and try again.")
