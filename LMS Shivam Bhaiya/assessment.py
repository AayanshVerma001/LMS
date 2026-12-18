import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import database

def build_assessment_view(parent, user, allow_manage=False):
    frame = tk.Frame(parent, bg="white", padx=15, pady=15)
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Tests & Assessments", font=("Arial", 12, "bold"),
             bg="white", fg="#1E3A8A").pack(anchor="w")

    test_tree = ttk.Treeview(frame, columns=("Course", "Test Name", "Questions", "Link"), show="headings", height=5)
    for c in ("Course", "Test Name", "Questions", "Link"):
        test_tree.heading(c, text=c)
        test_tree.column(c, width=180)
    test_tree.pack(fill="x", pady=6)

    def refresh_tests():
        for i in test_tree.get_children():
            test_tree.delete(i)
        c = database.get_conn()
        for r in c.execute("SELECT course_name, test_name, question_count, test_link FROM tests"):
            test_tree.insert("", "end", values=r)
        c.close()

    refresh_tests()

    if allow_manage:
        def add_test():
            course = simpledialog.askstring("New Test", "Enter Course Name:")
            name = simpledialog.askstring("New Test", "Enter Test Name:")
            qcnt = simpledialog.askinteger("New Test", "Enter Number of Questions:", initialvalue=10)
            link = simpledialog.askstring("New Test", "Enter Test Link:")
            if course and name:
                c = database.get_conn()
                c.execute(
                    "INSERT INTO tests (course_name, test_name, question_count, test_link) VALUES (?, ?, ?, ?)",
                    (course, name, qcnt, link)
                )
                c.commit()
                c.close()
                refresh_tests()
                messagebox.showinfo("Success", "Test added successfully.")

        tk.Button(frame, text="+ Add Test / Assessment", bg="#7C3AED", fg="white", command=add_test).pack(anchor="w", pady=(0, 10))

    tk.Label(frame, text="Assignments (Minimum 50% required for certificate)", font=("Arial", 11, "bold"),
             bg="white", fg="#10B981").pack(anchor="w", pady=(6, 2))

    asg_tree = ttk.Treeview(frame, columns=("ID", "Student", "Course", "Title", "Marks", "Max"), show="headings", height=6)
    for c in ("ID", "Student", "Course", "Title", "Marks", "Max"):
        asg_tree.heading(c, text=c)
        asg_tree.column(c, width=120)
    asg_tree.pack(fill="both", expand=True, pady=6)

    def refresh_asg():
        for i in asg_tree.get_children():
            asg_tree.delete(i)
        c = database.get_conn()
        if allow_manage:
            rows = c.execute("SELECT id, student_email, course_name, title, marks, max_marks FROM assignments").fetchall()
        else:
            rows = c.execute(
                "SELECT id, student_email, course_name, title, marks, max_marks FROM assignments WHERE student_email=?",
                (user["email"],)
            ).fetchall()
        c.close()
        for r in rows:
            asg_tree.insert("", "end", values=r)

    refresh_asg()

    btns = tk.Frame(frame, bg="white")
    btns.pack(anchor="w", pady=4)

    if not allow_manage:
        def submit_asg():
            title = simpledialog.askstring("Submit Assignment", "Enter Assignment Title:")
            link = simpledialog.askstring("Submit Assignment", "Enter Submission Link or File Path:")
            if title and link:
                c = database.get_conn()
                c.execute(
                    "INSERT INTO assignments (student_email, course_name, title, submission_link, marks, max_marks) VALUES (?, ?, ?, ?, 0, 100)",
                    (user["email"], user["course"], title, link)
                )
                c.commit()
                c.close()
                refresh_asg()
                messagebox.showinfo("Success", "Assignment submitted successfully.")

        tk.Button(btns, text="Submit Assignment", bg="#1E3A8A", fg="white", command=submit_asg).pack(side="left", padx=5)
    else:
        def grade():
            sel = asg_tree.selection()
            if not sel:
                messagebox.showwarning("Selection Required", "Please select an assignment to grade.")
                return
            aid = asg_tree.item(sel[0])["values"][0]
            marks = simpledialog.askfloat("Update Marks", "Enter marks (out of 100):")
            if marks is not None:
                c = database.get_conn()
                c.execute("UPDATE assignments SET marks=? WHERE id=?", (marks, aid))
                c.commit()
                c.close()
                refresh_asg()
                messagebox.showinfo("Success", "Marks updated successfully.")

        tk.Button(btns, text="Update Marks", bg="#10B981", fg="white", command=grade).pack(side="left", padx=5)