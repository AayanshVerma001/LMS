import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
import os
import webbrowser
import database

def open_target(target):
    if target.startswith("http"):
        webbrowser.open(target)
    elif os.path.exists(target):
        try:
            os.startfile(target)
        except AttributeError:
            webbrowser.open(target)
    else:
        messagebox.showerror("Error", f"File or URL not found:\n{target}")

def build_material_view(parent, user, allow_upload=False):
    frame = tk.Frame(parent, bg="white", padx=15, pady=15)
    frame.pack(fill="both", expand=True)

    tk.Label(frame, text="Study Materials", font=("Arial", 12, "bold"),
             bg="white", fg="#1E3A8A").pack(anchor="w", pady=(0, 8))

    cols = ("Course", "Title", "File/Link", "Uploaded By")
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=190)
    tree.pack(fill="both", expand=True, pady=8)

    def refresh():
        for i in tree.get_children():
            tree.delete(i)
        c = database.get_conn()
        for r in c.execute("SELECT course_name, title, file_path, uploaded_by FROM materials"):
            tree.insert("", "end", values=r)
        c.close()

    refresh()

    btns = tk.Frame(frame, bg="white")
    btns.pack(anchor="w", pady=5)

    def open_selected():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Selection Required", "Please select a study material to open.")
            return
        open_target(tree.item(sel[0])["values"][2])

    tk.Button(btns, text="Open Material", bg="#1E3A8A", fg="white", command=open_selected).pack(side="left", padx=5)

    if allow_upload:
        def upload_mat():
            course = simpledialog.askstring("Upload Material", "Enter Course Name:")
            title = simpledialog.askstring("Upload Material", "Enter Material Title:")
            path = filedialog.askopenfilename(title="Select PDF/Document (Cancel to enter URL)")
            if not path:
                path = simpledialog.askstring("Material URL", "Enter Drive or Web Link:")
            if course and title and path:
                c = database.get_conn()
                c.execute(
                    "INSERT INTO materials (course_name, title, file_path, uploaded_by) VALUES (?, ?, ?, ?)",
                    (course, title, path, user["name"])
                )
                c.commit()
                c.close()
                refresh()
                messagebox.showinfo("Success", "Study material uploaded successfully.")

        tk.Button(btns, text="+ Upload Material", bg="#10B981", fg="white", command=upload_mat).pack(side="left", padx=5)