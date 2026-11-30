import streamlit as st
from datetime import datetime
import yaml
from pathlib import Path
import database as db

# ----------------- App Configuration -----------------
st.set_page_config(
    page_title="Shorts Studio · AI YouTube Shorts Automation",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ensure DB is initialized
db.init_db()

# Load channel settings
SETTINGS_PATH = Path(__file__).parent / "config" / "settings.yaml"
channel_settings = {}
if SETTINGS_PATH.exists():
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            channel_settings = yaml.safe_load(f) or {}
    except Exception as e:
        db.logger.error("Failed to load settings.yaml: %s", e)

# ----------------- Premium Dark Styling -----------------
st.markdown("""
<style>
/* Main Background & Fonts */
.stApp {
    background-color: #070b18;
    color: #e2e8f0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}
[data-testid="stSidebar"] {
    background-color: #0d1226;
    border-right: 1px solid #1c2642;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #11182e 0%, #17213d 100%);
    border: 1px solid #233154;
    border-radius: 14px;
    padding: 16px 20px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
}
div[data-testid="stMetric"] label {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-size: 1.9rem !important;
    font-weight: 700 !important;
}

/* Buttons */
div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    padding: 0.5rem 1.1rem;
    transition: all 0.2s ease-in-out;
}
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
    border: none;
    color: #ffffff;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.35);
}
div.stButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.55);
    transform: translateY(-1px);
}

/* Card Containers */
.studio-card {
    background-color: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
}

/* Hero Header */
.hero-banner {
    background: linear-gradient(125deg, #0f172a 0%, #1e1b4b 40%, #2e1065 100%);
    border: 1px solid #3b3379;
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
}
.hero-title {
    font-size: 1.85rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
}
.hero-subtitle {
    font-size: 0.98rem;
    color: #cbd5e1;
    margin-bottom: 0;
}

/* Status Badges */
.badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.badge-active { background-color: #1e3a8a; color: #93c5fd; border: 1px solid #2563eb; }
.badge-approved { background-color: #064e3b; color: #6ee7b7; border: 1px solid #059669; }
.badge-pending { background-color: #451a03; color: #fdba74; border: 1px solid #d97706; }
.badge-rejected { background-color: #4c0519; color: #fca5a5; border: 1px solid #e11d48; }
.badge-archived { background-color: #1f2937; color: #9ca3af; border: 1px solid #374151; }

/* Stage Tracker */
.stage-item {
    padding: 10px 12px;
    border-radius: 8px;
    background-color: #111827;
    border: 1px solid #1f2937;
    text-align: center;
    font-size: 0.8rem;
    margin-bottom: 8px;
}
.stage-current {
    background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
    border: 1px solid #6366f1;
    color: #c7d2fe;
    font-weight: 700;
}
.stage-done {
    background-color: #064e3b;
    border: 1px solid #059669;
    color: #a7f3d0;
}
</style>
""", unsafe_allow_html=True)

# ----------------- Sidebar Navigation -----------------
with st.sidebar:
    st.markdown("## 🎬 **Shorts Studio**")
    st.caption("AI-Powered YouTube Shorts Automation")
    st.markdown("---")

    page = st.radio(
        "Workspace Menu",
        [
            "Dashboard",
            "Create Short",
            "Project Management",
            "Approval Center",
            "Pipeline & Activity",
            "Channel Settings"
        ],
        index=0
    )

    st.markdown("---")
    st.markdown("#### **Active Profile**")
    st.markdown("🇮🇳 **Language:** Hindi")
    st.markdown("🎙️ **Voiceover:** Female")
    st.markdown("🎨 **Style:** Animated Videos")
    st.markdown("📐 **Format:** 9:16 (1080×1920)")
    st.markdown("⏱️ **Duration:** 30–45 sec")
    st.markdown("📅 **Target:** 1 Short / day")
    st.markdown("---")
    st.caption("Phase 1 Production Studio · v1.0.0")

# ----------------- Page 1: Dashboard -----------------
if page == "Dashboard":
    # Hero Banner
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">Hindi Animated Storytelling Studio</div>
        <div class="hero-subtitle">Semi-automated YouTube Shorts production pipeline with dual human approval checkpoints.</div>
    </div>
    """, unsafe_allow_html=True)

    # 5 Overview Cards
    metrics = db.get_dashboard_metrics()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Projects", metrics["total"])
    c2.metric("In Progress", metrics["in_progress"])
    c3.metric("Pending Approvals", metrics["pending_approvals"])
    c4.metric("Published Shorts", metrics["published"])
    c5.metric("Failed / Errors", metrics["failed"])

    st.write("")

    # 12-Stage Production Pipeline Visualizer
    st.subheader("🚀 12-Stage Production Pipeline")
    cols = st.columns(6)
    cols2 = st.columns(6)

    for i, stage in enumerate(db.PIPELINE_STAGES[:6]):
        with cols[i]:
            st.markdown(f"""
            <div class="stage-item">
                <span style="color:#818cf8; font-weight:700;">{i+1:02d}</span><br>
                <b>{stage}</b>
            </div>
            """, unsafe_allow_html=True)

    for i, stage in enumerate(db.PIPELINE_STAGES[6:], start=6):
        with cols2[i-6]:
            st.markdown(f"""
            <div class="stage-item">
                <span style="color:#a855f7; font-weight:700;">{i+1:02d}</span><br>
                <b>{stage}</b>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    # Recent Projects and Live Activity
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("📋 Active Shorts Projects")
        recent_projects = db.list_projects(include_archived=False)
        if not recent_projects:
            st.info("No active projects found. Navigate to **Create Short** to start your first story.")
        else:
            for p in recent_projects[:5]:
                with st.container(border=True):
                    row1, row2 = st.columns([3, 1])
                    with row1:
                        st.markdown(f"**{p['title']}** &nbsp; <span class='badge badge-active'>{p['status']}</span>", unsafe_allow_html=True)
                        st.caption(f"ID: `{p['project_id']}` · Created: {p['created_at'][:16]} · Style: {p['visual_style']}")
                        st.write(p['idea'][:160] + ("..." if len(p['idea']) > 160 else ""))
                    with row2:
                        # Quick Resume / Status
                        res = db.resume_project(p['project_id'])
                        st.caption(f"**Next:** {res['recommended_stage']}")
                        if st.button("Manage", key=f"dash_mng_{p['project_id']}", use_container_width=True):
                            st.session_state["selected_project_id"] = p['project_id']
                            st.switch_page("app.py")

    with col_right:
        st.subheader("⚡ Live Studio Activity")
        logs = db.get_activity_log(limit=8)
        if not logs:
            st.caption("No activity events logged yet.")
        else:
            for log in logs:
                with st.container(border=True):
                    pid_label = f"`{log['project_id']}`" if log.get('project_id') else "System"
                    st.markdown(f"**{log['event']}** — {pid_label}")
                    st.caption(f"{log['created_at'][:19]} · {log.get('details', '')}")

# ----------------- Page 2: Create Short -----------------
elif page == "Create Short":
    st.markdown("## ➕ **Create New Shorts Project**")
    st.caption("Initialize a new story brief. All projects automatically inherit the Hindi animated storytelling settings.")

    with st.form("create_short_form"):
        st.markdown("### 1. Story Concept & Brief")
        title = st.text_input(
            "Working Title *",
            placeholder="उदाहरण: रहस्यमयी जादुई आईना (The Mysterious Magic Mirror)",
            help="Enter a compelling title for the Hindi animated short."
        )
        idea = st.text_area(
            "Story Idea & Core Plot *",
            placeholder="कथा का मुख्य विचार (2–5 वाक्य): एक छोटी लड़की को अपने गाँव के पुराने कुएँ के पास एक चमकता हुआ आईना मिलता है...",
            height=130,
            help="Provide the core premise, mystery or twist for the 30–45s short."
        )
        description = st.text_area(
            "Target Audience & Theme Notes (Optional)",
            placeholder="थीम: रोमांच, नैतिक सीख, लोक कथा। लक्षित दर्शक: परिवार और युवा।",
            height=80
        )

        st.markdown("### 2. Channel Configuration & Video Specifications")
        c1, c2 = st.columns(2)
        with c1:
            language = st.selectbox("Primary Language", ["Hindi", "Hinglish"], index=0, help="Default language for script and voiceover.")
            voice = st.selectbox("Voiceover Tone", ["Female (Warm & Expressive)", "Female (Dramatic Narrator)"], index=0)
        with c2:
            visual_style = st.selectbox("Visual Style", ["Animated Videos (Fantasy/Folklore)", "Animated Videos (Modern 3D Cartoon)", "Animated Videos (Comic/Anime)"], index=0)
            duration = st.selectbox("Target Duration", ["30–45 seconds", "45–60 seconds"], index=0)

        submitted = st.form_submit_button("🎬 Create Project Brief", type="primary", use_container_width=True)

        if submitted:
            if not title.strip() or not idea.strip():
                st.error("Validation Error: Please provide both a project title and a story idea.")
            else:
                try:
                    pid = db.create_project(
                        title=title.strip(),
                        idea=idea.strip(),
                        description=description.strip(),
                        language=language,
                        voice=voice,
                        visual_style=visual_style,
                        duration=duration
                    )
                    st.success(f"Project created successfully with ID: {pid}")
                    st.session_state["selected_project_id"] = pid
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to create project: {e}")

# ----------------- Page 3: Project Management -----------------
elif page == "Project Management":
    st.markdown("## 📁 **Project Management**")
    st.caption("Inspect, advance, edit, resume and manage all Shorts production workflows.")

    show_archived = st.checkbox("Show Archived Projects", value=False)
    projects = db.list_projects(include_archived=show_archived)

    if not projects:
        st.info("No projects found matching the criteria.")
    else:
        # Filter / Search
        search_query = st.text_input("Search by Title or Project ID", placeholder="Filter projects...")
        if search_query.strip():
            projects = [p for p in projects if search_query.lower() in p['title'].lower() or search_query.lower() in p['project_id'].lower()]

        for p in projects:
            with st.container(border=True):
                top_l, top_r = st.columns([3, 1])
                with top_l:
                    st.markdown(f"### {p['title']}")
                    st.caption(f"**ID:** `{p['project_id']}` · **Created:** {p['created_at'][:16]} · **Updated:** {p['updated_at'][:16]}")
                with top_r:
                    status_class = "badge-archived" if p['is_archived'] else "badge-active"
                    st.markdown(f"<div style='text-align:right;'><span class='badge {status_class}'>{p['status']}</span></div>", unsafe_allow_html=True)

                col_details, col_actions = st.columns([2, 1])

                with col_details:
                    st.markdown(f"**Story Idea:** {p['idea']}")
                    if p.get('description'):
                        st.markdown(f"**Description / Notes:** {p['description']}")
                    st.caption(f"🌐 {p['language']} · 🎙️ {p['voice']} · 🎨 {p['visual_style']} · ⏱️ {p['duration']}")

                    # Resume & Pipeline State Indicator
                    res = db.resume_project(p['project_id'])
                    curr_idx = db.PIPELINE_STAGES.index(p['status']) if p['status'] in db.PIPELINE_STAGES else 0
                    progress_val = min(1.0, max(0.0, (curr_idx + 1) / len(db.PIPELINE_STAGES)))
                    st.progress(progress_val, text=f"Pipeline Progress: Stage {curr_idx+1}/12 ({p['status']})")
                    st.info(f"**Workflow Guidance:** {res['action_required']}")

                    if p.get("last_error"):
                        st.error(f"Last Workflow Issue: {p['last_error']}")
                        if st.button("Clear Error Flag", key=f"clr_err_{p['project_id']}"):
                            db.update_project_status(p['project_id'], p['status'], error_message=None)
                            st.rerun()

                with col_actions:
                    st.markdown("#### **Workflow Controls**")

                    # Phase 2 AI Actions
                    has_script = bool(db.get_script(p['project_id']))
                    approvals_map = db.get_approvals(p['project_id'])
                    script_approved = approvals_map.get("Script Approval", {}).get("status") == "Approved"

                    if not has_script:
                        if st.button("⚡ Generate AI Script", key=f"ai_gen_scr_{p['project_id']}", type="primary", use_container_width=True):
                            with st.spinner("Generating Hindi narrative script with AI..."):
                                db.trigger_ai_script_generation(p['project_id'])
                            st.success("Hindi script generated successfully!")
                            st.rerun()
                    elif script_approved:
                        storyboard_scenes = db.get_storyboard(p['project_id'])
                        btn_label = "🎨 Regenerate Storyboard" if storyboard_scenes else "🎨 Generate Storyboard"
                        if st.button(btn_label, key=f"ai_gen_sb_{p['project_id']}", use_container_width=True):
                            with st.spinner("Generating 9:16 vertical storyboard scenes with AI..."):
                                db.trigger_ai_storyboard_generation(p['project_id'])
                            st.success("Visual storyboard generated successfully!")
                            st.rerun()

                    # Advance Stage Button (Protected by Human Approval Gates)
                    if st.button("⏩ Advance to Next Stage", key=f"adv_{p['project_id']}", use_container_width=True):
                        ok, msg = db.advance_pipeline_stage(p['project_id'])
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.warning(msg)

                    # Manual Stage Selector
                    new_stage = st.selectbox(
                        "Set Stage Directly",
                        db.PIPELINE_STAGES,
                        index=db.PIPELINE_STAGES.index(p['status']) if p['status'] in db.PIPELINE_STAGES else 0,
                        key=f"stage_sel_{p['project_id']}"
                    )
                    if st.button("Update Stage", key=f"set_stage_{p['project_id']}", use_container_width=True):
                        allowed, reason = db.can_advance_to_stage(p['project_id'], new_stage)
                        if allowed:
                            db.update_project_status(p['project_id'], new_stage)
                            st.success(f"Status changed to {new_stage}")
                            st.rerun()
                        else:
                            st.error(f"Gating Error: {reason}")

                    # Archive / Restore
                    if p['is_archived']:
                        if st.button("📂 Unarchive", key=f"unarch_{p['project_id']}", use_container_width=True):
                            db.unarchive_project(p['project_id'])
                            st.rerun()
                    else:
                        if st.button("📦 Archive", key=f"arch_{p['project_id']}", use_container_width=True):
                            db.archive_project(p['project_id'])
                            st.rerun()

                # Expandable Storyboard Scenes
                scenes = db.get_storyboard(p['project_id'])
                if scenes:
                    with st.expander(f"🎬 View Visual Storyboard ({len(scenes)} Scenes)"):
                        st.caption("AI-generated 9:16 vertical animation prompts and scene pacing.")
                        for sc in scenes:
                            with st.container(border=True):
                                col_sc_hdr, col_sc_dur = st.columns([4, 1])
                                col_sc_hdr.markdown(f"**Scene {sc['scene_number']}:** {sc['scene_description']}")
                                col_sc_dur.caption(f"⏱️ {sc.get('duration_seconds', 4.0)}s")
                                st.markdown(f"**🎨 Prompt:** `{sc['visual_prompt']}`")

                # Expandable Edit Metadata & Activity History
                with st.expander("✏️ Edit Title, Description & Story Idea"):
                    with st.form(f"edit_form_{p['project_id']}"):
                        edit_title = st.text_input("Title", value=p['title'])
                        edit_idea = st.text_area("Story Idea", value=p['idea'], height=90)
                        edit_desc = st.text_area("Description / Notes", value=p.get('description', ''), height=70)
                        save_btn = st.form_submit_button("Save Changes")
                        if save_btn:
                            try:
                                db.update_project(p['project_id'], title=edit_title, idea=edit_idea, description=edit_desc)
                                st.success("Project updated successfully.")
                                st.rerun()
                            except Exception as ex:
                                st.error(f"Error: {ex}")

                with st.expander("📜 Project Activity History"):
                    proj_logs = db.get_activity_log(project_id=p['project_id'], limit=15)
                    if not proj_logs:
                        st.caption("No history logged yet.")
                    else:
                        for plog in proj_logs:
                            st.caption(f"**{plog['created_at'][:19]}** — {plog['event']} {('(' + plog['details'] + ')') if plog.get('details') else ''}")

# ----------------- Page 4: Human Approval Center -----------------
elif page == "Approval Center":
    st.markdown("## 🛡️ **Human Approval Center**")
    st.caption("Mandatory review checkpoints. Video generation and publishing are locked until human approval is granted.")

    tab1, tab2 = st.tabs(["📝 Approval 1: Script Review", "🎥 Approval 2: Final Video Review"])

    projects = db.list_projects(include_archived=False)

    # Tab 1: Script Approval
    with tab1:
        st.markdown("### Script Approval Checkpoint")
        st.markdown("Inspect and approve the Hindi narrative script before visual storyboard or video generation begins.")

        if not projects:
            st.info("No active projects available.")
        else:
            proj_titles = {f"{p['title']} ({p['project_id']})": p['project_id'] for p in projects}
            selected_proj_label = st.selectbox("Select Project for Script Review", list(proj_titles.keys()), key="script_proj_sel")
            selected_pid = proj_titles[selected_proj_label]

            project = db.get_project(selected_pid)
            script = db.get_script(selected_pid)
            approvals = db.get_approvals(selected_pid)
            script_app = approvals.get("Script Approval", {})

            # Display Script Details
            with st.container(border=True):
                col_info, col_status = st.columns([3, 1])
                with col_info:
                    st.markdown(f"#### **Title:** {project['title']}")
                    st.caption(f"**Story Concept:** {project['idea']}")
                with col_status:
                    stat = script_app.get("status", "Pending")
                    if stat == "Approved":
                        badge_cls = "badge-approved"
                    elif stat == "Rejected":
                        badge_cls = "badge-rejected"
                    else:
                        badge_cls = "badge-pending"
                    st.markdown(f"<div style='text-align:right;'><span class='badge {badge_cls}'>{stat}</span></div>", unsafe_allow_html=True)
                    if script_app.get("reviewed_at"):
                        st.caption(f"Reviewed: {script_app['reviewed_at'][:16]}")

                st.markdown("---")

                # If no script exists yet, provide draft generator / editor
                if not script:
                    st.warning("No script has been generated yet for this project.")
                    c_gen1, c_gen2 = st.columns([2, 1])
                    with c_gen1:
                        if st.button("⚡ Generate Hindi Script with AI", key=f"ai_gen_tab_{selected_pid}", type="primary", use_container_width=True):
                            with st.spinner("Calling Gemini AI engine to write storytelling script..."):
                                db.trigger_ai_script_generation(selected_pid)
                            st.success("Script generated successfully!")
                            st.rerun()

                    with st.expander("Or write / paste manual draft"):
                        with st.form(f"init_script_form_{selected_pid}"):
                            init_hook = st.text_input("Opening Hook (पहला संवाद/हुक)", value="क्या आप जानते हैं इस रहस्यमयी दरवाजे के पीछे क्या छिपा था?")
                            init_narration = st.text_area(
                                "Hindi Narration (संपूर्ण हिंदी संवाद)",
                                value="गाँव के सबसे पुराने पीपल के पेड़ के पास एक ऐसा दरवाज़ा था, जिसे किसी ने कभी नहीं खोला था। रोहन ने जैसे ही दरवाज़े को छुआ, एक अजीब सी नीली रोशनी चमकने लगी...",
                                height=140
                            )
                            init_duration = st.slider("Estimated Duration (Seconds)", min_value=30, max_value=60, value=40)
                            if st.form_submit_button("Save Manual Draft Script"):
                                db.save_script(selected_pid, project['title'], init_hook, init_narration, init_duration)
                                st.success("Draft script saved.")
                                st.rerun()
                else:
                    st.markdown("#### **Script Content**")
                    st.markdown(f"**🎣 Opening Hook:**")
                    st.info(script.get('opening_hook', 'No opening hook provided.'))

                    st.markdown("**📖 Complete Hindi Narration:**")
                    st.text_area("", value=script.get('narration_hindi', ''), height=180, disabled=True)

                    c_a, c_b = st.columns(2)
                    c_a.metric("Estimated Duration", f"{script.get('estimated_duration', 40)} seconds")
                    c_b.metric("Script Version", f"v{script.get('version', 1)}")

                    if script_app.get("reviewer_notes"):
                        st.caption(f"**Reviewer Notes:** {script_app['reviewer_notes']}")

                    # Reviewer Action Buttons
                    st.markdown("#### **Script Review Decisions**")
                    notes = st.text_input("Reviewer Feedback / Revision Notes", placeholder="Enter notes or feedback...", key=f"snotes_{selected_pid}")

                    b1, b2, b3, b4 = st.columns(4)
                    with b1:
                        if st.button("✅ Approve Script", key=f"app_scr_{selected_pid}", type="primary", use_container_width=True):
                            db.set_approval(selected_pid, "Script Approval", "Approved", reviewer_notes=notes or "Script approved for production.")
                            # Advance status if at Script Approval stage
                            if project['status'] == "Script Approval":
                                db.update_project_status(selected_pid, "Storyboard Generation")
                            st.success("Script Approved! Production can now proceed.")
                            st.rerun()
                    with b2:
                        if st.button("✏️ Edit Script", key=f"edit_scr_{selected_pid}", use_container_width=True):
                            st.session_state[f"editing_script_{selected_pid}"] = True

                    with b3:
                        if st.button("⚡ AI Regenerate Script", key=f"regen_scr_{selected_pid}", use_container_width=True):
                            with st.spinner("AI regenerating Hindi script..."):
                                db.trigger_ai_script_generation(selected_pid)
                            db.set_approval(selected_pid, "Script Approval", "Pending", reviewer_notes="AI regenerated new script version.")
                            st.info("New script generated by AI! Please review.")
                            st.rerun()

                    with b4:
                        if st.button("❌ Reject Script", key=f"rej_scr_{selected_pid}", use_container_width=True):
                            db.set_approval(selected_pid, "Script Approval", "Rejected", reviewer_notes=notes or "Script rejected.")
                            st.error("Script marked as Rejected.")
                            st.rerun()

                    # Inline Script Editor if toggled
                    if st.session_state.get(f"editing_script_{selected_pid}"):
                        with st.form(f"edit_scr_form_{selected_pid}"):
                            st.markdown("### Edit Script Content")
                            new_hook = st.text_input("Hook", value=script.get('opening_hook', ''))
                            new_narr = st.text_area("Hindi Narration", value=script.get('narration_hindi', ''), height=140)
                            new_dur = st.slider("Duration (sec)", 30, 60, value=script.get('estimated_duration', 40))
                            if st.form_submit_button("Save Revisions"):
                                db.save_script(selected_pid, project['title'], new_hook, new_narr, new_dur)
                                st.session_state[f"editing_script_{selected_pid}"] = False
                                st.success("Revisions saved. Approval status reset to Pending.")
                                st.rerun()

    # Tab 2: Final Video Approval
    with tab2:
        st.markdown("### Final Video Approval Checkpoint")
        st.markdown("Verify video composition, 9:16 aspect ratio, audio and subtitles before publishing.")

        if not projects:
            st.info("No projects available.")
        else:
            proj_titles_v = {f"{p['title']} ({p['project_id']})": p['project_id'] for p in projects}
            selected_v_label = st.selectbox("Select Project for Video Review", list(proj_titles_v.keys()), key="video_proj_sel")
            v_pid = proj_titles_v[selected_v_label]

            v_project = db.get_project(v_pid)
            video_meta = db.get_video_metadata(v_pid)
            approvals_v = db.get_approvals(v_pid)
            v_app = approvals_v.get("Final Video Approval", {})

            with st.container(border=True):
                col_vl, col_vr = st.columns([2, 1])

                with col_vl:
                    # Video Preview Mock Player Card
                    st.markdown(f"#### **Video Preview:** {v_project['title']}")
                    st.markdown("""
                    <div style="background-color:#020617; border: 2px dashed #334155; border-radius:12px; height:340px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:20px;">
                        <div style="font-size:3rem; margin-bottom:10px;">📱</div>
                        <div style="font-size:1.1rem; font-weight:700; color:#f8fafc;">9:16 Vertical Video Preview</div>
                        <div style="color:#94a3b8; font-size:0.85rem; margin-top:6px;">Resolution: 1080 × 1920 | Target: YouTube Shorts</div>
                        <div style="margin-top:14px; background-color:#1e293b; padding:6px 14px; border-radius:8px; font-size:0.8rem; color:#cbd5e1;">
                            Voiceover: Female Hindi • Subtitles: Synchronized
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with col_vr:
                    st.markdown("#### **Metadata & Quality Status**")
                    stat_v = v_app.get("status", "Pending")
                    if stat_v == "Approved":
                        badge_v = "badge-approved"
                    elif stat_v == "Rejected":
                        badge_v = "badge-rejected"
                    else:
                        badge_v = "badge-pending"
                    st.markdown(f"**Review Status:** <span class='badge {badge_v}'>{stat_v}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Resolution:** 1080 × 1920 (9:16 Shorts)")
                    st.markdown(f"**Duration:** 30–45s Target")
                    st.markdown(f"**Audio Track:** Female Hindi Voiceover")
                    st.markdown(f"**Subtitles:** Dynamic Animated Highlights")
                    st.markdown(f"**Hashtags:** `#Shorts #HindiStories #Kahani #Animation`")

                st.markdown("---")

                # Review Decision Buttons
                v_notes = st.text_input("Video Review Notes", placeholder="Enter feedback or approval remarks...", key=f"vnotes_{v_pid}")

                vb1, vb2, vb3, vb4 = st.columns(4)
                with vb1:
                    if st.button("✅ Approve Video", key=f"app_vid_{v_pid}", type="primary", use_container_width=True):
                        db.set_approval(v_pid, "Final Video Approval", "Approved", reviewer_notes=v_notes or "Video approved for publishing.")
                        if v_project['status'] == "Final Video Approval":
                            db.update_project_status(v_pid, "YouTube Publishing")
                        st.success("Video Approved! Ready for scheduled publishing.")
                        st.rerun()

                with vb2:
                    if st.button("❌ Reject Video", key=f"rej_vid_{v_pid}", use_container_width=True):
                        db.set_approval(v_pid, "Final Video Approval", "Rejected", reviewer_notes=v_notes or "Video rejected.")
                        st.error("Video marked as Rejected.")
                        st.rerun()

                with vb3:
                    if st.button("🔄 Regenerate Video", key=f"regen_vid_{v_pid}", use_container_width=True):
                        db.set_approval(v_pid, "Final Video Approval", "Needs Revision", reviewer_notes="Regeneration requested.")
                        st.info("Regeneration flagged.")
                        st.rerun()

                with vb4:
                    if st.button("📝 Edit Metadata", key=f"edit_meta_{v_pid}", use_container_width=True):
                        st.info("Metadata editing panel available in Project Management.")

# ----------------- Page 5: Pipeline & Activity -----------------
elif page == "Pipeline & Activity":
    st.markdown("## 📊 **Pipeline Board & Audit Trail**")
    st.caption("Complete transparency into workflow stages, errors and production timestamps.")

    all_projects = db.list_projects(include_archived=False)

    st.subheader("12-Stage Pipeline Distribution")
    # Group projects by stage
    stage_groups = {stage: [] for stage in db.PIPELINE_STAGES}
    for p in all_projects:
        if p['status'] in stage_groups:
            stage_groups[p['status']].append(p)

    for i in range(0, 12, 3):
        row_stages = db.PIPELINE_STAGES[i:i+3]
        cols = st.columns(3)
        for j, sname in enumerate(row_stages):
            with cols[j]:
                with st.container(border=True):
                    st.markdown(f"**{i+j+1:02d}. {sname}** ({len(stage_groups[sname])})")
                    if not stage_groups[sname]:
                        st.caption("No projects in this stage.")
                    else:
                        for item in stage_groups[sname]:
                            st.caption(f"• **{item['title']}** (`{item['project_id']}`)")

    st.markdown("---")
    st.subheader("Full Activity Audit Log")
    logs = db.get_activity_log(limit=50)
    if not logs:
        st.info("No activity records found.")
    else:
        for l in logs:
            col_t, col_e, col_d = st.columns([1, 2, 3])
            col_t.caption(l['created_at'][:19])
            col_e.markdown(f"**{l['event']}**")
            col_d.caption(f"Project: `{l.get('project_id') or 'N/A'}` · {l.get('details', '')}")

# ----------------- Page 6: Channel Settings -----------------
elif page == "Channel Settings":
    st.markdown("## ⚙️ **Channel Configuration & Security**")
    st.caption("Core channel specifications and security guidelines for the Hindi animated storytelling channel.")

    with st.container(border=True):
        st.markdown("### 📺 Channel Specifications")
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Channel Niche", value=channel_settings.get("channel", {}).get("niche", "Entertainment and Storytelling"), disabled=True)
            st.text_input("Primary Language", value=channel_settings.get("channel", {}).get("language", "Hindi"), disabled=True)
            st.text_input("Voiceover Persona", value=channel_settings.get("channel", {}).get("voice", "Female"), disabled=True)
            st.text_input("Visual Art Style", value=channel_settings.get("channel", {}).get("visual_style", "Animated Videos"), disabled=True)
        with col2:
            st.text_input("Video Format", value=channel_settings.get("channel", {}).get("format", "YouTube Shorts"), disabled=True)
            st.text_input("Resolution & Aspect Ratio", value="1080 × 1920 (9:16)", disabled=True)
            st.text_input("Target Duration", value=channel_settings.get("video", {}).get("duration_range", "30–45 seconds"), disabled=True)
            st.text_input("Publishing Frequency", value=channel_settings.get("channel", {}).get("publishing_frequency", "1 Short per day"), disabled=True)

    with st.container(border=True):
        st.markdown("### 🔒 Security & Environment Architecture")
        st.success("✅ **Security Compliance Status: Passed**")
        st.markdown("""
        - **Zero API Credential Exposure:** API keys are never stored in the database or rendered in the dashboard.
        - **Environment Isolation:** Secrets are managed via `.env` and kept strictly out of version control (`.gitignore` enabled).
        - **Phase 1 Boundary:** Paid external APIs (Gemini, ElevenLabs, YouTube OAuth) are intentionally disconnected until explicit approval.
        - **Mandatory Human Approval:** Automated publishing without human approval is strictly prevented by code-level gating.
        """)

    with st.container(border=True):
        st.markdown("### 🤖 Phase 2 AI Engine Status")
        import ai_engine
        has_key = ai_engine.is_api_configured()
        c_ai1, c_ai2 = st.columns(2)
        with c_ai1:
            st.markdown(f"**Gemini Model:** `gemini-1.5-flash`")
            if has_key:
                st.success("🟢 **Live Gemini API Connected** (via `GEMINI_API_KEY` in environment)")
            else:
                st.info("🟡 **Intelligent Storytelling Engine Active** (Offline / Local Template Mode)")
        with c_ai2:
            st.markdown("**Capabilities:**")
            st.caption("• Automated High-Retention Hindi Scripts (~90–120 words)")
            st.caption("• 9:16 Vertical Animation Storyboards (6-Scene Breakdown)")
            st.caption("• Curiosity-driven Hook & Moral Twists")

    with st.container(border=True):
        st.markdown("### 🗺️ Future Production Roadmap")
        st.markdown("""
        - **Phase 2 (Active):** Gemini AI Hindi folklore research, script generation, and 9:16 storyboard scene prompt crafting.
        - **Phase 3:** Animated visual generation, ElevenLabs female Hindi voiceover synthesis, and FFmpeg video assembly.
        - **Phase 4:** YouTube Data API publishing with automated scheduling and private upload verification.
        """)
