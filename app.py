import os
import glob
import base64
import streamlit as st
from src.auth import init_db
from src.auth_ui import show_auth_page
from src.dashboard import show_dashboard
from src.landing import show_landing_page
import os
import sys
import glob
import base64
import streamlit as st

# Ensure root directory is in Python path for Streamlit Cloud
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.auth import init_db
from src.auth_ui import show_auth_page
from src.dashboard import show_dashboard
from src.landing import show_landing_page

st.set_page_config(
    page_title="EmbryoXAI | Explainable IVF Development Platform",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def get_base64_file(file_path: str) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def apply_background_imaging():
    video_html = ""
    bg_css = "background: linear-gradient(135deg, #1E1B4B 0%, #311042 100%);"

    # 1. Check for Video Background first (assets/bg.mp4)
    if os.path.exists("assets/bg.mp4"):
        b64_vid = get_base64_file("assets/bg.mp4")
        bg_css = "background: transparent !important;"
        video_html = f"""
            <video autoplay loop muted playsinline id="bg-video" style="
                position: fixed;
                right: 0;
                bottom: 0;
                min-width: 100%;
                min-height: 100%;
                width: auto;
                height: auto;
                z-index: -2;
                object-fit: cover;
            ">
                <source src="data:video/mp4;base64,{b64_vid}" type="video/mp4">
            </video>
            <div style="
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(rgba(15, 10, 35, 0.65), rgba(25, 12, 54, 0.78));
                z-index: -1;
                pointer-events: none;
            "></div>
        """
    else:
        # 2. Fallback to Static Background Image (assets/bg.png or Blastocyst frame)
        bg_path = None
        if os.path.exists("assets/bg.jpg"):
            bg_path = "assets/bg.jpg"
        elif os.path.exists("assets/bg.png"):
            bg_path = "assets/bg.png"
        else:
            sample_imgs = glob.glob("data/val/Blastocyst_Stage/*/*.jpg")
            if sample_imgs:
                bg_path = sample_imgs[0]

        if bg_path and os.path.exists(bg_path):
            b64_img = get_base64_file(bg_path)
            ext = "png" if bg_path.lower().endswith(".png") else "jpeg"
            bg_css = f"""
                background-image: linear-gradient(rgba(15, 10, 35, 0.62), rgba(25, 12, 54, 0.72)),
                                  url("data:image/{ext};base64,{b64_img}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            """

    st.markdown(f"""
        {video_html}
        <style>
        .stApp {{ {bg_css} color: #F8FAFC; }}
        header[data-testid="stHeader"] {{ background: transparent !important; height: 0px !important; }}
        .block-container {{ padding-top: 1.2rem !important; padding-left: 2.5rem !important; padding-right: 2.5rem !important; padding-bottom: 0rem !important; max-width: 100% !important; }}
        .hero-container {{ background: rgba(59, 7, 100, 0.65); backdrop-filter: blur(12px); border: 1px solid rgba(236, 72, 153, 0.35); border-radius: 20px; padding: 48px 44px; color: #FFFFFF; margin-bottom: 36px; box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35); }}
        .pill-badge {{ display: inline-block; background: rgba(255, 255, 255, 0.14); border: 1px solid rgba(255, 255, 255, 0.25); border-radius: 999px; padding: 6px 16px; font-size: 13px; font-weight: 600; color: #F5D0FE; margin-bottom: 18px; }}
        .hero-title {{ font-size: 44px; font-weight: 800; line-height: 1.15; margin-bottom: 16px; color: #FFFFFF; }}
        .hero-highlight {{ color: #F472B6; }}
        .hero-sub {{ font-size: 16px; line-height: 1.6; color: #E9D5FF; margin-bottom: 24px; }}
        .floating-stat {{ background: rgba(255, 255, 255, 0.95); color: #1E1B4B; border-radius: 14px; padding: 16px 20px; box-shadow: 0 12px 28px rgba(0, 0, 0, 0.3); text-align: center; }}
        .section-tag {{ color: #F472B6; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1.2px; margin-bottom: 6px; }}
        .section-heading {{ font-size: 34px; font-weight: 800; color: #FFFFFF; line-height: 1.2; margin-bottom: 12px; }}
        .stat-card {{ background: rgba(30, 27, 75, 0.68); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.15); border-radius: 16px; padding: 24px 20px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25); height: 100%; color: #F8FAFC; }}
        .stat-num {{ font-size: 32px; font-weight: 800; color: #38BDF8; margin: 8px 0 4px 0; }}
        .stat-desc {{ font-size: 14px; color: #CBD5E1; }}
        .tool-card {{ background: rgba(30, 27, 75, 0.72); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.15); border-radius: 16px; padding: 24px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25); margin-bottom: 12px; min-height: 215px; }}
        .tool-icon {{ background: linear-gradient(135deg, #9333EA, #EC4899); color: white; width: 42px; height: 42px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 14px; }}
        .tool-title {{ font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px; }}
        .tool-body {{ font-size: 14px; color: #CBD5E1; line-height: 1.5; }}
        div[data-testid="stForm"] {{ background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(14px); border: 1px solid rgba(236, 72, 153, 0.45); border-radius: 16px; padding: 24px; box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4); }}
        .footer-box {{ background: rgba(24, 10, 52, 0.88); backdrop-filter: blur(10px); border-top: 1px solid rgba(255, 255, 255, 0.15); color: #E9D5FF; border-radius: 20px 20px 0 0; padding: 40px 44px; margin-top: 48px; }}
        .kpi-card {{ background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(10px); border: 1px solid rgba(56, 189, 248, 0.35); border-radius: 12px; padding: 18px; text-align: center; }}
        .kpi-label {{ color: #9CA3AF; font-size: 13px; text-transform: uppercase; margin-bottom: 6px; }}
        .kpi-value {{ color: #38BDF8; font-size: 24px; font-weight: 700; }}
        .clinical-box {{ background-color: rgba(15, 23, 42, 0.88); border-left: 4px solid #38BDF8; padding: 16px; border-radius: 6px; margin-top: 10px; color: #F8FAFC; }}
        </style>
    """, unsafe_allow_html=True)

apply_background_imaging()
init_db()

for key, default in [("logged_in", False), ("user_info", None), ("page_view", "landing"), ("reg_otp", None), ("pending_reg", None)]:
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state.logged_in:
    show_dashboard()
elif st.session_state.page_view == "auth":
    show_auth_page()
else:
    show_landing_page()
