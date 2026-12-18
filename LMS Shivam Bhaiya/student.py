import tkinter as tk
from tkinter import ttk, messagebox
import database
import batch_manager
import study_material
import assessment
import progress
import certificate

def build_student_panel(parent, user):
    nb = ttk.Notebook(parent)
    nb.pack(fill="both", expand=True)

    # 1. Batches
    t_batch = tk.Frame(nb, bg="white")
    nb.add(t_batch, text="Courses & Batches")
    batch_manager.build_batch_view(t_batch, user, allow_manage=False)

    # 2. Recorded Lectures (1-Click Play)
    t_lec = tk.Frame(nb, bg="white", padx=15, pady=15)
    nb.add(t_lec, text="Recorded Lectures")
    lec_tree = ttk.Treeview(t_lec, columns=("Course", "Title", "Path/URL", "By"), show="headings", height=10)
    for c in ("Course", "Title", "Path/URL", "By"):
        lec_tree.heading(c, text=c)
        lec_tree.column(c, width=190)
    lec_tree.pack(fill="both", expand=True, pady=8)
    conn = database.get_conn()
    for r in conn.execute("SELECT course_name, title, file_or_url, uploaded_by FROM lectures"):
        lec_tree.insert("", "end", values=r)
    conn.close()
    tk.Button(t_lec, text="▶ 1-Click Play", bg="#10B981", fg="white",
              command=lambda: study_material.open_target(lec_tree.item(lec_tree.selection()[0])["values"][2]) if lec_tree.selection() else None).pack(anchor="w")

    # 3. Live Classes
    t_live = tk.Frame(nb, bg="white", padx=15, pady=15)
    nb.add(t_live, text="Live Classes")
    live_tree = ttk.Treeview(t_live, columns=("Course", "Topic", "URL", "Schedule"), show="headings", height=10)
    for c in ("Course", "Topic", "URL", "Schedule"):
        live_tree.heading(c, text=c)
        live_tree.column(c, width=190)
    live_tree.pack(fill="both", expand=True, pady=8)
    conn = database.get_conn()
    for r in conn.execute("SELECT course_name, topic, meeting_url, schedule FROM live_links"):
        live_tree.insert("", "end", values=r)
    conn.close()
    tk.Button(t_live, text="Join Live Class", bg="#2563EB", fg="white",
              command=lambda: study_material.open_target(live_tree.item(live_tree.selection()[0])["values"][2]) if live_tree.selection() else None).pack(anchor="w")

    # 4. Study Materials
    t_mat = tk.Frame(nb, bg="white")
    nb.add(t_mat, text="Study Materials")
    study_material.build_material_view(t_mat, user, allow_upload=False)

    # 5. Tests & Assignments
    t_asg = tk.Frame(nb, bg="white")
    nb.add(t_asg, text="Tests & Assignments")
    assessment.build_assessment_view(t_asg, user, allow_manage=False)

    # 6. Progress & Certificate
    t_prog = tk.Frame(nb, bg="white", padx=20, pady=20)
    nb.add(t_prog, text="Progress & Certificate")
    p = progress.get_student_progress(user["email"])
    tk.Label(t_prog, text=f"Attendance: {p['present_days']}/{p['total_days']} ({p['attendance_pct']:.1f}%)",
             font=("Arial", 12, "bold"), bg="white").pack(anchor="w", pady=5)
    tk.Label(t_prog, text=f"Assignment Score: {p['score_pct']:.1f}%",
             font=("Arial", 12, "bold"), fg="#10B981" if p["eligible"] else "red", bg="white").pack(anchor="w", pady=5)
    tk.Label(t_prog, text=f"Fee Status: {user['fee_status']}", font=("Arial", 12, "bold"), bg="white").pack(anchor="w", pady=5)
    tk.Button(t_prog, text="🎓 Download Certificate", bg="#10B981", fg="white", font=("Arial", 11, "bold"),
              command=lambda: certificate.download_certificate(user)).pack(anchor="w", pady=12)

    # 7. Support Tickets
    t_tk = tk.Frame(nb, bg="white", padx=20, pady=20)
    nb.add(t_tk, text="Support Tickets")
    tk.Label(t_tk, text="Subject:", bg="white").pack(anchor="w")
    sub_var = tk.StringVar()
    ttk.Entry(t_tk, textvariable=sub_var, width=50).pack(anchor="w", pady=2)
    tk.Label(t_tk, text="Message:", bg="white").pack(anchor="w")
    msg_var = tk.StringVar()
    ttk.Entry(t_tk, textvariable=msg_var, width=50).pack(anchor="w", pady=2)

    def send_ticket():
        if sub_var.get() and msg_var.get():
            c = database.get_conn()
            c.execute("INSERT INTO tickets (user_email, subject, message, status, created_at) VALUES (?, ?, ?, 'Open', ?)",
                      (user["email"], sub_var.get(), msg_var.get(), database.today_str()))
            c.commit()
            c.close()
            messagebox.showinfo("Sent", "Ticket Admin ko bhej diya gaya hai!")
    tk.Button(t_tk, text="Raise Ticket", bg="#1E3A8A", fg="white", command=send_ticket).pack(anchor="w", pady=8)