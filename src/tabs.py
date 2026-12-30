import streamlit as st
import pandas as pd
import json
import torch
from datetime import datetime
from PIL import Image
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from src.explain import SequenceGradCAMWrapper

EXPANSION_OPTIONS = {
    "1 - Early blastocyst (cavity < 50% volume)": "1",
    "2 - Blastocyst (cavity >= 50% volume)": "2",
    "3 - Full blastocyst (cavity completely fills embryo)": "3",
    "4 - Expanded blastocyst (cavity > embryo volume, thinning zona)": "4",
    "5 - Hatching blastocyst (trophectoderm herniating through zona)": "5",
    "6 - Hatched blastocyst (completely escaped from zona pellucida)": "6",
}

ICM_OPTIONS = {
    "A - Tightly packed, many cohesive cells": "A",
    "B - Loosely grouped, several cells": "B",
    "C - Very few or disorganized cells": "C",
}

TE_OPTIONS = {
    "A - Many cells forming a cohesive epithelium": "A",
    "B - Few cells forming a loose epithelium": "B",
    "C - Very few large cells": "C",
}

def evaluate_gardner_tier(exp_code: str, icm_code: str, te_code: str) -> tuple[str, str]:
    """Classifies composite Gardner grade into standard clinical quality tiers."""
    score = f"{exp_code}{icm_code}{te_code}"
    if int(exp_code) >= 3 and icm_code == "A" and te_code == "A":
        return score, "🟢 Top-Quality Blastocyst (High Implantation Potential)"
    elif int(exp_code) >= 3 and icm_code in ("A", "B") and te_code in ("A", "B"):
        return score, "🔵 Good-Quality Blastocyst (Suitable for Transfer / Cryopreservation)"
    elif int(exp_code) < 3:
        return score, "🟡 Early-Stage Blastocyst (Continue Culture & Re-evaluate)"
    else:
        return score, "🟠 Fair / Suboptimal Morphology (Clinical Review Recommended)"

def render_gardner_calculator():
    """Renders the interactive Gardner Grading Calculator when Blastocyst_Stage is detected."""
    st.markdown("### 🔬 Gardner Blastocyst Morphological Grading Calculator")
    st.caption(
        "Use the Grad-CAM attention heatmaps (which localize the Inner Cell Mass and outer Trophectoderm) "
        "to assign standardized clinical Gardner scores."
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        exp_choice = st.selectbox(
            "1. Expansion & Hatching (1–6)",
            list(EXPANSION_OPTIONS.keys()),
            index=3
        )
    with c2:
        icm_choice = st.selectbox(
            "2. Inner Cell Mass (ICM)",
            list(ICM_OPTIONS.keys()),
            index=0
        )
    with c3:
        te_choice = st.selectbox(
            "3. Trophectoderm (TE)",
            list(TE_OPTIONS.keys()),
            index=0
        )

    exp_code = EXPANSION_OPTIONS[exp_choice]
    icm_code = ICM_OPTIONS[icm_choice]
    te_code = TE_OPTIONS[te_choice]
    gardner_score, quality_tier = evaluate_gardner_tier(exp_code, icm_code, te_code)

    st.markdown(f"""
        <div class="clinical-box" style="margin-top: 8px;">
            <strong>Composite Gardner Grade:</strong> <span style="font-size: 1.2rem; color: #38BDF8; font-weight: 800;">{gardner_score}</span>
            &nbsp;&bull;&nbsp; {quality_tier}
        </div>
    """, unsafe_allow_html=True)

    with st.expander("📋 Clinical Gardner Grading Checklist"):
        st.checkbox("Verified blastocoel cavity expansion relative to zona pellucida thickness", value=True)
        st.checkbox("Confirmed Inner Cell Mass (ICM) compaction on Grad-CAM peak activation", value=True)
        st.checkbox("Checked Trophectoderm (TE) peripheral cell continuity & absence of fragmentation", value=False)

    return {
        "gardner_composite_grade": gardner_score,
        "expansion_grade": exp_choice,
        "icm_grade": icm_choice,
        "trophectoderm_grade": te_choice,
        "clinical_quality_tier": quality_tier
    }

def render_role_tabs(user, role, allowed_tabs, classes, probs, clean_label, pred_label, confidence, sequence_tensor, device, raw_rgb_list, heatmaps):
    tab_titles = []
    if "clinician_summary" in allowed_tabs:
        tab_titles.append("🩺 Clinical Diagnostic Summary")
    if "filmstrip" in allowed_tabs:
        tab_titles.append("🎞️ Time-Lapse Grad-CAM Filmstrip")
    if "zoom" in allowed_tabs:
        tab_titles.append("🔍 High-Res Frame Inspection")
    if "research_diagnostics" in allowed_tabs:
        tab_titles.append("📊 Neural Probability & Model Telemetry")
    if "clinical_export" in allowed_tabs:
        tab_titles.append("📋 Gardner Grading & Lab Export")
    if "student_learn" in allowed_tabs:
        tab_titles.append("🎓 XAI Study Guide")

    tabs = st.tabs(tab_titles)
    idx = 0

    if "clinician_summary" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            st.subheader("Clinical Embryo Assessment Overview")
            st.write(f"**Patient Sequence Classification:** `{clean_label}` (**{confidence*100:.2f}%** certainty)")
            st.write("The deep learning model analyzed cellular progression across 5 chronological frames (`t1` to `t5`).")
            st.image(heatmaps[-1], caption=f"Latest Frame (t5) Grad-CAM Attention Overlay — {clean_label}", width=340)

    if "filmstrip" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            st.subheader("Chronological Grad-CAM Attention Progression (t1 → t5)")
            cols = st.columns(5)
            for i in range(5):
                with cols[i]:
                    st.markdown(f"**Frame t{i+1}**")
                    st.image(raw_rgb_list[i], caption="Original Frame", use_container_width=True)
                    st.image(heatmaps[i], caption="Grad-CAM Focus", use_container_width=True)

    if "zoom" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            st.subheader("Single-Frame Morphological Focus Comparison")
            selected_t = st.slider("Select Time-Step Frame to Inspect", min_value=1, max_value=5, value=3) - 1
            z1, z2 = st.columns(2)
            with z1:
                st.image(raw_rgb_list[selected_t], caption=f"Frame t{selected_t+1} — Raw Microscopy", use_container_width=True)
            with z2:
                st.image(heatmaps[selected_t], caption=f"Frame t{selected_t+1} — Grad-CAM Overlay", use_container_width=True)

    if "research_diagnostics" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            st.subheader("Softmax Class Probability Distribution")
            prob_df = pd.DataFrame({
                "Developmental Stage": [c.replace("_", " ") for c in classes],
                "Probability (%)": [round(float(p) * 100, 2) for p in probs]
            })
            st.bar_chart(prob_df.set_index("Developmental Stage"))
            st.dataframe(prob_df, use_container_width=True, hide_index=True)

            st.subheader("Tensor & Architecture Metadata")
            st.json({
                "input_tensor_shape": list(sequence_tensor.shape),
                "backbone": "ResNet18 (ImageNet Pretrained)",
                "temporal_module": "LSTM (hidden_size=256, layers=1)",
                "xai_method": "Spatiotemporal Grad-CAM (Layer4[-1])",
                "compute_device": str(device)
            })

    if "clinical_export" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            gardner_data = None
            if pred_label == "Blastocyst_Stage":
                gardner_data = render_gardner_calculator()
                st.divider()
            else:
                st.info(
                    f"ℹ️ **Gardner Grading Locked:** Standardized Gardner grading (`Expansion / ICM / Trophectoderm`) "
                    f"applies strictly to **Blastocyst Stage** embryos. Current sequence is classified as **{clean_label}**."
                )

            st.subheader("Generate Clinical Embryology Lab Report")
            notes = st.text_area("Embryologist Morphological Observations:", placeholder="Enter notes on blastomere symmetry, fragmentation, or ICM/TE quality...")
            report_data = {
                "timestamp": datetime.now().isoformat(),
                "analyst_name": user["full_name"],
                "analyst_role": role,
                "analyst_email": user.get("email", ""),
                "predicted_stage": clean_label,
                "confidence_percent": round(confidence * 100, 2),
                "class_probabilities": {classes[i]: round(float(probs[i]) * 100, 2) for i in range(len(classes))},
                "gardner_blastocyst_grading": gardner_data if gardner_data else "Not applicable (Pre-blastocyst stage)",
                "clinical_notes": notes
            }
            st.download_button(
                label="⬇️ Download Signed Lab Report (JSON)",
                data=json.dumps(report_data, indent=2),
                file_name=f"embryo_report_{pred_label}_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json"
            )

    if "student_learn" in allowed_tabs:
        with tabs[idx]:
            idx += 1
            st.subheader("Understanding How the AI Sees Embryo Development")
            st.markdown("""
            1. **Spatial Feature Extraction (`ResNet18`):** Each frame is passed through a Convolutional Neural Network to detect cell membranes, zona pellucida boundaries, and blastocoel cavities.
            2. **Temporal Sequence Modeling (`LSTM`):** The LSTM reads the extracted features from `t1` to `t5` in order to measure growth velocity and cell division progression.
            3. **Explainable AI (`Grad-CAM`):** Red/yellow heatmap regions show the exact pixels that contributed most to the model's decision, ensuring clinical transparency.
            """)
