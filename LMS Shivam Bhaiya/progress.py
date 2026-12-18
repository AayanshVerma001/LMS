import database

def get_student_progress(email):
    conn = database.get_conn()
    att = conn.execute("SELECT status FROM attendance WHERE user_email=?", (email,)).fetchall()
    asg = conn.execute("SELECT marks, max_marks FROM assignments WHERE student_email=?", (email,)).fetchall()
    conn.close()

    total_att = len(att)
    present_att = sum(1 for r in att if r[0] == "Present")
    att_pct = (present_att / total_att * 100) if total_att else 0.0

    total_marks = sum(r[0] for r in asg)
    max_marks = sum(r[1] for r in asg)
    score_pct = (total_marks / max_marks * 100) if max_marks else 0.0

    return {
        "present_days": present_att,
        "total_days": total_att,
        "attendance_pct": att_pct,
        "score_pct": score_pct,
        "eligible": score_pct >= 50.0
    }