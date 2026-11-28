"""
Apex Institute of Science & Technology - Student Academic Portal
Features:
- Student SSO Login Gateway with 1-Click Demo Profiles & Credentials
- Modern Dashboard with Navigation Sidebar & Logout Control
- AI Academic Advisor Chat powered by LangGraph
- Attendance & Shortage Calculation Simulator
- Course Catalog & Unit Syllabus Explorer
- Personalized Study Timetable Planner
"""

import json
from pathlib import Path
import streamlit as st
from agent.graph import create_college_agent, run_query
from tools.college_tools import (
    get_course_info,
    get_student_attendance,
    search_syllabus,
    generate_study_plan,
    get_faculty_info
)

st.set_page_config(
    page_title="Apex Student Portal",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- LOAD COLLEGE DATABASE -----------------
DATA_PATH = Path(__file__).resolve().parent / "data" / "college_database.json"
with open(DATA_PATH, "r", encoding="utf-8") as f:
    db = json.load(f)

# Initialize Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_id" not in st.session_state:
    st.session_state.student_id = "STU101"

if "current_nav" not in st.session_state:
    st.session_state.current_nav = "advisor"

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am your **Academic Advisory Assistant**. How can I help you today with your courses, attendance, syllabus, or study timetable?"
        }
    ]

if "agent" not in st.session_state:
    st.session_state.agent = create_college_agent()

# ----------------- GLOBAL CUSTOM CSS -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Login Page Styling */
    .login-wrapper {
        max-width: 520px;
        margin: 2rem auto;
        padding: 2.5rem 2rem;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.08), 0 8px 10px -6px rgba(15, 23, 42, 0.04);
        text-align: center;
    }
    
    .login-brand {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 68px;
        height: 68px;
        border-radius: 16px;
        background: linear-gradient(135deg, #1e3a8a 0%, #0f172a 100%);
        color: white;
        font-size: 32px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(30, 58, 138, 0.25);
    }
    
    .login-title {
        font-size: 1.5rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 0.25rem;
        letter-spacing: -0.5px;
    }
    
    .login-subtitle {
        color: #64748b;
        font-size: 0.9rem;
        margin-bottom: 1.5rem;
    }
    
    .demo-box {
        background: #f8fafc;
        border: 1px dashed #cbd5e1;
        border-radius: 12px;
        padding: 1rem;
        margin-top: 1.5rem;
        text-align: left;
    }
    
    /* Portal App Header Bar */
    .app-navbar {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
        padding: 1rem 1.75rem;
        border-radius: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    }
    
    .app-brand {
        font-size: 1.25rem;
        font-weight: 700;
        letter-spacing: -0.3px;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* Metric Cards */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.25rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: #3b82f6;
    }
    
    .metric-card.danger::before {
        background: #ef4444;
    }
    
    .metric-card.success::before {
        background: #10b981;
    }
    
    .metric-title {
        font-size: 0.8rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    
    .metric-val {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0.35rem 0;
    }
    
    .metric-foot {
        font-size: 0.8rem;
        color: #475569;
    }

    /* Status Pills */
    .badge-safe {
        background-color: #ecfdf5;
        color: #059669;
        font-weight: 700;
        padding: 0.25rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        display: inline-block;
        border: 1px solid #a7f3d0;
    }
    
    .badge-danger {
        background-color: #fef2f2;
        color: #dc2626;
        font-weight: 700;
        padding: 0.25rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        display: inline-block;
        border: 1px solid #fecaca;
    }

    /* Card Panels */
    .panel-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# SCREEN 1: UNIVERSITY LOGIN GATEWAY
# =========================================================
if not st.session_state.logged_in:
    # Login screen container
    st.markdown("""
    <div class="login-wrapper">
        <div class="login-brand">🎓</div>
        <div class="login-title">Apex Institute</div>
        <div class="login-subtitle">Student Self-Service & Advisory Portal</div>
    </div>
    """, unsafe_allow_html=True)
    
    _, col_login, _ = st.columns([1, 1.4, 1])
    
    with col_login:
        with st.form("login_form"):
            st.markdown("##### 🔐 Sign in with your Student ID")
            inp_id = st.text_input("Student ID (e.g., STU101)", value="STU101", placeholder="STU101")
            inp_pw = st.text_input("Password", type="password", value="student123", placeholder="••••••••")
            
            submit_btn = st.form_submit_button("Sign In to Portal", type="primary", use_container_width=True)
            
            if submit_btn:
                clean_id = inp_id.strip().upper()
                matched = next((s for s in db["students"] if s["student_id"] == clean_id), None)
                if matched:
                    st.session_state.logged_in = True
                    st.session_state.student_id = clean_id
                    st.success(f"Welcome, {matched['name']}! Loading portal...")
                    st.rerun()
                else:
                    st.error("Invalid Student ID. Please use one of the registered IDs: STU101, STU102, or STU103.")
                    
        st.markdown("""
        <div class="demo-box">
            <span style="font-weight:700; font-size:0.85rem; color:#0f172a;">⚡ Quick 1-Click Demo Profiles:</span>
            <div style="font-size:0.8rem; color:#475569; margin-top:4px;">Select a student persona to sign in instantly:</div>
        </div>
        """, unsafe_allow_html=True)
        
        c_p1, c_p2, c_p3 = st.columns(3)
        with c_p1:
            if st.button("👨‍🎓 Aarav (STU101)\nBorderline Attendance", use_container_width=True):
                st.session_state.logged_in = True
                st.session_state.student_id = "STU101"
                st.rerun()
        with c_p2:
            if st.button("👩‍🎓 Priya (STU102)\n95%+ Attendance", use_container_width=True):
                st.session_state.logged_in = True
                st.session_state.student_id = "STU102"
                st.rerun()
        with c_p3:
            if st.button("👨‍🎓 Rohan (STU103)\nShortage (<70%)", use_container_width=True):
                st.session_state.logged_in = True
                st.session_state.student_id = "STU103"
                st.rerun()

# =========================================================
# SCREEN 2: AUTHENTICATED STUDENT PORTAL DASHBOARD
# =========================================================
else:
    active_stu = next(s for s in db["students"] if s["student_id"] == st.session_state.student_id)
    records = active_stu.get("attendance", {})
    total_held = sum(c["classes_held"] for c in records.values())
    total_att = sum(c["classes_attended"] for c in records.values())
    overall_pct = (total_att / total_held * 100) if total_held > 0 else 0
    has_shortage = any(c["attendance_percentage"] < 75 for c in records.values())

    # --- SIDEBAR NAVIGATION ---
    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center; padding: 1rem 0; border-bottom: 1px solid #e2e8f0; margin-bottom: 1rem;">
            <div style="width:58px; height:58px; border-radius:50%; background:#1e3a8a; color:white; font-size:24px; display:inline-flex; align-items:center; justify-content:center; font-weight:700; margin-bottom:8px;">
                {active_stu['name'][0]}
            </div>
            <div style="font-weight:700; color:#0f172a; font-size:1.05rem;">{active_stu['name']}</div>
            <div style="font-size:0.8rem; color:#64748b;">Roll: {active_stu['student_id']} | Sem {active_stu['semester']}</div>
            <div style="font-size:0.75rem; color:#3b82f6; margin-top:2px;">{active_stu['email']}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("##### 🧭 Portal Navigation")
        if st.button("💬 AI Academic Advisor", use_container_width=True, type="primary" if st.session_state.current_nav == "advisor" else "secondary"):
            st.session_state.current_nav = "advisor"
            st.rerun()
            
        if st.button("📊 Attendance & Shortage Tracker", use_container_width=True, type="primary" if st.session_state.current_nav == "attendance" else "secondary"):
            st.session_state.current_nav = "attendance"
            st.rerun()

        if st.button("📚 Course Catalog & Syllabi", use_container_width=True, type="primary" if st.session_state.current_nav == "courses" else "secondary"):
            st.session_state.current_nav = "courses"
            st.rerun()

        if st.button("📅 Smart Study Planner", use_container_width=True, type="primary" if st.session_state.current_nav == "planner" else "secondary"):
            st.session_state.current_nav = "planner"
            st.rerun()

        st.divider()
        st.markdown("##### 💡 Suggested Questions")
        suggested = [
            f"What is my attendance status for {st.session_state.student_id}?",
            "Tell me about course CS301 Database Systems.",
            "What are the topics in Unit 3 of CS301?",
            "Generate a 3-week study plan for CS302 with 12 hrs/week.",
            "Who is Dr. Sarah Jenkins and what are her office hours?"
        ]
        for q in suggested:
            if st.button(q, key=f"sq_{q}", use_container_width=True):
                st.session_state.current_nav = "advisor"
                st.session_state.prefilled_query = q
                st.rerun()

        st.divider()
        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.messages = []
            st.rerun()

    # --- TOP NAVBAR ---
    st.markdown(f"""
    <div class="app-navbar">
        <div class="app-brand">
            <span>🎓</span>
            <span>Apex Institute • Academic Services Portal</span>
        </div>
        <div style="display:flex; align-items:center; gap:16px;">
            <span class="{'badge-danger' if has_shortage else 'badge-safe'}" style="font-size:0.85rem; padding:6px 14px;">
                {'⚠️ Attendance Shortage Warning' if has_shortage else '✅ Academic Standing: Safe'}
            </span>
            <span style="font-size:0.85rem; color:#cbd5e1;">Term: 2026-2027</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- SUMMARY METRICS BAR ---
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-card {'danger' if overall_pct < 75 else 'success'}">
            <div class="metric-title">Overall Attendance</div>
            <div class="metric-val" style="color: {'#dc2626' if overall_pct < 75 else '#16a34a'};">{overall_pct:.1f}%</div>
            <div class="metric-foot">{total_att} of {total_held} classes attended</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Enrolled Courses</div>
            <div class="metric-val">{len(records)}</div>
            <div class="metric-foot">{active_stu['department']} Dept</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Attendance Threshold</div>
            <div class="metric-val">75.0%</div>
            <div class="metric-foot">University Exam Eligibility Rule</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Exam Calendar</div>
            <div class="metric-val" style="font-size:1.15rem; padding-top:6px;">Midterms Oct 14</div>
            <div class="metric-foot">Finals: Dec 01 - Dec 16, 2026</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # --- VIEW 1: AI ADVISOR CHAT ---
    if st.session_state.current_nav == "advisor":
        st.markdown("### 💬 AI Academic Advisor")
        st.caption("Ask questions regarding courses, attendance status, unit topics, or study plans.")
        
        # Message list container
        chat_box = st.container()
        with chat_box:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # Input handling
        queued_q = st.session_state.pop("prefilled_query", None)
        user_text = st.chat_input("Ask your academic advisor...") or queued_q

        if user_text:
            st.session_state.messages.append({"role": "user", "content": user_text})
            with chat_box:
                with st.chat_message("user"):
                    st.markdown(user_text)
                with st.chat_message("assistant"):
                    with st.spinner("Retrieving verified academic information..."):
                        response = run_query(user_text, thread_id=f"session_{active_stu['student_id']}", agent_app=st.session_state.agent)
                        st.markdown(response["reply"])
                        st.session_state.messages.append({"role": "assistant", "content": response["reply"]})

    # --- VIEW 2: ATTENDANCE TRACKER ---
    elif st.session_state.current_nav == "attendance":
        st.markdown("### 📊 Attendance Records & Shortage Predictor")
        st.caption("Review your subject attendance status. If any course is below 75%, view the required classes to restore exam eligibility.")
        
        for code, att in records.items():
            pct = att["attendance_percentage"]
            held = att["classes_held"]
            attended = att["classes_attended"]
            is_low = pct < 75.0
            
            with st.container():
                st.markdown(f"""
                <div class="panel-box" style="border-left: 4px solid {'#ef4444' if is_low else '#10b981'};">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <h4 style="margin:0 0 4px 0; color:#0f172a;">{code}: {att['course_name']}</h4>
                            <span style="font-size:0.85rem; color:#64748b;">Classes Attended: <b>{attended}</b> / {held} total</span>
                        </div>
                        <span class="{'badge-danger' if is_low else 'badge-safe'}" style="font-size:0.9rem; padding:6px 14px;">
                            {pct:.1f}% [{'Action Required' if is_low else 'Eligible'}]
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.progress(min(1.0, pct / 100.0))
                
                if is_low:
                    classes_needed = int(((0.75 * held) - attended) / 0.25) + 1
                    st.warning(f"🚨 **Attendance Shortage Warning**: You must attend the next **{classes_needed} consecutive classes** without absence to reach 75%.")
                else:
                    margin = int((attended / 0.75) - held)
                    if margin > 0:
                        st.success(f"✅ **Safe Buffer**: You can miss up to **{margin} upcoming classes** and still remain eligible for end-semester exams.")
                    else:
                        st.info("⚠️ **Borderline Standing**: You are right on the 75% limit. Missing the next lecture will result in a shortage.")
                st.write("")

    # --- VIEW 3: COURSES & SYLLABI ---
    elif st.session_state.current_nav == "courses":
        st.markdown("### 📚 Course Catalog & Syllabus Explorer")
        st.caption("Explore course descriptions, class venues, instructor contacts, and complete unit-by-unit syllabus modules.")
        
        c_list = db.get("courses", [])
        c_choice = st.selectbox(
            "Select Course",
            options=[c["code"] for c in c_list],
            format_func=lambda x: f"{x} - {next(c['name'] for c in c_list if c['code'] == x)}"
        )
        
        c_item = next(c for c in c_list if c["code"] == c_choice)
        s_item = next((s for s in db.get("syllabus", []) if s["course_code"] == c_choice), None)
        
        col_c_info, col_c_syl = st.columns([1, 1.3])
        
        with col_c_info:
            st.markdown(f"""
            <div class="panel-box">
                <h3 style="margin-top:0; color:#0f172a;">{c_item['code']} - {c_item['name']}</h3>
                <p style="color:#64748b; font-size:0.9rem;">{c_item['description']}</p>
                <hr style="margin:14px 0; border:0; border-top:1px solid #e2e8f0;" />
                <p style="margin:6px 0; font-size:0.85rem;">👨‍🏫 <b>Instructor:</b> {c_item['instructor']} (<a href="mailto:{c_item['instructor_email']}">{c_item['instructor_email']}</a>)</p>
                <p style="margin:6px 0; font-size:0.85rem;">⏰ <b>Schedule:</b> {c_item['schedule']}</p>
                <p style="margin:6px 0; font-size:0.85rem;">📍 <b>Classroom:</b> {c_item['classroom']}</p>
                <p style="margin:6px 0; font-size:0.85rem;">🎯 <b>Credits:</b> {c_item['credits']} Credits | Semester {c_item['semester']}</p>
                <p style="margin:6px 0; font-size:0.85rem;">🔑 <b>Prerequisites:</b> {', '.join(c_item.get('prerequisites', ['None']))}</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col_c_syl:
            if s_item:
                st.markdown("##### 📖 Syllabus Units")
                for u in s_item.get("units", []):
                    with st.expander(f"Unit {u['unit_number']}: {u['title']} ({u['recommended_hours']} hrs)", expanded=(u['unit_number'] == 1)):
                        for t in u["topics"]:
                            st.markdown(f"• {t}")
                            
                st.markdown("##### 📚 Recommended Textbooks")
                for tb in s_item.get("textbooks", []):
                    st.markdown(f"📖 *{tb}*")
            else:
                st.info("Syllabus is being updated.")

    # --- VIEW 4: STUDY PLANNER ---
    elif st.session_state.current_nav == "planner":
        st.markdown("### 📅 Smart Study Timetable Planner")
        st.caption("Generate a personalized study roadmap allocated across your available hours and remaining weeks.")
        
        col_p_in, col_p_out = st.columns([1, 1.4])
        
        with col_p_in:
            st.markdown("<div class='panel-box'>", unsafe_allow_html=True)
            st.markdown("##### ⚙️ Target Preparation Settings")
            target_course = st.selectbox("Course to Prepare", options=[c["code"] for c in db["courses"]], key="target_c")
            target_hours = st.slider("Dedicated Hours / Week", min_value=4, max_value=24, value=12, step=1)
            target_weeks = st.slider("Weeks Until Exam", min_value=1, max_value=8, value=3, step=1)
            target_weak = st.text_input("Priority Topics / Focus Areas", placeholder="e.g. Dynamic Programming, Normalization")
            
            plan_now = st.button("Generate Study Plan", type="primary", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with col_p_out:
            if plan_now or "active_plan" not in st.session_state:
                st.session_state.active_plan = generate_study_plan.invoke({
                    "course_code": target_course,
                    "available_hours_per_week": target_hours,
                    "target_exam_weeks": target_weeks,
                    "weak_topics": target_weak if target_weak.strip() else None
                })
                
            st.markdown("<div class='panel-box'>", unsafe_allow_html=True)
            st.markdown("##### 🗓️ Your Customized Schedule")
            st.code(st.session_state.active_plan, language="markdown")
            st.download_button(
                label="📥 Download Study Schedule (.txt)",
                data=st.session_state.active_plan,
                file_name=f"Study_Plan_{target_course}.txt",
                mime="text/plain"
            )
            st.markdown("</div>", unsafe_allow_html=True)
