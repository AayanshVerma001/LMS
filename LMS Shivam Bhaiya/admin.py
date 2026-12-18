import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import sqlite3
import database
import batch_manager
import study_material
import assessment
import certificate

def build_admin_panel(parent, user):
    nb = ttk.Notebook(parent)
    nb.pack(fill="both", expand=True)

    # Tab 1: 360° Users, Password, Access Control & Student Limit
    t_usr = tk.Frame(nb, bg="white", padx=15, pady=15)
    nb.add(t_usr, text="360° Users & Limits")

    limit_lbl = tk.Label(t_usr, font=("Arial", 11, "bold"), bg="white", fg="#1E3A8A")
    limit_lbl.pack(anchor="w", pady=(0, 8))

    cols = ("Name", "Email", "Password", "Role", "Course", "Approved", "Fee")
    tree = ttk.Treeview(t_usr, columns=cols, show="headings", height=9)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=120)
    tree.pack(fill="both", expand=True, pady=6)

    def refresh():
        for i in tree.get_children():
            tree.delete(i)
        c = database.get_conn()
        for r in c.execute("SELECT name, email, password, role, course, is_approved, fee_status FROM users"):
            tree.insert("", "end", values=r)
        c.close()
        total = database.get_total_students_count()
        lim = database.get_setting("max_total_students", "100")
        limit_lbl.config(text=f"Total Students: {total} / {lim} (Limit)")

    refresh()

    def create_user():
        role = simpledialog.askstring("Create User", "Role (Admin/Trainer/Student):", initialvalue="Student")
        if not role:
            return
        if role == "Student":
            total = database.get_total_students_count()
            lim = int(database.get_setting("max_total_students", "100"))
            if total >= lim:
                messagebox.showerror("Limit Reached", f"Student limit ({lim}) poori ho chuki hai! Pehle limit badhayein.")
                return
        name = simpledialog.askstring("Create User", "Full Name:")
        email = simpledialog.askstring("Create User", "Email ID:")
        pwd = simpledialog.askstring("Create User", "Password:")
        course = simpledialog.askstring("Create User", "Course:", initialvalue="Python & AI")
        if name and email and pwd:
            c = database.get_conn()
            try:
                c.execute("INSERT INTO users (name, email, password, role, course, is_approved, fee_status) VALUES (?, ?, ?, ?, ?, 1, 'Pending')",
                          (name, email, pwd, role, course))
                c.commit()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Yeh Email pehle se maujood hai!")
            c.close()
            refresh()

    def set_limit():
        new_lim = simpledialog.askinteger("Student Limit", "Maximum Total Students Limit:", initialvalue=int(database.get_setting("max_total_students", "100")))
        if new_lim and new_lim > 0:
            database.set_setting("max_total_students", new_lim)
            refresh()

    def reset_password():
        sel = tree.selection()
        if not sel: return
        email = tree.item(sel[0])["values"][1]
        new_pwd = simpledialog.askstring("Reset Password", f"{email} ke liye naya password:")
        if new_pwd:
            c = database.get_conn()
            c.execute("UPDATE users SET password=? WHERE email=?", (new_pwd, email))
            c.commit()
            c.close()
            refresh()

    def toggle_allow():
        sel = tree.selection()
        if not sel: return
        email = tree.item(sel[0])["values"][1]
        curr = tree.item(sel[0])["values"][5]
        c = database.get_conn()
        c.execute("UPDATE users SET is_approved=? WHERE email=?", (0 if curr == 1 else 1, email))
        c.commit()
        c.close()
        refresh()

    def toggle_fee():
        sel = tree.selection()
        if not sel: return
        email = tree.item(sel[0])["values"][1]
        curr = tree.item(sel[0])["values"][6]
        c = database.get_conn()
        c.execute("UPDATE users SET fee_status=? WHERE email=?", ("Paid" if curr == "Pending" else "Pending", email))
        c.commit()
        c.close()
        refresh()

    bar = tk.Frame(t_usr, bg="white")
    bar.pack(anchor="w", pady=6)
    tk.Button(bar, text="+ Create ID/Password", bg="#1E3A8A", fg="white", command=create_user).pack(side="left", padx=4)
    tk.Button(bar, text="Reset Password", bg="#2563EB", fg="white", command=reset_password).pack(side="left", padx=4)
    tk.Button(bar, text="Allow/Block Login", bg="#F59E0B", fg="white", command=toggle_allow).pack(side="left", padx=4)
    tk.Button(bar, text="Toggle Fee Paid", bg="#10B981", fg="white", command=toggle_fee).pack(side="left", padx=4)
    tk.Button(bar, text="Set Student Limit", bg="#7C3AED", fg="white", command=set_limit).pack(side="left", padx=4)

    # Tab 2: Batches
    t_batch = tk.Frame(nb, bg="white")
    nb.add(t_batch, text="Batches")
    batch_manager.build_batch_view(t_batch, user, allow_manage=True)

    # Tab 3: Study Material
    t_mat = tk.Frame(nb, bg="white")
    nb.add(t_mat, text="Study Materials")
    study_material.build_material_view(t_mat, user, allow_upload=True)

    # Tab 4: Tests & Grading
    t_asg = tk.Frame(nb, bg="white")
    nb.add(t_asg, text="Assessments")
    assessment.build_assessment_view(t_asg, user, allow_manage=True)

    # Tab 5: Certificate Sample & Support Tickets
    t_more = tk.Frame(nb, bg="white", padx=15, pady=15)
    nb.add(t_more, text="Certificate & Tickets")
    tk.Button(t_more, text="🖼 Upload Certificate Sample", bg="#7C3AED", fg="white",
              command=certificate.upload_sample).pack(anchor="w", pady=(0, 12))

    tk_tree = ttk.Treeview(t_more, columns=("ID", "User", "Subject", "Message", "Status"), show="headings", height=10)
    for c in ("ID", "User", "Subject", "Message", "Status"):
        tk_tree.heading(c, text=c)
        tk_tree.column(c, width=150)
    tk_tree.pack(fill="both", expand=True)
    c = database.get_conn()
    for r in c.execute("SELECT id, user_email, subject, message, status FROM tickets"):
        tk_tree.insert("", "end", values=r)
    c.close()