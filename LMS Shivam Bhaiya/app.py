
import streamlit as st
import random
import database

st.set_page_config(page_title="Lagviora Academy - LMS Portal", layout="wide")
database.init_db()

if "user" not in st.session_state:
    st.session_state.user = None
if "otp" not in st.session_state:
    st.session_state.otp = None
if "pending_user" not in st.session_state:
    st.session_state.pending_user = None

def get_progress(email):
    conn = database.get_conn()
    att = conn.execute("SELECT status FROM attendance WHERE user_email=?", (email,)).fetchall()
    asg = conn.execute("SELECT marks, max_marks FROM assignments WHERE student_email=?", (email,)).fetchall()
    conn.close()
    total_att = len(att)
    present = sum(1 for r in att if r[0] == "Present")
    att_pct = (present / total_att * 100) if total_att else 0.0
    total_m = sum(r[0] for r in asg)
    max_m = sum(r[1] for r in asg)
    score_pct = (total_m / max_m * 100) if max_m else 0.0
    return present, total_att, att_pct, score_pct

# ---------------- LOGIN + OTP ----------------
if st.session_state.user is None:
    st.title("Lagviora Academy - 360° LMS Portal")
    st.subheader("Secure Login with OTP Verification")

    with st.form("login_form"):
        email = st.text_input("Email ID")
        pwd = st.text_input("Password", type="password")
        submit = st.form_submit_button("Generate OTP")

    if submit:
        conn = database.get_conn()
        u = conn.execute(
            "SELECT id, name, email, role, course, is_approved, fee_status FROM users WHERE email=? AND password=?",
            (email.strip(), pwd.strip())
        ).fetchone()
        conn.close()
        if not u:
            st.error("Invalid email or password.")
        elif u[5] != 1:
            st.warning("Your account has not been approved by the Admin yet.")
        else:
            st.session_state.otp = str(random.randint(100000, 999999))
            st.session_state.pending_user = {
                "id": u[0], "name": u[1], "email": u[2],
                "role": u[3], "course": u[4], "fee_status": u[6]
            }

    if st.session_state.otp and st.session_state.pending_user:
        st.info(f"Your OTP is: **{st.session_state.otp}**")
        entered = st.text_input("Enter OTP to Login")
        if st.button("Verify & Login"):
            if entered == st.session_state.otp:
                st.session_state.user = st.session_state.pending_user
                st.session_state.otp = None
                st.session_state.pending_user = None
                st.rerun()
            else:
                st.error("Incorrect OTP.")

    with st.expander("Demo Login Credentials"):
        st.write("**Admin:** `admin@lagviora.com` / `admin123`")
        st.write("**Trainer:** `trainer@lagviora.com` / `trainer123`")
        st.write("**Student:** `student@lagviora.com` / `student123`")
    st.stop()

# ---------------- MAIN DASHBOARD ----------------
u = st.session_state.user
st.sidebar.title(f"Welcome, {u['name']}")
st.sidebar.write(f"Role: **{u['role']}** | Course: **{u['course']}**")

allowed_portals = ["Student Portal"]
if u["role"] in ("Trainer", "Admin"):
    allowed_portals.append("Trainer Portal")
if u["role"] == "Admin":
    allowed_portals.append("Admin Portal (360°)")

portal = st.sidebar.radio("Select Portal", allowed_portals)
if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

# ---------------- STUDENT PORTAL ----------------
if portal == "Student Portal":
    st.header("Student Portal")
    t1, t2, t3, t4, t5, t6 = st.tabs([
        "Courses & Batches", "Recorded Lectures", "Live Classes",
        "Materials & Tests", "Progress & Certificate", "Support Tickets"
    ])

    with t1:
        st.write(f"**Your Course:** {u['course']} | **Payment Status:** {u['fee_status']}")
        if st.button("Show Upcoming Batches"):
            conn = database.get_conn()
            if u["course"] == "All":
                rows = conn.execute("SELECT course_name, batch_name, start_date, timing, status FROM batches WHERE status='Upcoming'").fetchall()
            else:
                rows = conn.execute("SELECT course_name, batch_name, start_date, timing, status FROM batches WHERE course_name=? AND status='Upcoming'", (u["course"],)).fetchall()
            conn.close()
            st.table(rows if rows else [{"Info": "No upcoming batches found"}])

    with t2:
        conn = database.get_conn()
        lecs = conn.execute("SELECT course_name, title, file_or_url, uploaded_by FROM lectures").fetchall()
        conn.close()
        for c, title, url, by in lecs:
            st.markdown(f"**{title}** ({c}) - By {by} — [▶ Play Lecture]({url})")

    with t3:
        conn = database.get_conn()
        lives = conn.execute("SELECT course_name, topic, meeting_url, schedule FROM live_links").fetchall()
        conn.close()
        for c, topic, url, sched in lives:
            st.markdown(f"**{topic}** ({c}) | {sched} — [Join Live Class]({url})")

    with t4:
        st.subheader("Study Materials")
        conn = database.get_conn()
        mats = conn.execute("SELECT course_name, title, file_path FROM materials").fetchall()
        tests = conn.execute("SELECT course_name, test_name, question_count, test_link FROM tests").fetchall()
        conn.close()
        st.table(mats)
        st.subheader("Tests & Assessments")
        st.table(tests)

        st.subheader("Submit Assignment")
        asg_title = st.text_input("Assignment Title")
        asg_link = st.text_input("Submission Link")
        if st.button("Submit Assignment") and asg_title and asg_link:
            conn = database.get_conn()
            conn.execute("INSERT INTO assignments (student_email, course_name, title, submission_link, marks, max_marks) VALUES (?, ?, ?, ?, 0, 100)",
                         (u["email"], u["course"], asg_title, asg_link))
            conn.commit()
            conn.close()
            st.success("Assignment submitted successfully!")

    with t5:
        present, total_att, att_pct, score_pct = get_progress(u["email"])
        col1, col2, col3 = st.columns(3)
        col1.metric("Attendance", f"{present}/{total_att}", f"{att_pct:.1f}%")
        col2.metric("Assignment Score", f"{score_pct:.1f}%", "Min 50% required")
        col3.metric("Fee Status", u["fee_status"])

        if score_pct >= 50 and u["fee_status"] == "Paid":
            cert_html = f"""<html><body style="text-align:center; border:8px solid #1E3A8A; padding:50px; font-family:Arial;">
            <h1>LAGVIORA ACADEMY</h1><h2>Certificate of Completion</h2>
            <p>This certifies that</p><h1>{u['name']}</h1>
            <p>has completed <b>{u['course']}</b> with {score_pct:.1f}% score.</p>
            <p>Date: {database.today_str()}</p></body></html>"""
            st.download_button("Download Certificate (HTML)", cert_html, file_name=f"{u['name']}_Certificate.html", mime="text/html")
        else:
            st.warning("Certificate is locked. You need at least 50% assignment score and Paid fee status.")

    with t6:
        sub = st.text_input("Ticket Subject")
        msg = st.text_area("Message")
        if st.button("Raise Support Ticket") and sub and msg:
            conn = database.get_conn()
            conn.execute("INSERT INTO tickets (user_email, subject, message, status, created_at) VALUES (?, ?, ?, 'Open', ?)",
                         (u["email"], sub, msg, database.today_str()))
            conn.commit()
            conn.close()
            st.success("Ticket submitted to Admin!")

# ---------------- TRAINER PORTAL ----------------
elif portal == "Trainer Portal":
    st.header("Trainer Portal")
    t1, t2, t3 = st.tabs(["Upload Content", "Attendance", "Grade Assignments"])

    with t1:
        st.subheader("Add Recorded Lecture")
        lc = st.text_input("Course Name (Lecture)")
        lt = st.text_input("Lecture Title")
        lu = st.text_input("Video URL / Drive Link")
        if st.button("Upload Lecture") and lc and lt and lu:
            conn = database.get_conn()
            conn.execute("INSERT INTO lectures (course_name, title, file_or_url, uploaded_by, created_at) VALUES (?, ?, ?, ?, ?)",
                         (lc, lt, lu, u["name"], database.today_str()))
            conn.commit()
            conn.close()
            st.success("Lecture uploaded!")

        st.subheader("Create Live Class Link (Zoom / GMeet)")
        vc = st.text_input("Course Name (Live)")
        vt = st.text_input("Class Topic")
        vu = st.text_input("Zoom/GMeet URL")
        vs = st.text_input("Schedule (Date & Time)")
        if st.button("Create Live Link") and vc and vt and vu:
            conn = database.get_conn()
            conn.execute("INSERT INTO live_links (course_name, topic, meeting_url, schedule, created_by) VALUES (?, ?, ?, ?, ?)",
                         (vc, vt, vu, vs, u["name"]))
            conn.commit()
            conn.close()
            st.success("Live class link saved!")

    with t2:
        a_email = st.text_input("User Email")
        a_role = st.selectbox("Role", ["Student", "Trainer"])
        a_status = st.selectbox("Status", ["Present", "Absent"])
        if st.button("Mark Attendance") and a_email:
            conn = database.get_conn()
            conn.execute("INSERT INTO attendance (user_email, role, date, status) VALUES (?, ?, ?, ?)",
                         (a_email, a_role, database.today_str(), a_status))
            conn.commit()
            conn.close()
            st.success(f"Marked {a_status} for {a_email}")

    with t3:
        conn = database.get_conn()
        asgs = conn.execute("SELECT id, student_email, title, marks, max_marks FROM assignments").fetchall()
        conn.close()
        st.table(asgs)
        aid = st.number_input("Assignment ID", min_value=1, step=1)
        new_m = st.number_input("Marks (out of 100)", min_value=0.0, max_value=100.0, step=1.0)
        if st.button("Update Marks"):
            conn = database.get_conn()
            conn.execute("UPDATE assignments SET marks=? WHERE id=?", (new_m, aid))
            conn.commit()
            conn.close()
            st.success("Marks updated!")

# ---------------- ADMIN PORTAL ----------------
elif portal == "Admin Portal (360°)":
    st.header("Admin Portal (360° Control)")
    t1, t2, t3 = st.tabs(["Users & Student Limit", "Batches", "Support Tickets"])

    with t1:
        total = database.get_total_students_count()
        lim = int(database.get_setting("max_total_students", "100"))
        st.info(f"**Total Students:** {total} / {lim}")
        new_lim = st.number_input("Update Max Student Limit", min_value=1, value=lim)
        if st.button("Save Limit"):
            database.set_setting("max_total_students", new_lim)
            st.success("Limit updated!")
            st.rerun()

        conn = database.get_conn()
        users = conn.execute("SELECT name, email, role, course, is_approved, fee_status FROM users").fetchall()
        conn.close()
        st.table(users)

        st.subheader("Create New User")
        un = st.text_input("Full Name")
        ue = st.text_input("Email")
        up = st.text_input("Password")
        ur = st.selectbox("User Role", ["Student", "Trainer", "Admin"])
        uc = st.text_input("Course", value="Python & AI")
        if st.button("Create User") and un and ue and up:
            if ur == "Student" and total >= lim:
                st.error("Student limit reached! Increase the limit first.")
            else:
                conn = database.get_conn()
                try:
                    conn.execute("INSERT INTO users (name, email, password, role, course, is_approved, fee_status) VALUES (?, ?, ?, ?, ?, 1, 'Pending')",
                                 (un, ue, up, ur, uc))
                    conn.commit()
                    st.success("User created!")
                    st.rerun()
                except Exception:
                    st.error("Email already exists.")
                conn.close()

    with t2:
        bc = st.text_input("Course Name (Batch)")
        bn = st.text_input("Batch Name")
        bd = st.text_input("Start Date (YYYY-MM-DD)")
        bt = st.text_input("Timing")
        if st.button("Create Upcoming Batch") and bc and bn and bd:
            conn = database.get_conn()
            conn.execute("INSERT INTO batches (course_name, batch_name, start_date, timing, capacity, status) VALUES (?, ?, ?, ?, 30, 'Upcoming')",
                         (bc, bn, bd, bt))
            conn.commit()
            conn.close()
            st.success("Batch added!")

    with t3:
        conn = database.get_conn()
        ticks = conn.execute("SELECT id, user_email, subject, message, status, created_at FROM tickets").fetchall()
        conn.close()
        st.table(ticks)
