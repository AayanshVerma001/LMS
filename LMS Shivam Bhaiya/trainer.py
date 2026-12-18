import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
import database
import study_material
import assessment

def build_trainer_panel(parent, user):
    nb = ttk.Notebook(parent)
    nb.pack(fill="both", expand=True)

    # 1. Lectures & Live Links
    t_up = tk.Frame(nb, bg="white", padx=20, pady=20)
    nb.add(t_up, text="Lectures & Live Links")

    def add_lec():
        course = simpledialog.askstring("Lecture", "Course:")
        title = simpledialog.askstring("Lecture", "Title:")
        path = filedialog.askopenfilename(title="Video Select Karein (Cancel for URL)")
        if not path:
            path = simpledialog.askstring("URL", "Video URL:")
        if course and title and path:
            c = database.get_conn()
            c.execute("INSERT INTO lectures (course_name, title, file_or_url, uploaded_by, created_at) VALUES (?, ?, ?, ?, ?)",
                      (course, title, path, user["name"], database.today_str()))
            c.commit()
            c.close()
            messagebox.showinfo("Done", "Recorded lecture upload ho gaya!")

    def add_live():
        course = simpledialog.askstring("Live", "Course:")
        topic = simpledialog.askstring("Live", "Topic:")
        url = simpledialog.askstring("Live", "Zoom / GMeet Link:")
        sched = simpledialog.askstring("Live", "Schedule:")
        if course and topic and url:
            c = database.get_conn()
            c.execute("INSERT INTO live_links (course_name, topic, meeting_url, schedule, created_by) VALUES (?, ?, ?, ?, ?)",
                      (course, topic, url, sched, user["name"]))
            c.commit()
            c.close()
            messagebox.showinfo("Done", "Live class link save ho gaya!")

    def mark_att():
        email = simpledialog.askstring("Attendance", "Email:")
        role = simpledialog.askstring("Attendance", "Role (Student/Trainer):", initialvalue="Student")
        status = simpledialog.askstring("Attendance", "Status (Present/Absent):", initialvalue="Present")
        if email and status:
            c = database.get_conn()
            c.execute("INSERT INTO attendance (user_email, role, date, status) VALUES (?, ?, ?, ?)",
                      (email, role, database.today_str(), status))
            c.commit()
            c.close()
            messagebox.showinfo("Saved", "Attendance mark ho gayi!")

    tk.Button(t_up, text="📹 Upload Recorded Lecture", bg="#1E3A8A", fg="white", width=30, pady=6, command=add_lec).pack(pady=6)
    tk.Button(t_up, text="🔴 Create Zoom/GMeet Link", bg="#2563EB", fg="white", width=30, pady=6, command=add_live).pack(pady=6)
    tk.Button(t_up, text="✅ Mark Attendance", bg="#10B981", fg="white", width=30, pady=6, command=mark_att).pack(pady=6)

    # 2. Study Materials
    t_mat = tk.Frame(nb, bg="white")
    nb.add(t_mat, text="Study Materials")
    study_material.build_material_view(t_mat, user, allow_upload=True)

    # 3. Tests & Assignments Grading
    t_asg = tk.Frame(nb, bg="white")
    nb.add(t_asg, text="Tests & Grading")
    assessment.build_assessment_view(t_asg, user, allow_manage=True)