import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import database

def build_batch_view(parent, user, allow_manage=False):
    frame = tk.Frame(parent, bg="white", padx=15, pady=15)
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Course-wise Batches", font=("Arial", 12, "bold"),
             bg="white", fg="#1E3A8A").pack(anchor="w", pady=(0, 8))

    filter_bar = tk.Frame(frame, bg="white")
    filter_bar.pack(fill="x", pady=5)

    tk.Label(filter_bar, text="Filter Course:", bg="white").pack(side="left")
    course_var = tk.StringVar(value="All" if user["role"] in ("Admin", "Trainer") else user["course"])

    conn = database.get_conn()
    courses = ["All"] + [r[0] for r in conn.execute("SELECT course_name FROM courses").fetchall()]
    conn.close()

    cb = ttk.Combobox(filter_bar, textvariable=course_var, values=courses, state="readonly", width=22)
    cb.pack(side="left", padx=8)

    cols = ("ID", "Course", "Batch Name", "Start Date", "Timing", "Capacity", "Status")
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=110)
    tree.pack(fill="both", expand=True, pady=8)

    def refresh():
        for i in tree.get_children():
            tree.delete(i)
        c = database.get_conn()
        sel = course_var.get()
        if sel == "All":
            rows = c.execute("SELECT id, course_name, batch_name, start_date, timing, capacity, status FROM batches").fetchall()
        else:
            rows = c.execute("SELECT id, course_name, batch_name, start_date, timing, capacity, status FROM batches WHERE course_name=?", (sel,)).fetchall()
        c.close()
        for r in rows:
            tree.insert("", "end", values=r)

    tk.Button(filter_bar, text="Show Batches", bg="#1E3A8A", fg="white", command=refresh).pack(side="left", padx=5)
    refresh()

    if allow_manage:
        btn_bar = tk.Frame(frame, bg="white")
        btn_bar.pack(anchor="w", pady=5)

        def add_batch():
            course = simpledialog.askstring("New Batch", "Enter Course Name:")
            bname = simpledialog.askstring("New Batch", "Enter Batch Name:")
            sdate = simpledialog.askstring("New Batch", "Enter Start Date (YYYY-MM-DD):")
            timing = simpledialog.askstring("New Batch", "Enter Timing (e.g., 7:00 PM):")
            cap = simpledialog.askinteger("New Batch", "Enter Maximum Capacity:", initialvalue=30)
            if course and bname and sdate:
                c = database.get_conn()
                c.execute(
                    "INSERT INTO batches (course_name, batch_name, start_date, timing, capacity, status) VALUES (?, ?, ?, ?, ?, 'Upcoming')",
                    (course, bname, sdate, timing, cap)
                )
                c.commit()
                c.close()
                refresh()
                messagebox.showinfo("Success", "Upcoming batch added successfully.")

        def delete_batch():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Selection Required", "Please select a batch to delete.")
                return
            bid = tree.item(sel[0])["values"][0]
            c = database.get_conn()
            c.execute("DELETE FROM batches WHERE id=?", (bid,))
            c.commit()
            c.close()
            refresh()
            messagebox.showinfo("Deleted", "Batch deleted successfully.")

        tk.Button(btn_bar, text="+ Add Batch", bg="#10B981", fg="white", command=add_batch).pack(side="left", padx=5)
        tk.Button(btn_bar, text="Delete Selected", bg="#EF4444", fg="white", command=delete_batch).pack(side="left", padx=5)