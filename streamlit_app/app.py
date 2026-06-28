# streamlit_app/app.py
import streamlit as st
import requests
import re

API_URL = "https://studentperformancechecker.onrender.com/predict"  # for local. use http://backend:8000/predict in docker

st.set_page_config(page_title="Student Performance Analyzer", layout="wide", initial_sidebar_state="collapsed")

# --- Header ---
st.markdown("""
<style>
.big-title {font-size:34px; font-weight:700; margin-bottom:6px;}
.small-muted {color: #bfc7d2; font-size:14px;}
.card {background-color:#0f1720; padding:18px; border-radius:12px; margin-bottom:18px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">🎓 Student Performance Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="small-muted">Predicts Pass / Fail based on midterm, assignments, attendance, study time, behavior and sports participation.</div>', unsafe_allow_html=True)
st.write("")

# --- Input form in two columns ---
with st.form("student_form", clear_on_submit=False):
    col1, col2 = st.columns([2,1])
    with col1:
        student_id = st.text_input("Student ID", value="")
        midterm_marks = st.number_input("Midterm marks (0-100)", min_value=0.0, max_value=100.0, value=60.0, step=0.5)
        assignment_marks = st.number_input("Assignment marks (0-100)", min_value=0.0, max_value=100.0, value=65.0, step=0.5)
        extracurricular_sports = st.checkbox("Participates in sports?")
    with col2:
        attendance_pct = st.slider("Attendance (%)", 0.0, 100.0, 75.0, step=0.1)
        study_time_hrs = st.slider("Study hours per day", 0.0, 8.0, 2.0, step=0.25)
        behavior_score = st.selectbox("Behavior score (1 poor → 5 excellent)", options=[1,2,3,4,5], index=2)
    submitted = st.form_submit_button("🔮 Predict")

# --- client-side validation ---
def validate_student_id(sid: str) -> (bool, str):
    if not sid or sid.strip() == "":
        return False, "Student ID is required."
    # pattern used in Pydantic
    if not re.match(r'^[A-Za-z0-9_-]{3,20}$', sid):
        return False, "Student ID must be 3-20 characters; letters, numbers, '_' or '-'."
    return True, ""

if submitted:
    ok, msg = validate_student_id(student_id)
    if not ok:
        st.error(msg)
    else:
        payload = {
            "student_id": str(student_id),
            "attendance_pct": float(attendance_pct),
            "study_time_hrs": float(study_time_hrs),
            "behavior_score": int(behavior_score),
            "midterm_marks": float(midterm_marks),
            "assignment_marks": float(assignment_marks),
            "extracurricular_sports": int(extracurricular_sports)
        }
        try:
            with st.spinner("Contacting model..."):
                res = requests.post(API_URL, json=payload, timeout=10)
            if res.status_code == 200:
                out = res.json()
                # --- display results in a polished layout ---
                st.markdown("---")
                st.header("📊 Prediction Results")
                left, mid, right = st.columns([2,1,1])
                with left:
                    label = out.get("predicted_label", "Unknown")
                    prob = out.get("probability", 0.0)
                    fs = out.get("final_score_estimated", None)
                    st.markdown(f"**Predicted:** <span style='font-size:26px'>{label}</span>", unsafe_allow_html=True)
                    st.write(f"**Estimated final score:** {fs}")
                with mid:
                    st.metric(label="Confidence", value=f"{prob*100:.2f}%")
                with right:
                    # simple derived metric: study intensity (just illustrative)
                    st.metric(label="Study (hrs/day)", value=f"{study_time_hrs:.2f}")

                st.markdown("### 🔎 Probability Distribution (approx)")
                # If model returned probabilities per class, show distribution. For binary, show pass vs fail
                if isinstance(out.get("probability"), float):
                    # we only have predicted probability — show pass vs fail
                    pred = label
                    pass_prob = prob if label == "Pass" else (1 - prob)
                    fail_prob = 1 - pass_prob
                    p1, p2 = st.columns(2)
                    p1.subheader("Pass")
                    p1.write(f"{pass_prob*100:.2f}%")
                    p2.subheader("Fail")
                    p2.write(f"{fail_prob*100:.2f}%")
                st.markdown("---")

                # Profile summary (right aligned)
                st.subheader("🧾 Your Profile Summary")
                colA, colB = st.columns(2)
                with colA:
                    st.write(f"**Attendance:** {attendance_pct:.1f}%")
                    st.write(f"**Midterm:** {midterm_marks:.1f}")
                    st.write(f"**Assignments:** {assignment_marks:.1f}")
                with colB:
                    st.write(f"**Behavior score:** {behavior_score}")
                    st.write(f"**Sports:** {'Yes' if extracurricular_sports else 'No'}")
                    st.write(f"**Study hours/day:** {study_time_hrs:.2f}")

            else:
                st.error(f"API error {res.status_code}: {res.text}")
        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
