import streamlit as st

def go_to_auth():
    st.session_state.page_view = "auth"
    st.rerun()

def show_landing_page():
    nav1, nav2, nav3, nav4 = st.columns([2.2, 3.5, 1.2, 1.3])
    with nav1:
        st.markdown("### 🧬 **EmbryoXAI** <span style='font-size:12px; color:#94A3B8;'>by Clinical AI Lab</span>", unsafe_allow_html=True)
    with nav2:
        st.markdown("<div style='padding-top:10px; color:#CBD5E1; font-weight:600; font-size:14px;'>Problem &nbsp;&bull;&nbsp; Innovation &nbsp;&bull;&nbsp; Impact &nbsp;&bull;&nbsp; AI Tools</div>", unsafe_allow_html=True)
    with nav3:
        if st.button("Login", use_container_width=True):
            go_to_auth()
    with nav4:
        if st.button("Launch AI →", type="primary", use_container_width=True):
            go_to_auth()

    st.write("")

    st.markdown("""
        <div class="hero-container">
            <div class="pill-badge">⚡ Spatiotemporal Deep Learning &bull; ResNet18 + LSTM + Grad-CAM</div>
            <div class="hero-title">
                Decoding human embryo<br>
                development with <span class="hero-highlight">transparent AI<br>
                that never stops explaining.</span>
            </div>
            <div class="hero-sub">
                Black-box neural networks leave embryologists guessing. EmbryoXAI transforms IVF time-lapse<br>
                microscopy into continuous, frame-by-frame explainable cellular intelligence.
            </div>
        </div>
    """, unsafe_allow_html=True)

    c_cta1, c_cta2, c_stat1, c_stat2 = st.columns([1.4, 1.4, 1.6, 1.6])
    with c_cta1:
        if st.button("🚀 Open Clinical Workstation", type="primary", use_container_width=True):
            go_to_auth()
    with c_cta2:
        if st.button("🔐 Operator Sign In / Register", use_container_width=True):
            go_to_auth()
    with c_stat1:
        st.markdown('<div class="floating-stat"><strong style="font-size:22px; color:#DB2777;">86.58%</strong><br><span style="font-size:12px; color:#475569;">Peak Validation Accuracy</span></div>', unsafe_allow_html=True)
    with c_stat2:
        st.markdown('<div class="floating-stat"><strong style="font-size:22px; color:#7C3AED;">5-Frame</strong><br><span style="font-size:12px; color:#475569;">Spatiotemporal Grad-CAM</span></div>', unsafe_allow_html=True)

    st.write("")
    st.write("")

    st.markdown('<div class="section-tag">THE CLINICAL CHALLENGE</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Manual embryo grading is subjective —<br>and black-box AI lacks clinical trust.</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#CBD5E1; max-width:750px; margin-bottom:24px;'>Traditional morphological assessment relies on brief static observations, while standard CNN classifiers output opaque scores without showing which cellular structures drove the prediction.</p>", unsafe_allow_html=True)

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown('<div class="stat-card">🧬<div class="stat-num">680+</div><div class="stat-desc">Human IVF time-lapse sequences analyzed across Cleavage, Morula, and Blastocyst stages.</div></div>', unsafe_allow_html=True)
    with s2:
        st.markdown('<div class="stat-card">⏱️<div class="stat-num">5 Steps</div><div class="stat-desc">Sequential temporal frames (t1 → t5) modeled via LSTM to capture mitotic cell division dynamics.</div></div>', unsafe_allow_html=True)
    with s3:
        st.markdown('<div class="stat-card">🎯<div class="stat-num">88.0%</div><div class="stat-desc">Precision achieved on early Cleavage Stage blastomere detection using ResNet18 features.</div></div>', unsafe_allow_html=True)
    with s4:
        st.markdown('<div class="stat-card">🔬<div class="stat-num">100%</div><div class="stat-desc">Visual interpretability via frame-level Grad-CAM attention overlays on ICM & zona pellucida.</div></div>', unsafe_allow_html=True)

    st.write("")
    st.write("")

    st.markdown('<div class="section-tag">PLATFORM CAPABILITIES</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Explore Our Explainable IVF AI Modules</div>', unsafe_allow_html=True)
    st.write("")

    row1 = st.columns(3)
    tools_row1 = [
        ("🎞️", "Spatiotemporal Stage Classifier", "Processes 5 chronological IVF frames through ResNet18 + LSTM to classify Cleavage, Morula, and Blastocyst stages."),
        ("🔥", "Frame-by-Frame Grad-CAM", "Generates spatial attention heatmaps for every time step, highlighting blastomeres, compaction, and Inner Cell Mass."),
        ("🔍", "Single-Frame Zoom Inspector", "Interactive time-step scrubber allowing embryologists to inspect high-resolution raw vs. Grad-CAM overlays.")
    ]
    for col, (icon, title, desc) in zip(row1, tools_row1):
        with col:
            st.markdown(f'<div class="tool-card"><div class="tool-icon">{icon}</div><div class="tool-title">{title}</div><div class="tool-body">{desc}</div></div>', unsafe_allow_html=True)
            if st.button("Try Now →", key=title, use_container_width=True):
                go_to_auth()

    st.write("")
    row2 = st.columns(3)
    tools_row2 = [
        ("🛡️", "Role-Based Clinical Portal", "Dedicated access views for Embryologists, IVF Clinicians, AI Researchers, and Students with SHA-256 authentication."),
        ("📄", "Diagnostic Report Exporter", "One-click download of verified Grad-CAM comparison sheets and diagnostic reports for clinical audit trails."),
        ("📊", "Model Telemetry & Metrics", "Live inspection of 5D sequence tensor shapes, softmax probability distributions, and validation confusion matrices.")
    ]
    for col, (icon, title, desc) in zip(row2, tools_row2):
        with col:
            st.markdown(f'<div class="tool-card"><div class="tool-icon">{icon}</div><div class="tool-title">{title}</div><div class="tool-body">{desc}</div></div>', unsafe_allow_html=True)
            if st.button("Try Now →", key=title, use_container_width=True):
                go_to_auth()

    st.markdown("""
        <div class="footer-box">
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:24px;">
                <div style="max-width:300px;">
                    <h3 style="color:#FFFFFF; margin-top:0;">🧬 EMBRYO-XAI</h3>
                    <p style="font-size:14px; color:#DDD6FE;">Explainable Spatiotemporal Deep Learning Platform for Human Embryo Development Analysis.</p>
                </div>
                <div>
                    <h4 style="color:#FFFFFF; margin-top:0;">Architecture</h4>
                    <p style="font-size:14px; margin:4px 0;">ResNet18 Spatial Backbone</p>
                    <p style="font-size:14px; margin:4px 0;">LSTM Temporal Sequence Head</p>
                    <p style="font-size:14px; margin:4px 0;">Spatiotemporal Grad-CAM</p>
                </div>
                <div>
                    <h4 style="color:#FFFFFF; margin-top:0;">Workstation Roles</h4>
                    <p style="font-size:14px; margin:4px 0;">Embryologist Portal</p>
                    <p style="font-size:14px; margin:4px 0;">IVF Clinician Summary</p>
                    <p style="font-size:14px; margin:4px 0;">AI Researcher Diagnostics</p>
                </div>
                <div>
                    <h4 style="color:#FFFFFF; margin-top:0;">Dataset & Validation</h4>
                    <p style="font-size:14px; margin:4px 0;">Human IVF Time-Lapse (Zenodo)</p>
                    <p style="font-size:14px; margin:4px 0;">680 Curated Sequences</p>
                    <p style="font-size:14px; margin:4px 0;">86.58% Peak Val Accuracy</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
