import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import random
import database
import admin
import trainer
import student

PRIMARY = "#1E3A8A"
ACCENT = "#10B981"
BG = "#F3F4F6"

class LagvioraLMS(tk.Tk):
    def __init__(self):
        super().__init__()
        database.init_db()
        self.title("Lagviora Academy - 360° LMS Portal")
        self.geometry("1150x700")
        self.configure(bg=BG)
        self.current_user = None
        self.show_login()

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        box = tk.Frame(self, bg="white", padx=40, pady=35, bd=1, relief="solid")
        box.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(box, text="LAGVIORA ACADEMY", font=("Arial", 20, "bold"), fg=PRIMARY, bg="white").pack(pady=(0, 4))
        tk.Label(box, text="360° LMS Portal (OTP Verified)", font=("Arial", 10), fg="gray", bg="white").pack(pady=(0, 20))

        tk.Label(box, text="Email ID", bg="white", anchor="w").pack(fill="x")
        email_var = tk.StringVar()
        ttk.Entry(box, textvariable=email_var, width=38).pack(pady=(2, 12))

        tk.Label(box, text="Password", bg="white", anchor="w").pack(fill="x")
        pass_var = tk.StringVar()
        ttk.Entry(box, textvariable=pass_var, show="*", width=38).pack(pady=(2, 18))

        def do_login():
            email = email_var.get().strip()
            pwd = pass_var.get().strip()
            conn = database.get_conn()
            user = conn.execute(
                "SELECT id, name, email, role, course, is_approved, fee_status FROM users WHERE email=? AND password=?",
                (email, pwd)
            ).fetchone()
            conn.close()

            if not user:
                messagebox.showerror("Login Failed", "Invalid email address or password.")
                return
            if user[5] != 1:
                messagebox.showwarning("Access Denied", "Your account has not been approved by the Administrator.")
                return

            otp = str(random.randint(100000, 999999))
            entered = simpledialog.askstring("OTP Verification", f"Your OTP is: {otp}\n\nPlease enter the OTP below:")
            if entered != otp:
                messagebox.showerror("Verification Failed", "Incorrect OTP. Login cancelled.")
                return

            self.current_user = {
                "id": user[0], "name": user[1], "email": user[2],
                "role": user[3], "course": user[4], "fee_status": user[6]
            }
            self.show_dashboard()

        tk.Button(box, text="Login with OTP", bg=PRIMARY, fg="white", font=("Arial", 11, "bold"),
                  width=30, pady=6, command=do_login).pack(pady=5)

        hint = (
            "Demo Logins:\n"
            "Admin: admin@lagviora.com / admin123\n"
            "Trainer: trainer@lagviora.com / trainer123\n"
            "Student: student@lagviora.com / student123"
        )
        tk.Label(box, text=hint, font=("Arial", 8), fg="#555", bg="white", justify="left").pack(pady=(14, 0))

    def show_dashboard(self):
        self.clear()
        u = self.current_user

        topbar = tk.Frame(self, bg=PRIMARY, height=55)
        topbar.pack(fill="x")
        tk.Label(topbar, text=f"Lagviora Academy  |  {u['name']} ({u['role']})",
                 bg=PRIMARY, fg="white", font=("Arial", 13, "bold")).pack(side="left", padx=20, pady=12)
        tk.Button(topbar, text="Logout", bg="#EF4444", fg="white", font=("Arial", 10, "bold"),
                  command=self.show_login).pack(side="right", padx=20, pady=10)

        switcher = tk.Frame(self, bg="#E5E7EB", pady=6)
        switcher.pack(fill="x")
        content = tk.Frame(self, bg=BG)
        content.pack(fill="both", expand=True, padx=12, pady=12)

        def load(fn):
            for w in content.winfo_children():
                w.destroy()
            fn(content, u)

        # Role-based portal visibility
        tk.Button(switcher, text="Student Portal", bg=ACCENT, fg="white", width=18,
                  command=lambda: load(student.build_student_panel)).pack(side="left", padx=8)

        if u["role"] in ("Trainer", "Admin"):
            tk.Button(switcher, text="Trainer Portal", bg="#2563EB", fg="white", width=18,
                      command=lambda: load(trainer.build_trainer_panel)).pack(side="left", padx=8)

        if u["role"] == "Admin":
            tk.Button(switcher, text="Admin Portal (360°)", bg="#7C3AED", fg="white", width=18,
                      command=lambda: load(admin.build_admin_panel)).pack(side="left", padx=8)

        if u["role"] == "Admin":
            load(admin.build_admin_panel)
        elif u["role"] == "Trainer":
            load(trainer.build_trainer_panel)
        else:
            load(student.build_student_panel)

if __name__ == "__main__":
    app = LagvioraLMS()
    app.mainloop()