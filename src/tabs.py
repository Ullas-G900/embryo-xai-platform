import io
import os
from datetime import datetime
import streamlit as st
import numpy as np
from PIL import Image

def build_comparison_sheet(raw_list, heatmap_list):
    w, h = 224, 224
    padding = 10
    canvas_w = (w * 2) + (padding * 3)
    canvas_h = (h * 5) + (padding * 6)
    sheet = Image.new("RGB", (canvas_w, canvas_h), color=(255, 255, 255))

    for i in range(5):
        y = padding + i * (h + padding)
        raw_pil = Image.fromarray((raw_list[i] * 255).astype(np.uint8))
        hm_pil = Image.fromarray(heatmap_list[i])
        sheet.paste(raw_pil, (padding, y))
        sheet.paste(hm_pil, (padding * 2 + w, y))
    return sheet

def render_role_tabs(user, role, allowed_tabs, classes, probs, clean_label, pred_label, confidence, sequence_tensor, device, raw_rgb_list, heatmaps):
    tab_titles = []
    if "clinician_summary" in allowed_tabs:
        tab_titles.append("🩺 Clinical Decision Summary")
    if "filmstrip" in allowed_tabs:
        tab_titles.append("🎞️ 5-Frame Spatiotemporal Filmstrip")
    if "zoom" in allowed_tabs:
        tab_titles.append("🔍 Single-Frame Zoom Inspector")
    if "clinical_export" in allowed_tabs:
        tab_titles.append("📋 Lab Verification & Export")
    if "research_diagnostics" in allowed_tabs:
        tab_titles.append("🧪 AI Telemetry & Evaluation")
    if "student_learn" in allowed_tabs:
        tab_titles.append("🎓 Architecture Walkthrough")

    tab_titles.append("⬇️ Download Report")

    tabs = st.tabs(tab_titles)
    tab_idx = 0

    if "clinician_summary" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("🩺 Physician Diagnostic Overview")
            st.success(f"**Automated Assessment:** The embryo sequence demonstrates morphological markers consistent with **{clean_label}** (`{confidence*100:.2f}%` confidence).")
            for i, cls_name in enumerate(classes):
                st.write(f"**{cls_name.replace('_', ' ')}**: `{probs[i]*100:.2f}%`")
                st.progress(float(probs[i]))
        tab_idx += 1

    if "filmstrip" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("Frame-by-Frame Cellular Attention Progression")
            cols = st.columns(5)
            for idx, col in enumerate(cols):
                with col:
                    st.image(raw_rgb_list[idx], caption=f"Frame t{idx+1} (Raw)", use_container_width=True)
                    st.image(heatmaps[idx], caption=f"Frame t{idx+1} (Grad-CAM)", use_container_width=True)
        tab_idx += 1

    if "zoom" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("High-Detail Cellular Feature Comparison")
            selected_t = st.select_slider("Select Time Step:", options=[1, 2, 3, 4, 5])
            z1, z2 = st.columns(2)
            with z1:
                st.image(raw_rgb_list[selected_t - 1], caption=f"Frame t{selected_t} — Original IVF Microscopy", use_container_width=True)
            with z2:
                st.image(heatmaps[selected_t - 1], caption=f"Frame t{selected_t} — Grad-CAM Attention Overlay", use_container_width=True)
        tab_idx += 1

    if "clinical_export" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("📋 Embryology Lab Sign-Off & Local Archive")
            notes = st.text_area("Embryologist Morphological Observations:", placeholder="e.g., Symmetric blastomeres observed in t1-t3; Grad-CAM properly localized on ICM.")
            if st.button("💾 Save Verified Record to outputs/heatmaps/"):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                save_dir = os.path.join("outputs", "heatmaps", f"LAB_{user['username']}_{pred_label}_{timestamp}")
                os.makedirs(save_dir, exist_ok=True)
                for idx, hm in enumerate(heatmaps):
                    Image.fromarray(hm).save(os.path.join(save_dir, f"frame_{idx+1:02d}_gradcam.png"))
                with open(os.path.join(save_dir, "embryologist_notes.txt"), "w") as f:
                    f.write(f"Verified by: {user['full_name']} ({role})\nContact: {user.get('email','')} | {user.get('phone','')}\nStage: {clean_label} ({confidence*100:.2f}%)\nNotes: {notes}\n")
                st.success(f"✅ Lab record and 5 Grad-CAM overlays saved to `{save_dir}`")
        tab_idx += 1

    if "research_diagnostics" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("🧪 Neural Network Telemetry & Validation Reports")
            c_left, c_right = st.columns(2)
            with c_left:
                st.code(f"Input Tensor Shape : {tuple(sequence_tensor.shape)}\nCompute Device     : {device}\nCNN Backbone       : ResNet18 (512-d embeddings)\nTemporal Head      : LSTM (256 hidden units)\nLogits / Softmax   : {np.round(probs, 4).tolist()}")
            with c_right:
                if os.path.exists("outputs/reports/confusion_matrix.png"):
                    st.image("outputs/reports/confusion_matrix.png", caption="Validation Confusion Matrix (86.58% Peak Acc)", use_container_width=True)
        tab_idx += 1

    if "student_learn" in allowed_tabs:
        with tabs[tab_idx]:
            st.subheader("🎓 How This Spatiotemporal XAI Model Works")
            st.markdown("""
            1. **Spatial Feature Extraction (`ResNet18`):** Each of the 5 frames (`224x224`) is passed through ResNet18 to extract a 512-dimensional feature vector representing cell boundaries and density.
            2. **Temporal Sequence Modeling (`LSTM`):** The 5 feature vectors are fed sequentially (`t1 → t5`) into an LSTM layer to capture cell division progression over time.
            3. **Visual Explainability (`Grad-CAM`):** Gradients from the predicted stage are backpropagated into ResNet18's final convolutional block (`layer4[-1]`) to highlight which cellular regions drove the decision.
            """)
        tab_idx += 1

    with tabs[tab_idx]:
        st.subheader("📄 Diagnostic Report & Visual Figure Download")
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        file_ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        report_text = (
            f"============================================================\n"
            f"EXPLAINABLE AI: HUMAN EMBRYO DEVELOPMENT DIAGNOSTIC REPORT\n"
            f"============================================================\n"
            f"Generated By     : {user['full_name']} ({role})\n"
            f"Contact Email    : {user.get('email', 'N/A')}\n"
            f"Contact Phone    : {user.get('phone', 'N/A')}\n"
            f"Timestamp        : {timestamp_str}\n"
            f"------------------------------------------------------------\n"
            f"MODEL ARCHITECTURE:\n"
            f"  - Spatial Extractor : ResNet18 (Pretrained CNN)\n"
            f"  - Temporal Analyzer : LSTM (256 Hidden Units, 5 Frames)\n"
            f"  - Explainability    : Spatiotemporal Grad-CAM\n"
            f"------------------------------------------------------------\n"
            f"PREDICTION RESULTS:\n"
            f"  - Predicted Stage   : {clean_label}\n"
            f"  - Confidence Score  : {confidence*100:.2f}%\n"
            f"  - Class Probabilities:\n" +
            "\n".join([f"      * {classes[i].replace('_', ' ')}: {probs[i]*100:.2f}%" for i in range(len(classes))]) +
            f"\n============================================================\n"
        )

        st.text_area("Report Preview", value=report_text, height=240)

        sheet_img = build_comparison_sheet(raw_rgb_list, heatmaps)
        img_buf = io.BytesIO()
        sheet_img.save(img_buf, format="PNG")
        img_bytes = img_buf.getvalue()

        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                label="⬇️ Download Diagnostic Report (.txt)",
                data=report_text,
                file_name=f"EmbryoXAI_{pred_label}_{file_ts}.txt",
                mime="text/plain",
                type="primary",
                use_container_width=True
            )
        with d2:
            st.download_button(
                label="🖼️ Download 5-Frame Grad-CAM Sheet (.png)",
                data=img_bytes,
                file_name=f"EmbryoXAI_GradCAM_{pred_label}_{file_ts}.png",
                mime="image/png",
                use_container_width=True
            )
