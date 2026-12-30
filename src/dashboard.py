import streamlit as st
import torch
import numpy as np
from PIL import Image
from src.model import EmbryoCNNLSTM
from src.dataset import get_transforms
from src.explain import generate_sequence_explanations
from src.auth import update_user_profile
from src.tabs import render_role_tabs

STAGE_INSIGHTS = {
    "Cleavage_Stage": (
        "<strong>Biological Landmark:</strong> Early mitotic cell divisions (2-cell to 8-cell blastomeres) within the zona pellucida. "
        "<strong>Expected XAI Focus:</strong> Grad-CAM highlights blastomere membranes, cleavage furrows, and cytoplasmic symmetry."
    ),
    "Morula_Stage": (
        "<strong>Biological Landmark:</strong> Cellular compaction (16–32 cells) where individual blastomere boundaries blur into a tight cluster. "
        "<strong>Expected XAI Focus:</strong> Grad-CAM concentrates on the dense central compacted cell mass and perivitelline boundary."
    ),
    "Blastocyst_Stage": (
        "<strong>Biological Landmark:</strong> Blastocoel cavity expansion separating the Inner Cell Mass (ICM) from the outer trophectoderm layer. "
        "<strong>Expected XAI Focus:</strong> Grad-CAM localizes on the dense ICM cluster and surrounding trophectoderm epithelium."
    )
}

ROLE_PERMISSIONS = {
    "Embryologist": {"tabs": ["filmstrip", "zoom", "clinical_export"], "badge": "🟢 LAB CLEARANCE: Full Visual & Export Access"},
    "Lead Embryologist": {"tabs": ["filmstrip", "zoom", "clinical_export"], "badge": "🟢 LAB CLEARANCE: Full Visual & Export Access"},
    "IVF Clinician": {"tabs": ["clinician_summary", "filmstrip"], "badge": "🔵 CLINICAL CLEARANCE: Diagnostic Summary View"},
    "AI Researcher": {"tabs": ["filmstrip", "zoom", "research_diagnostics"], "badge": "🟣 RESEARCH CLEARANCE: Full Telemetry & Export Access"},
    "AI Systems Researcher": {"tabs": ["filmstrip", "zoom", "research_diagnostics"], "badge": "🟣 RESEARCH CLEARANCE: Full Telemetry & Export Access"},
    "Student": {"tabs": ["filmstrip", "zoom", "student_learn"], "badge": "🟡 ACADEMIC CLEARANCE: Read-Only Learning Mode"},
    "Bio-Engineering Student": {"tabs": ["filmstrip", "zoom", "student_learn"], "badge": "🟡 ACADEMIC CLEARANCE: Read-Only Learning Mode"},
}

@st.cache_resource
def load_trained_model(checkpoint_path="models/cnn_lstm_embryo.pth"):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(checkpoint_path, map_location=device)
    classes = checkpoint["classes"]
    model = EmbryoCNNLSTM(num_classes=len(classes))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device).eval()
    return model, classes, device

def render_profile_form(user, is_mandatory=False):
    with st.form("profile_form"):
        updated_name = st.text_input("Full Name *", value=user.get("full_name", ""))
        updated_phone = st.text_input("Phone Number *", value=user.get("phone", ""), placeholder="+91 98765 43210")
        updated_email = st.text_input("Email Address *", value=user.get("email", ""), placeholder="user@clinic.org")

        btn_label = "✅ Save & Unlock" if is_mandatory else "💾 Save Changes"
        if st.form_submit_button(btn_label, type="primary", use_container_width=True):
            if not updated_name.strip() or not updated_phone.strip() or not updated_email.strip():
                st.error("⚠️ All three fields are required.")
            elif "@" not in updated_email or "." not in updated_email:
                st.error("⚠️ Invalid email address.")
            else:
                ok, msg = update_user_profile(user["username"], updated_name, updated_email, updated_phone)
                if ok:
                    st.session_state.user_info["full_name"] = updated_name.strip()
                    st.session_state.user_info["email"] = updated_email.strip()
                    st.session_state.user_info["phone"] = updated_phone.strip()
                    st.success(f"✅ {msg}")
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

def render_bottom_left_profile(user, role):
    """Renders the user profile card, edit drawer, and logout at the bottom-left of the sidebar."""
    st.markdown("<div style='margin-top: 120px;'></div>", unsafe_allow_html=True)
    st.divider()
    email_display = user.get("email") or "⚠️ Email required"
    phone_display = user.get("phone") or "⚠️ Phone required"

    st.markdown(f"""
        <div style="background: rgba(15, 23, 42, 0.9); border: 1px solid #30363D; border-radius: 12px; padding: 12px 14px; font-size: 12.5px; margin-bottom: 10px;">
            <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
                <div style="background: linear-gradient(135deg, #0284C7, #EC4899); color:white; width:34px; height:34px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:15px;">
                    {user['full_name'][0].upper()}
                </div>
                <div>
                    <strong style="color:#38BDF8; font-size:14px;">{user['full_name']}</strong><br>
                    <span style="color:#94A3B8; font-size:11px;">{role} &bull; @{user['username']}</span>
                </div>
            </div>
            <div style="color:#CBD5E1; line-height:1.5;">
                📧 {email_display}<br>
                📞 {phone_display}
            </div>
        </div>
    """, unsafe_allow_html=True)

    with st.expander("✏️ Edit Profile"):
        render_profile_form(user, is_mandatory=False)

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_info = None
        st.session_state.page_view = "landing"
        st.rerun()

def show_dashboard():
    user = st.session_state.user_info
    role = user.get("role", "Student")
    perms = ROLE_PERMISSIONS.get(role, ROLE_PERMISSIONS["Student"])
    allowed_tabs = perms["tabs"]

    profile_complete = bool(
        user.get("full_name", "").strip()
        and user.get("email", "").strip()
        and user.get("phone", "").strip()
    )

    st.markdown("## 🧬 Explainable AI: Human Embryo Development Workstation")
    st.caption("Spatiotemporal Deep Learning (`ResNet18 + LSTM`) with Frame-Level `Grad-CAM` Interpretability")
    st.divider()

    with st.sidebar:
        st.info(perms["badge"])
        if profile_complete:
            st.header("📂 Time-Lapse Sequence Input")
            uploaded_files = st.file_uploader(
                "Select 5 chronological IVF frames (t1 → t5)",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=True
            )
        else:
            uploaded_files = None
            st.warning("🔒 **Upload Locked:** Complete your profile first.")

        render_bottom_left_profile(user, role)

    if not profile_complete:
        st.warning("⚠️ **Profile Setup Required:** Please fill in your **Full Name, Phone Number, and Email Address** below before uploading time-lapse embryo frames.")
        render_profile_form(user, is_mandatory=True)
        return

    if not uploaded_files:
        st.info("👈 Upload **5 sequential IVF microscopy frames** (`frame_01.jpg` to `frame_05.jpg`) from the left sidebar to begin analysis.")
        return

    if len(uploaded_files) != 5:
        st.warning(f"⚠️ Exactly **5 sequential frames** are required. You currently uploaded **{len(uploaded_files)}**.")
        return

    uploaded_files = sorted(uploaded_files, key=lambda x: x.name)
    transform = get_transforms()
    tensors, raw_rgb_list = [], []

    for file in uploaded_files:
        img = Image.open(file).convert("RGB")
        raw_rgb_list.append(np.array(img.resize((224, 224)), dtype=np.float32) / 255.0)
        tensors.append(transform(img))

    sequence_tensor = torch.stack(tensors, dim=0).unsqueeze(0)

    try:
        model, classes, device = load_trained_model()
        with st.spinner("Validating microscopy domain & generating Grad-CAM attention maps..."):
            pred_idx, confidence, probs, heatmaps = generate_sequence_explanations(
                model, sequence_tensor, raw_rgb_list, device
            )
    except ValueError as ve:
        st.error(f"⛔ **Input Rejected:** {ve}")
        st.info("💡 **Tip:** Upload 5 sequential frames from an IVF time-lapse folder (e.g., `data/val/Blastocyst_Stage/`).")
        return
    except FileNotFoundError:
        st.error("Model weights not found at `models/cnn_lstm_embryo.pth`. Please run `python src/train.py` first.")
        return

    pred_label = classes[pred_idx]
    clean_label = pred_label.replace("_", " ")

    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Predicted Developmental Stage</div><div class="kpi-value">{clean_label}</div></div>', unsafe_allow_html=True)
    with k2:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Prediction Confidence</div><div class="kpi-value">{confidence*100:.2f}%</div></div>', unsafe_allow_html=True)
    with k3:
        st.markdown(f'<div class="kpi-card"><div class="kpi-label">Temporal Sequence Window</div><div class="kpi-value">5 Frames (t1 → t5)</div></div>', unsafe_allow_html=True)

    insight_text = STAGE_INSIGHTS.get(pred_label, "Spatiotemporal cellular features analyzed across 5 sequential frames.")
    st.markdown(f'<div class="clinical-box">{insight_text}</div>', unsafe_allow_html=True)
    st.write("")

    render_role_tabs(user, role, allowed_tabs, classes, probs, clean_label, pred_label, confidence, sequence_tensor, device, raw_rgb_list, heatmaps)
